"""
Donor - a person who gives blood
================================
INHERITANCE: reuses all of Person's validation through super().__init__().
It only adds what is special about donors: the eligibility rules and a
record of past donations.

Rules enforced:
  * donors must be 18-65 years old;
  * at least 56 days (8 weeks) between whole-blood donations;
  * a donation cannot be dated before the previous one.

Module owner: Kanaabi Fred
"""
from datetime import date

from .blood_type import BloodType
from .exceptions import InvalidDataError, DonorNotEligibleError
from .person import Person


def _whole_number(value, label):
    """Non-negative int check shared by the constructor and record_donation()."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise InvalidDataError(f"{label} must be a non-negative whole number.")
    return value


class Donor(Person):
    """A person who gives blood."""

    MIN_AGE, MAX_AGE = 18, 65
    MIN_DAYS_BETWEEN_DONATIONS = 56          # 8 weeks for whole blood

    def __init__(self, person_id, name, phone, date_of_birth, blood_type, last_donation=None,
                 total_donated_ml=0, donation_count=0):
        super().__init__(person_id, name, phone, date_of_birth, blood_type)   # reuse parent
        if last_donation is not None and not isinstance(last_donation, date):
            raise InvalidDataError("Last donation must be a date or None.")
        self._last_donation = last_donation
        self._total_donated_ml = _whole_number(total_donated_ml, "Total donated volume (ml)")
        self._donation_count = _whole_number(donation_count, "Donation count")

    @property
    def role(self):
        return "Donor"

    @property
    def last_donation(self):
        return self._last_donation

    @property
    def donation_count(self):
        return self._donation_count

    @property
    def total_donated_ml(self):
        return self._total_donated_ml

    def eligibility_problem(self, on_date):
        """Return None if the donor may donate on ``on_date``, else the reason why not."""
        age = self.age_on(on_date)
        if not (self.MIN_AGE <= age <= self.MAX_AGE):
            return f"{self.name} is {age}; donors must be {self.MIN_AGE}-{self.MAX_AGE} years old."
        if self._last_donation is not None:
            gap = (on_date - self._last_donation).days
            if gap < 0:
                return f"{on_date} is before {self.name}'s last donation ({self._last_donation})."
            if gap < self.MIN_DAYS_BETWEEN_DONATIONS:
                wait = self.MIN_DAYS_BETWEEN_DONATIONS - gap
                return f"{self.name} donated {gap} days ago; must wait {wait} more days."
        return None

    def is_eligible(self, on_date):
        return self.eligibility_problem(on_date) is None

    def record_donation(self, on_date, volume_ml=0):
        """Called by the BloodBank only after a successful donation."""
        _whole_number(volume_ml, "Donation volume (ml)")
        problem = self.eligibility_problem(on_date)
        if problem:
            raise DonorNotEligibleError(problem)
        self._last_donation = on_date
        self._donation_count += 1
        self._total_donated_ml += volume_ml

    def introduce(self):
        if self._blood_type.is_universal_donor:
            extra = "I am a universal donor"
        else:
            targets = [c for c in BloodType.VALID_TYPES if self._blood_type.can_donate_to(BloodType(c))]
            extra = f"I can give to {', '.join(targets)}"
        return f"I'm {self.name}, blood type {self._blood_type} donor; {extra}."
