"""Tests for the lookup helpers: recipients per blood type, unit lookup and request history.

Test owner: Ndikuryayo Leonald
"""
import unittest
from datetime import date

from bloodbank.blood_bank import BloodBank
from bloodbank.blood_type import BloodType
from bloodbank.blood_unit import BloodUnit
from bloodbank.exceptions import BloodBankError
from bloodbank.patient import Patient
from bloodbank.request_enums import Urgency

TODAY = date.today()


class TestBloodTypeAdditions(unittest.TestCase):
    def test_o_negative_can_give_to_everyone(self):
        self.assertEqual(len(BloodType("O-").compatible_recipient_codes()), 8)

    def test_ab_positive_can_only_give_to_ab_positive(self):
        self.assertEqual(BloodType("AB+").compatible_recipient_codes(), ["AB+"])

    def test_recipients_match_donor_table(self):
        for donor in BloodType.all_types():
            for code in donor.compatible_recipient_codes():
                self.assertTrue(donor.can_donate_to(BloodType(code)))

    def test_all_types(self):
        self.assertEqual([t.code for t in BloodType.all_types()], list(BloodType.VALID_TYPES))


class TestBankLookups(unittest.TestCase):
    def setUp(self):
        self.bank = BloodBank("Test Bank")
        self.bank.register_patient(Patient("P001", "Kato Moses", "0774000001", date(1985, 3, 3), "A+", "Ward A"))
        self.bank.register_patient(Patient("P002", "Opio Daniel", "0774000003", date(2003, 12, 1), "O-", "Ward B"))

    def test_find_unit(self):
        unit = self.bank.add_unit(BloodUnit("A+", 450, TODAY))
        self.assertIs(self.bank.find_unit(unit.unit_id.lower()), unit)
        with self.assertRaises(BloodBankError):
            self.bank.find_unit("BU9999")

    def test_requests_for_patient(self):
        first = self.bank.create_request("P001", 1, Urgency.ROUTINE, TODAY)
        self.bank.create_request("P002", 1, Urgency.EMERGENCY, TODAY)
        second = self.bank.create_request("p001", 2, Urgency.URGENT, TODAY)
        self.assertEqual(self.bank.requests_for("P001"), [first, second])
        with self.assertRaises(BloodBankError):
            self.bank.requests_for("P999")


if __name__ == "__main__":
    unittest.main()
