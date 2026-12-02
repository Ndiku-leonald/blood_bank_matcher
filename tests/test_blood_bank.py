"""Tests for the BloodBank engine: registration, encapsulation, matching and saving.

Test owner: Ndikuryayo Leonald
"""
import os
import tempfile
import unittest
from datetime import date, timedelta

from bloodbank.blood_bank import BloodBank
from bloodbank.blood_unit import BloodUnit
from bloodbank.donor import Donor
from bloodbank.exceptions import (BloodBankError, DonorNotEligibleError, DuplicateRecordError,
                                  IllegalStateError, InvalidDataError, NoCompatibleBloodError)
from bloodbank.patient import Patient
from bloodbank.rare_type_saver_strategy import RareTypeSaverStrategy
from bloodbank.request_enums import RequestStatus, Urgency
from bloodbank.unit_status import UnitStatus

TODAY = date.today()


class DuckStrategy:
    """Has select() and name but no MatchingStrategy parent (duck typing)."""
    name = "Duck"

    def select(self, patient_type, candidates, count, on_date):
        return list(reversed(candidates))[:count]


class TestBloodBank(unittest.TestCase):
    def setUp(self):
        self.bank = BloodBank("Test Bank")
        self.bank.register_donor(Donor("D001", "Okello Peter", "0772123456", date(1998, 4, 12), "O-"))
        self.bank.register_patient(Patient("P001", "Kato Moses", "0774000001", date(1985, 3, 3), "A+", "Ward A"))
        self.bank.register_patient(Patient("P002", "Opio Daniel", "0774000003", date(2003, 12, 1), "O-", "Ward B"))

    def stock(self, code, days_ago):
        return self.bank.add_unit(BloodUnit(code, 450, TODAY - timedelta(days=days_ago)))

    def test_empty_name_rejected(self):
        with self.assertRaises(InvalidDataError):
            BloodBank(" ")

    def test_duplicates_rejected(self):
        with self.assertRaises(DuplicateRecordError):
            self.bank.register_donor(Donor("D001", "Copy Cat", "0772111111", date(2000, 1, 1), "A+"))
        unit = self.stock("A+", 1)
        with self.assertRaises(DuplicateRecordError):
            self.bank.add_unit(unit)

    def test_collect_donation_adds_stock_and_updates_donor(self):
        unit = self.bank.collect_donation("d001", 450, TODAY)          # IDs are case-insensitive
        self.assertIn(unit.unit_id, self.bank)
        self.assertEqual(unit.blood_type.code, "O-")
        self.assertEqual(self.bank.find_donor("D001").total_donated_ml, 450)

    def test_ineligible_donation_adds_nothing(self):
        self.bank.collect_donation("D001", 450, TODAY)
        with self.assertRaises(DonorNotEligibleError):
            self.bank.collect_donation("D001", 450, TODAY)
        self.assertEqual(len(self.bank), 1)

    def test_invalid_volume_adds_nothing_and_keeps_donor_eligible(self):
        with self.assertRaises(InvalidDataError):
            self.bank.collect_donation("D001", 1000, TODAY)
        self.assertEqual(len(self.bank), 0)
        self.assertTrue(self.bank.find_donor("D001").is_eligible(TODAY))

    def test_stock_is_private(self):
        with self.assertRaises(AttributeError):
            self.bank.__stock
        with self.assertRaises(AttributeError):
            self.bank.units.append("fake")

    def test_routine_request_issues_exact_type_soonest_expiry(self):
        soon = self.stock("A+", 30)
        later = self.stock("A+", 5)
        self.stock("O-", 35)
        request = self.bank.create_request("P001", 1, Urgency.ROUTINE, TODAY)
        self.assertEqual(self.bank.process_request(request, TODAY), [soon])
        self.assertEqual((soon.status, later.status), (UnitStatus.ISSUED, UnitStatus.AVAILABLE))
        self.assertEqual(request.status, RequestStatus.FULFILLED)

    def test_expired_and_incompatible_units_never_issued(self):
        self.stock("A+", 50)              # expired
        self.stock("B+", 1)               # incompatible with A+
        request = self.bank.create_request("P001", 1, Urgency.EMERGENCY, TODAY)
        with self.assertRaises(NoCompatibleBloodError):
            self.bank.process_request(request, TODAY)
        self.assertEqual(request.status, RequestStatus.REJECTED)

    def test_all_or_nothing(self):
        self.stock("O-", 1)
        request = self.bank.create_request("P002", 2, Urgency.EMERGENCY, TODAY)
        with self.assertRaises(NoCompatibleBloodError):
            self.bank.process_request(request, TODAY)
        self.assertTrue(all(u.status == UnitStatus.AVAILABLE for u in self.bank.units))

    def test_request_cannot_be_processed_twice(self):
        self.stock("A+", 1)
        self.stock("A+", 2)
        request = self.bank.create_request("P001", 1, Urgency.ROUTINE, TODAY)
        self.bank.process_request(request, TODAY)
        with self.assertRaises(IllegalStateError):
            self.bank.process_request(request, TODAY)

    def test_request_from_another_bank_rejected(self):
        other = BloodBank("Other")
        other.register_patient(Patient("P001", "Kato Moses", "0774000001", date(1985, 3, 3), "A+", "Ward A"))
        foreign = other.create_request("P001", 1, Urgency.ROUTINE, TODAY)
        with self.assertRaises(InvalidDataError):
            self.bank.process_request(foreign, TODAY)

    def test_strategy_can_be_swapped(self):
        o_neg = self.stock("O-", 40)
        o_pos = self.stock("O+", 10)
        self.bank.set_strategy(Urgency.EMERGENCY, RareTypeSaverStrategy())
        request = self.bank.create_request("P001", 1, Urgency.EMERGENCY, TODAY)
        self.assertEqual(self.bank.process_request(request, TODAY), [o_pos])
        self.assertEqual(o_neg.status, UnitStatus.AVAILABLE)

    def test_duck_typed_strategy_works(self):
        first = self.stock("A+", 30)
        last = self.stock("A+", 5)
        request = self.bank.create_request("P001", 1, Urgency.ROUTINE, TODAY)
        self.assertEqual(self.bank.process_request(request, TODAY, DuckStrategy()), [last])
        self.assertEqual(first.status, UnitStatus.AVAILABLE)

    def test_set_strategy_validates(self):
        with self.assertRaises(InvalidDataError):
            self.bank.set_strategy(Urgency.ROUTINE, "fastest")

    def test_discard_expired(self):
        old = self.stock("A+", 50)
        fresh = self.stock("A+", 1)
        self.assertEqual(self.bank.discard_expired(TODAY), [old])
        self.assertEqual((old.status, fresh.status), (UnitStatus.DISCARDED, UnitStatus.AVAILABLE))

    def test_stock_summary_and_alerts(self):
        self.stock("A+", 1)
        self.stock("A+", 2)
        self.assertEqual(self.bank.stock_summary(TODAY)["A+"], (2, 900))
        self.assertNotIn("A+", self.bank.low_stock_alerts(TODAY))
        self.assertIn("O-", self.bank.low_stock_alerts(TODAY))

    def test_unknown_people(self):
        with self.assertRaises(BloodBankError):
            self.bank.create_request("P999", 1)
        with self.assertRaises(BloodBankError):
            self.bank.find_donor("D999")

    def test_save_and_load(self):
        self.bank.collect_donation("D001", 450, TODAY)
        path = os.path.join(tempfile.mkdtemp(), "bank.json")
        self.bank.save(path)
        loaded = BloodBank.load(path)
        self.assertEqual((len(loaded), len(loaded.donors), len(loaded.patients)), (1, 1, 2))
        donor = loaded.find_donor("D001")
        self.assertEqual((donor.last_donation, donor.total_donated_ml, donor.donation_count), (TODAY, 450, 1))


if __name__ == "__main__":
    unittest.main()
