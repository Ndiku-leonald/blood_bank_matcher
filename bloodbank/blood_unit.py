"""
BloodUnit - one bag of blood with a strict life-cycle (state machine)
=====================================================================
ENCAPSULATION: every attribute is private (__name) and read-only from outside.
The expiry date is CALCULATED (collection + 42 days), never typed in.
Status can only move along legal arrows:
      AVAILABLE -> RESERVED -> ISSUED          (ISSUED is final)
      AVAILABLE/RESERVED -> DISCARDED          (DISCARDED is final)
      RESERVED -> AVAILABLE                    (reservation cancelled)
The ONLY place status changes is the private method __change_status(),
so a bag can never be issued twice or used after being thrown away.

Module owner: Stecia Kakande Nabuyinza
"""
from datetime import date, timedelta
from itertools import count

from .blood_type import BloodType
from .exceptions import InvalidDataError, IllegalStateError
from .unit_status import UnitStatus


class BloodUnit:
    """A single blood bag.

    Data integrity rules enforced here:
    * volume must be between 200 and 500 ml;
    * expiry is computed from collection date (42 days for red cells), never typed in;
    * status may only move along the legal arrows above.
    """

    SHELF_LIFE_DAYS = 42
    MIN_VOLUME_ML, MAX_VOLUME_ML = 200, 500

    _ALLOWED = {
        UnitStatus.AVAILABLE: {UnitStatus.RESERVED, UnitStatus.DISCARDED},
        UnitStatus.RESERVED: {UnitStatus.ISSUED, UnitStatus.AVAILABLE, UnitStatus.DISCARDED},
        UnitStatus.ISSUED: set(),          # final
        UnitStatus.DISCARDED: set(),       # final
    }

    _id_counter = count(1)                 # class attribute: shared ID generator

    def __init__(self, blood_type, volume_ml, collected_on, donor_id=None, unit_id=None):
        self.__blood_type = blood_type if isinstance(blood_type, BloodType) else BloodType(blood_type)
        if isinstance(volume_ml, bool) or not isinstance(volume_ml, (int, float)):
            raise InvalidDataError("Volume must be a number of millilitres.")
        if not (self.MIN_VOLUME_ML <= volume_ml <= self.MAX_VOLUME_ML):
            raise InvalidDataError(
                f"Volume {volume_ml} ml is outside {self.MIN_VOLUME_ML}-{self.MAX_VOLUME_ML} ml.")
        if not isinstance(collected_on, date):
            raise InvalidDataError("Collection date must be a date.")
        if collected_on > date.today():
            raise InvalidDataError("Collection date cannot be in the future.")
        self.__volume_ml = int(volume_ml)
        self.__collected_on = collected_on
        self.__expiry_date = collected_on + timedelta(days=self.SHELF_LIFE_DAYS)
        self.__donor_id = donor_id
        self.__unit_id = unit_id or f"BU{next(BloodUnit._id_counter):04d}"
        self.__status = UnitStatus.AVAILABLE
        self.__issued_to = None

    # ---------- read-only public view ----------
    @property
    def unit_id(self):
        return self.__unit_id

    @property
    def blood_type(self):
        return self.__blood_type

    @property
    def volume_ml(self):
        return self.__volume_ml

    @property
    def collected_on(self):
        return self.__collected_on

    @property
    def expiry_date(self):
        return self.__expiry_date

    @property
    def donor_id(self):
        return self.__donor_id

    @property
    def status(self):
        return self.__status

    @property
    def issued_to(self):
        return self.__issued_to

    # ---------- behaviour ----------
    def is_expired(self, on_date):
        return on_date > self.__expiry_date

    def days_to_expiry(self, on_date):
        return (self.__expiry_date - on_date).days

    def is_usable(self, on_date):
        return self.__status == UnitStatus.AVAILABLE and not self.is_expired(on_date)

    def __change_status(self, new_status):
        """Private: the ONLY place status changes, so illegal moves are impossible."""
        if new_status not in self._ALLOWED[self.__status]:
            raise IllegalStateError(
                f"Unit {self.__unit_id} cannot go from {self.__status.value} to {new_status.value}.")
        self.__status = new_status

    def reserve(self, on_date):
        if self.is_expired(on_date):
            raise IllegalStateError(f"Unit {self.__unit_id} expired on {self.__expiry_date}.")
        self.__change_status(UnitStatus.RESERVED)

    def release(self):
        self.__change_status(UnitStatus.AVAILABLE)

    def issue(self, patient_id):
        self.__change_status(UnitStatus.ISSUED)
        self.__issued_to = patient_id

    def discard(self):
        self.__change_status(UnitStatus.DISCARDED)

    # ---------- persistence ----------
    def to_dict(self):
        return {"unit_id": self.__unit_id, "blood_type": self.__blood_type.code,
                "volume_ml": self.__volume_ml, "collected_on": self.__collected_on.isoformat(),
                "donor_id": self.__donor_id, "status": self.__status.name,
                "issued_to": self.__issued_to}

    @classmethod
    def from_dict(cls, data):
        unit = cls(data["blood_type"], data["volume_ml"],
                   date.fromisoformat(data["collected_on"]), data.get("donor_id"), data["unit_id"])
        unit.__status = UnitStatus[data["status"]]
        unit.__issued_to = data.get("issued_to")
        cls._skip_used_id(data["unit_id"])
        return unit

    @classmethod
    def _skip_used_id(cls, unit_id):
        """After loading saved data, make sure new bags never reuse a loaded ID."""
        digits = str(unit_id)[2:]
        if str(unit_id).startswith("BU") and digits.isdigit():
            nxt = next(cls._id_counter)
            cls._id_counter = count(max(nxt, int(digits) + 1))

    # ---------- dunder methods ----------
    def __lt__(self, other):            # sort units: soonest expiry first
        return self.__expiry_date < other.__expiry_date

    def __str__(self):
        return (f"{self.__unit_id} [{self.__blood_type}] {self.__volume_ml}ml "
                f"exp {self.__expiry_date} ({self.__status.value})")

    def __repr__(self):
        return f"BloodUnit({self.__unit_id!r}, {self.__blood_type.code!r})"
