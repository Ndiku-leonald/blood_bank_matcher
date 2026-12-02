"""
Patient - a person who needs blood
==================================
INHERITANCE: reuses all of Person's validation through super().__init__().
It adds the ward, an optional diagnosis and how much blood is needed.
POLYMORPHISM: introduce() answers differently from Donor.introduce().

Module owner: Kanaabi Fred
"""
import math

from .exceptions import InvalidDataError
from .person import Person


class Patient(Person):
    """A person who needs blood."""

    STANDARD_BAG_ML = 450                 # a typical whole-blood bag

    def __init__(self, person_id, name, phone, date_of_birth, blood_type, ward, diagnosis="",
                 blood_needed_ml=0):
        super().__init__(person_id, name, phone, date_of_birth, blood_type)   # reuse parent
        if not isinstance(ward, str) or not ward.strip():
            raise InvalidDataError("Ward cannot be empty.")
        if isinstance(blood_needed_ml, bool) or not isinstance(blood_needed_ml, int) or blood_needed_ml < 0:
            raise InvalidDataError("Blood needed must be a non-negative whole number of millilitres.")
        self._ward = ward.strip()
        self._diagnosis = diagnosis.strip() if isinstance(diagnosis, str) else ""
        self._blood_needed_ml = blood_needed_ml

    @property
    def role(self):
        return "Patient"

    @property
    def ward(self):
        return self._ward

    @property
    def diagnosis(self):
        return self._diagnosis

    @property
    def blood_needed_ml(self):
        return self._blood_needed_ml

    def suggested_units(self, bag_ml=STANDARD_BAG_ML):
        """How many standard bags cover ``blood_needed_ml`` (at least 1)."""
        return max(1, math.ceil(self._blood_needed_ml / bag_ml)) if self._blood_needed_ml else 1

    def introduce(self):
        accept = ", ".join(self._blood_type.compatible_donor_codes())
        if self._blood_type.is_universal_recipient:
            accept = "any type (universal recipient)"
        return f"I'm {self.name}, blood type {self._blood_type} patient in {self._ward}; I can receive {accept}."
