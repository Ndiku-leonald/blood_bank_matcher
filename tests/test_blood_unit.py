"""Tests for BloodUnit: expiry, volume limits and the life-cycle state machine.

Test owner: Stecia Kakande Nabuyinza
"""
import unittest
from datetime import date, timedelta

from bloodbank.blood_unit import BloodUnit
from bloodbank.exceptions import IllegalStateError, InvalidDataError
from bloodbank.unit_status import UnitStatus

TODAY = date.today()


class TestBloodUnit(unittest.TestCase):
    def test_expiry_is_42_days_after_collection(self):
        unit = BloodUnit("A+", 450, TODAY)
        self.assertEqual(unit.expiry_date, TODAY + timedelta(days=42))

    def test_volume_limits(self):
        for bad in [-50, 0, 199, 501, "450", True]:
            with self.assertRaises(InvalidDataError):
                BloodUnit("A+", bad, TODAY)
        BloodUnit("A+", 200, TODAY)
        BloodUnit("A+", 500, TODAY)

    def test_future_collection_date_rejected(self):
        with self.assertRaises(InvalidDataError):
            BloodUnit("A+", 450, TODAY + timedelta(days=1))

    def test_expired_check(self):
        unit = BloodUnit("A+", 450, TODAY - timedelta(days=43))
        self.assertTrue(unit.is_expired(TODAY))
        self.assertFalse(unit.is_usable(TODAY))

    def test_legal_lifecycle(self):
        unit = BloodUnit("A+", 450, TODAY)
        unit.reserve(TODAY)
        unit.issue("P001")
        self.assertEqual((unit.status, unit.issued_to), (UnitStatus.ISSUED, "P001"))
        self.assertTrue(unit.status.is_final)

    def test_cannot_issue_without_reserving(self):
        with self.assertRaises(IllegalStateError):
            BloodUnit("A+", 450, TODAY).issue("P001")

    def test_cannot_issue_twice(self):
        unit = BloodUnit("A+", 450, TODAY)
        unit.reserve(TODAY)
        unit.issue("P001")
        with self.assertRaises(IllegalStateError):
            unit.issue("P002")

    def test_release_returns_to_available(self):
        unit = BloodUnit("A+", 450, TODAY)
        unit.reserve(TODAY)
        unit.release()
        self.assertEqual(unit.status, UnitStatus.AVAILABLE)

    def test_discarded_is_final(self):
        unit = BloodUnit("A+", 450, TODAY)
        unit.discard()
        with self.assertRaises(IllegalStateError):
            unit.reserve(TODAY)

    def test_cannot_reserve_expired_unit(self):
        unit = BloodUnit("A+", 450, TODAY - timedelta(days=60))
        with self.assertRaises(IllegalStateError):
            unit.reserve(TODAY)

    def test_status_cannot_be_set_directly(self):
        unit = BloodUnit("A+", 450, TODAY)
        with self.assertRaises(AttributeError):
            unit.status = UnitStatus.ISSUED

    def test_sorting_by_expiry(self):
        late = BloodUnit("A+", 450, TODAY)
        soon = BloodUnit("A+", 450, TODAY - timedelta(days=30))
        self.assertIs(sorted([late, soon])[0], soon)

    def test_dict_round_trip_and_no_id_reuse(self):
        unit = BloodUnit("B-", 300, TODAY, "D001", unit_id="BU9000")
        unit.reserve(TODAY)
        copy = BloodUnit.from_dict(unit.to_dict())
        self.assertEqual((copy.unit_id, copy.blood_type.code, copy.status), ("BU9000", "B-", UnitStatus.RESERVED))
        self.assertGreater(int(BloodUnit("A+", 450, TODAY).unit_id[2:]), 9000)


if __name__ == "__main__":
    unittest.main()
