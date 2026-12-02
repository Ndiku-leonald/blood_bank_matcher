"""
BloodBank - the stock and the matching engine
=============================================
ENCAPSULATION: the stock, donors, patients and requests are PRIVATE
(__stock ...). Outside code only gets read-only COPIES (bank.units returns a
tuple), so nobody can add, remove or edit a bag without going through a
method that validates first.

RELATIONSHIPS (1 : N = one-to-many)
    BloodBank  o--  BloodUnit, Donor, Patient   aggregation   1 : N
    BloodBank  *--  Request                     composition   1 : N
    BloodBank  -->  MatchingStrategy            association   1 : N

process_request() is ALL-OR-NOTHING: if anything fails, every reserved bag
is released, so the stock is never half-changed.
POLYMORPHISM + DUCK TYPING: process_request() just calls strategy.select();
any object with select() and name works, even one that does not inherit
from MatchingStrategy.
save() / load() keep the data in a JSON file between runs.

Module owner: Ndikuryayo Leonald (team lead)
"""
import json
from datetime import date

from .blood_type import BloodType
from .blood_unit import BloodUnit
from .donor import Donor
from .emergency_strategy import EmergencyStrategy
from .exceptions import (BloodBankError, DuplicateRecordError, IllegalStateError,
                         InvalidDataError, NoCompatibleBloodError)
from .matching_strategy import MatchingStrategy
from .normal_strategy import NormalStrategy
from .patient import Patient
from .request import Request
from .request_enums import Urgency
from .unit_status import UnitStatus


class BloodBank:
    LOW_STOCK_THRESHOLD = 2          # units per type before an alert is raised

    def __init__(self, name):
        if not isinstance(name, str) or not name.strip():
            raise InvalidDataError("Blood bank name cannot be empty.")
        self.__name = name.strip()
        self.__stock = {}            # unit_id -> BloodUnit       (aggregation 1 : N)
        self.__donors = {}           # donor_id -> Donor          (aggregation 1 : N)
        self.__patients = {}         # patient_id -> Patient      (aggregation 1 : N)
        self.__requests = []         # Request objects it created (composition 1 : N)
        self.__default_strategies = {
            Urgency.ROUTINE: NormalStrategy(),
            Urgency.URGENT: NormalStrategy(),
            Urgency.EMERGENCY: EmergencyStrategy(),
        }

    # ------------------------------------------------------------------ read-only views
    @property
    def name(self):
        return self.__name

    @property
    def units(self):
        """A tuple COPY of all units - editing it cannot change the real stock."""
        return tuple(self.__stock.values())

    @property
    def donors(self):
        return tuple(self.__donors.values())

    @property
    def patients(self):
        return tuple(self.__patients.values())

    @property
    def requests(self):
        return tuple(self.__requests)

    def __len__(self):
        return len(self.__stock)

    def __contains__(self, unit_id):
        return unit_id in self.__stock

    # ------------------------------------------------------------------ registration
    def register_donor(self, donor):
        if not isinstance(donor, Donor):
            raise InvalidDataError("Only Donor objects can be registered as donors.")
        if donor.person_id in self.__donors:
            raise DuplicateRecordError(f"Donor {donor.person_id} is already registered.")
        self.__donors[donor.person_id] = donor
        return donor

    def register_patient(self, patient):
        if not isinstance(patient, Patient):
            raise InvalidDataError("Only Patient objects can be registered as patients.")
        if patient.person_id in self.__patients:
            raise DuplicateRecordError(f"Patient {patient.person_id} is already registered.")
        self.__patients[patient.person_id] = patient
        return patient

    def find_donor(self, donor_id):
        try:
            return self.__donors[str(donor_id).strip().upper()]
        except KeyError:
            raise BloodBankError(f"No donor with ID {donor_id}.") from None

    def find_patient(self, patient_id):
        try:
            return self.__patients[str(patient_id).strip().upper()]
        except KeyError:
            raise BloodBankError(f"No patient with ID {patient_id}.") from None

    def find_unit(self, unit_id):
        try:
            return self.__stock[str(unit_id).strip().upper()]
        except KeyError:
            raise BloodBankError(f"No blood unit with ID {unit_id}.") from None

    def requests_for(self, patient_id):
        """Every request made for one patient, oldest first (request history)."""
        patient = self.find_patient(patient_id)
        return [r for r in self.__requests if r.patient is patient]

    # ------------------------------------------------------------------ stock in
    def collect_donation(self, donor_id, volume_ml, on_date):
        """Take blood from a registered, eligible donor and put the bag in stock."""
        donor = self.find_donor(donor_id)
        unit = BloodUnit(donor.blood_type, volume_ml, on_date, donor.person_id)  # validates volume
        donor.record_donation(on_date, int(volume_ml))     # checks eligibility, adds the volume
        self.__stock[unit.unit_id] = unit
        return unit

    def add_unit(self, unit):
        """Add a unit received from another facility."""
        if not isinstance(unit, BloodUnit):
            raise InvalidDataError("Only BloodUnit objects can be stocked.")
        if unit.unit_id in self.__stock:
            raise DuplicateRecordError(f"Unit {unit.unit_id} is already in stock.")
        self.__stock[unit.unit_id] = unit
        return unit

    # ------------------------------------------------------------------ queries
    def usable_units(self, on_date, blood_type=None):
        units = [u for u in self.__stock.values() if u.is_usable(on_date)]
        if blood_type is not None:
            bt = blood_type if isinstance(blood_type, BloodType) else BloodType(blood_type)
            units = [u for u in units if u.blood_type == bt]
        return sorted(units)                               # BloodUnit.__lt__: soonest expiry first

    def compatible_units(self, patient_type, on_date):
        return [u for u in self.usable_units(on_date) if patient_type.can_receive_from(u.blood_type)]

    def stock_summary(self, on_date):
        """{type: (units, total ml)} for every type, counting only usable units."""
        summary = {code: [0, 0] for code in BloodType.VALID_TYPES}
        for u in self.usable_units(on_date):
            summary[u.blood_type.code][0] += 1
            summary[u.blood_type.code][1] += u.volume_ml
        return {code: tuple(v) for code, v in summary.items()}

    def low_stock_alerts(self, on_date):
        return [code for code, (n, _) in self.stock_summary(on_date).items()
                if n < self.LOW_STOCK_THRESHOLD]

    def discard_expired(self, on_date):
        """Remove expired bags from use. Returns the discarded units."""
        expired = [u for u in self.__stock.values()
                   if u.status in (UnitStatus.AVAILABLE, UnitStatus.RESERVED) and u.is_expired(on_date)]
        for u in expired:
            u.discard()
        return expired

    # ------------------------------------------------------------------ requests & matching
    def create_request(self, patient_id, units_needed, urgency=Urgency.ROUTINE, on_date=None):
        request = Request(self.find_patient(patient_id), units_needed, urgency, on_date)
        self.__requests.append(request)
        return request

    def strategy_for(self, urgency):
        return self.__default_strategies[urgency]

    def set_strategy(self, urgency, strategy):
        if not isinstance(strategy, MatchingStrategy):
            raise InvalidDataError("Strategy must be a MatchingStrategy subclass.")
        self.__default_strategies[urgency] = strategy

    def process_request(self, request, on_date, strategy=None):
        """Match and issue blood for a request - ALL or NOTHING.

        Polymorphism: ``strategy.select(...)`` behaves differently depending on
        which strategy object is passed in, but this method is the same.
        Duck typing: an injected object needs select() and name; it need not inherit
        from MatchingStrategy. Stored defaults are separately checked by set_strategy().
        """
        if request not in self.__requests:
            raise InvalidDataError("This request was not created by this blood bank.")
        if not request.is_pending:
            raise IllegalStateError(f"Request {request.request_id} is already {request.status.value}.")
        strategy = strategy or self.strategy_for(request.urgency)
        patient_type = request.patient.blood_type
        candidates = self.compatible_units(patient_type, on_date)
        chosen = strategy.select(patient_type, candidates, request.units_needed, on_date)

        if len(chosen) < request.units_needed:
            reason = (f"Only {len(candidates)} compatible unit(s) for {patient_type} "
                      f"(needs {request.units_needed}); compatible donors: "
                      f"{', '.join(patient_type.compatible_donor_codes())}.")
            request.mark_rejected(reason)
            raise NoCompatibleBloodError(reason)

        # reserve first; if anything goes wrong, undo so stock is never half-changed
        reserved = []
        try:
            for unit in chosen:
                unit.reserve(on_date)
                reserved.append(unit)
        except BloodBankError:
            for unit in reserved:
                unit.release()
            raise
        for unit in reserved:
            unit.issue(request.patient.person_id)
        request.mark_fulfilled([u.unit_id for u in reserved], note=strategy.name)
        return reserved

    # ------------------------------------------------------------------ persistence (JSON)
    def save(self, filename):
        data = {
            "name": self.__name,
            "donors": [_person_to_dict(d) for d in self.__donors.values()],
            "patients": [_person_to_dict(p) for p in self.__patients.values()],
            "units": [u.to_dict() for u in self.__stock.values()],
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    @classmethod
    def load(cls, filename):
        with open(filename, encoding="utf-8") as f:
            data = json.load(f)
        bank = cls(data["name"])
        for d in data["donors"]:
            last = date.fromisoformat(d["last_donation"]) if d.get("last_donation") else None
            bank.register_donor(Donor(d["id"], d["name"], d["phone"],
                                      date.fromisoformat(d["dob"]), d["blood_type"], last,
                                      d.get("total_donated_ml", 0), d.get("donation_count", 0)))
        for p in data["patients"]:
            bank.register_patient(Patient(p["id"], p["name"], p["phone"],
                                          date.fromisoformat(p["dob"]), p["blood_type"], p["ward"],
                                          p.get("diagnosis", ""), p.get("blood_needed_ml", 0)))
        for u in data["units"]:
            bank.add_unit(BloodUnit.from_dict(u))
        return bank

    def __str__(self):
        return f"{self.__name}: {len(self.__stock)} units, {len(self.__donors)} donors"


def _person_to_dict(person):
    d = {"id": person.person_id, "name": person.name, "phone": person.phone,
         "dob": person.date_of_birth.isoformat(), "blood_type": person.blood_type.code}
    if isinstance(person, Donor):
        d["last_donation"] = person.last_donation.isoformat() if person.last_donation else None
        d["total_donated_ml"] = person.total_donated_ml
        d["donation_count"] = person.donation_count
    else:
        d["ward"] = person.ward
        d["diagnosis"] = person.diagnosis
        d["blood_needed_ml"] = person.blood_needed_ml
    return d
