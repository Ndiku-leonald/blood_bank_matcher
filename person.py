"""
Person - the abstract parent of Donor and Patient
=================================================
ABSTRACTION: Person is an abstract base class (ABC). You cannot create a
             plain Person(); only a Donor or a Patient.
INHERITANCE: ID, name, phone, date-of-birth and blood-type validation are
             written ONCE here and REUSED by Donor and Patient through
             super().__init__(...)  (hierarchical inheritance: one parent,
             two sibling children).
POLYMORPHISM: every Person has ``role`` and ``introduce()``; each subclass
             answers in its own way, so one loop can print donors AND patients.

DESIGN RISK OF INHERITANCE (Milestone 3): using inheritance for a 'has-a'
relationship (e.g. ``class BloodBank(list)`` would expose append() and skip
validation). We avoided it: inheritance only for true 'is-a' (a Donor IS a
Person), one level deep; composition/aggregation for 'has-a'.

Module owner: Kanaabi Fred
"""
import re
from abc import ABC, abstractmethod
from datetime import date

from .blood_type import BloodType
from .exceptions import InvalidDataError


class Person(ABC):
    """Abstract base class: you cannot create a plain Person, only a Donor or Patient."""

    _PHONE_PATTERN = re.compile(r"^\+?\d{9,13}$")     # e.g. 0772123456 or +256772123456

    def __init__(self, person_id, name, phone, date_of_birth, blood_type):
        self._person_id = self._validate_id(person_id)
        self.name = name                    # goes through the validating setter
        self.phone = phone
        self._date_of_birth = self.check_birth_date(date_of_birth)
        self._blood_type = blood_type if isinstance(blood_type, BloodType) else BloodType(blood_type)

    # ---------- validation helpers (shared by subclasses and the terminal) ----------
    @staticmethod
    def _validate_id(value):
        if not isinstance(value, str) or not value.strip():
            raise InvalidDataError("ID cannot be empty.")
        return value.strip().upper()

    @staticmethod
    def check_birth_date(value):
        """Return ``value`` if it is a real date in the past, else raise InvalidDataError."""
        if not isinstance(value, date):
            raise InvalidDataError("Date of birth must be a date object.")
        if value >= date.today():
            raise InvalidDataError("Date of birth must be in the past.")
        return value

    @classmethod
    def is_valid_phone(cls, value):
        """True for 9-13 digits with an optional leading + (spaces are ignored)."""
        return bool(cls._PHONE_PATTERN.fullmatch(str(value).replace(" ", "")))

    # ---------- encapsulated attributes ----------
    @property
    def person_id(self):
        return self._person_id

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not isinstance(value, str) or len(value.strip()) < 2:
            raise InvalidDataError("Name cannot be empty and must have at least 2 letters.")
        self._name = " ".join(value.split())

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        value = str(value).replace(" ", "")
        if not self.is_valid_phone(value):
            raise InvalidDataError(f"'{value}' is not a valid phone number.")
        self._phone = value

    @property
    def blood_type(self):
        """Read-only: blood type is fixed once recorded."""
        return self._blood_type

    @property
    def date_of_birth(self):
        return self._date_of_birth

    def age_on(self, on_date=None):
        on_date = on_date or date.today()
        dob = self._date_of_birth
        return on_date.year - dob.year - ((on_date.month, on_date.day) < (dob.month, dob.day))

    # ---------- polymorphic interface ----------
    @property
    @abstractmethod
    def role(self):
        """Every subclass must say what role it plays."""

    @abstractmethod
    def introduce(self):
        """Every subclass must describe itself (polymorphic)."""

    def __str__(self):
        return f"{self.role}: {self._name} ({self._blood_type})"
