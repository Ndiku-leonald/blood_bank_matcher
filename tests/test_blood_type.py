"""Tests for BloodType: valid codes, compatibility rules and immutability.

Run all tests from the project folder:  python -m unittest discover tests -v
Test owner: Stecia Kakande Nabuyinza
"""
import unittest

from bloodbank.blood_type import BloodType
from bloodbank.exceptions import InvalidDataError


class TestBloodType(unittest.TestCase):
    def test_valid_types_are_normalised(self):
        self.assertEqual(BloodType(" ab+ ").code, "AB+")

    def test_invalid_type_rejected(self):
        for bad in ["C+", "", "O", None, 5]:
            with self.assertRaises(InvalidDataError):
                BloodType(bad)

    def test_o_negative_is_universal_donor(self):
        o_neg = BloodType("O-")
        self.assertTrue(o_neg.is_universal_donor)
        for code in BloodType.VALID_TYPES:
            self.assertTrue(o_neg.can_donate_to(BloodType(code)), code)

    def test_ab_positive_is_universal_recipient(self):
        ab_pos = BloodType("AB+")
        self.assertTrue(ab_pos.is_universal_recipient)
        for code in BloodType.VALID_TYPES:
            self.assertTrue(ab_pos.can_receive_from(BloodType(code)), code)

    def test_o_negative_patient_only_takes_o_negative(self):
        self.assertEqual(BloodType("O-").compatible_donor_codes(), ["O-"])

    def test_incompatible_pairs(self):
        self.assertFalse(BloodType("A+").can_donate_to(BloodType("B+")))
        self.assertFalse(BloodType("O+").can_donate_to(BloodType("O-")))   # Rh+ cannot go to Rh-
        self.assertFalse(BloodType("AB+").can_donate_to(BloodType("A+")))

    def test_equality_and_hash(self):
        self.assertEqual(BloodType("A+"), BloodType("a+"))
        self.assertEqual(len({BloodType("A+"), BloodType("A+")}), 1)

    def test_code_is_read_only(self):
        with self.assertRaises(AttributeError):
            BloodType("A+").code = "B+"


if __name__ == "__main__":
    unittest.main()
