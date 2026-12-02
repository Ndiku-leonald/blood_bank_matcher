"""Tests for the Person hierarchy: abstraction, inheritance, polymorphism and validation.

Test owner: Kanaabi Fred
"""
import unittest
from datetime import date, timedelta

from bloodbank.donor import Donor
from bloodbank.exceptions import InvalidDataError
from bloodbank.patient import Patient
from bloodbank.person import Person


def make_donor():
    return Donor("D001", "Okello Peter", "0772123456", date(1998, 4, 12), "O-")


def make_patient(needed=0):
    return Patient("P001", "Kato Moses", "0774000001", date(1985, 3, 3), "A+", "Surgical Ward",
                   blood_needed_ml=needed)


class TestPersonHierarchy(unittest.TestCase):
    def test_person_is_abstract(self):
        with self.assertRaises(TypeError):
            Person("X1", "Some One", "0772123456", date(2000, 1, 1), "A+")

    def test_subclasses_inherit_person(self):
        self.assertIsInstance(make_donor(), Person)
        self.assertIsInstance(make_patient(), Person)

    def test_polymorphic_introduce_and_role(self):
        people = [make_donor(), make_patient()]
        self.assertEqual([p.role for p in people], ["Donor", "Patient"])
        for p in people:
            self.assertIn(p.name, p.introduce())

    def test_name_validation(self):
        for bad in ["", "   ", "A", None]:
            with self.assertRaises(InvalidDataError):
                Donor("D9", bad, "0772123456", date(2000, 1, 1), "A+")

    def test_name_setter_validates_later_changes(self):
        donor = make_donor()
        with self.assertRaises(InvalidDataError):
            donor.name = ""
        donor.name = "  Okello   P.  "
        self.assertEqual(donor.name, "Okello P.")

    def test_phone_validation(self):
        self.assertTrue(Person.is_valid_phone("+256 772 123 456"))
        self.assertFalse(Person.is_valid_phone("abc"))
        with self.assertRaises(InvalidDataError):
            Donor("D9", "Test Person", "abc", date(2000, 1, 1), "A+")

    def test_future_birth_date_rejected(self):
        with self.assertRaises(InvalidDataError):
            Person.check_birth_date(date.today() + timedelta(days=1))

    def test_blood_type_is_read_only(self):
        with self.assertRaises(AttributeError):
            make_donor().blood_type = "A+"

    def test_patient_ward_required(self):
        with self.assertRaises(InvalidDataError):
            Patient("P9", "Test Person", "0772123456", date(2000, 1, 1), "A+", "")

    def test_patient_blood_needed_validation(self):
        with self.assertRaises(InvalidDataError):
            make_patient(needed=-100)

    def test_patient_suggested_units(self):
        self.assertEqual(make_patient(needed=0).suggested_units(), 1)
        self.assertEqual(make_patient(needed=450).suggested_units(), 1)
        self.assertEqual(make_patient(needed=900).suggested_units(), 2)
        self.assertEqual(make_patient(needed=1000).suggested_units(), 3)


if __name__ == "__main__":
    unittest.main()
