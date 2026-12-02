"""
Request - a patient's request for blood
=======================================
A request starts PENDING and moves ONCE to FULFILLED, REJECTED or CANCELLED.
It can never go back. Units needed must be a whole number from 1 to 10.
Every attribute is private; allocated_units returns a tuple COPY, so
nobody can edit the list of issued bags from outside.

Module owner: Loku David Anthony
"""
from datetime import date
from itertools import count

from .exceptions import InvalidDataError, IllegalStateError
from .patient import Patient
from .request_enums import Urgency, RequestStatus


class Request:
    """A request moves PENDING -> FULFILLED / REJECTED / CANCELLED, and never back."""

    MAX_UNITS_PER_REQUEST = 10
    _ids = count(1)

    def __init__(self, patient, units_needed, urgency=Urgency.ROUTINE, requested_on=None):
        if not isinstance(patient, Patient):
            raise InvalidDataError("A request must be made for a registered Patient.")
        if isinstance(units_needed, bool) or not isinstance(units_needed, int):
            raise InvalidDataError("Units needed must be a whole number.")
        if not (1 <= units_needed <= self.MAX_UNITS_PER_REQUEST):
            raise InvalidDataError(
                f"Units needed must be between 1 and {self.MAX_UNITS_PER_REQUEST}.")
        if not isinstance(urgency, Urgency):
            raise InvalidDataError("Urgency must be ROUTINE, URGENT or EMERGENCY.")
        self.__request_id = f"RQ{next(Request._ids):04d}"
        self.__patient = patient
        self.__units_needed = units_needed
        self.__urgency = urgency
        self.__requested_on = requested_on or date.today()
        self.__status = RequestStatus.PENDING
        self.__allocated = []            # unit IDs issued for this request
        self.__note = ""

    @property
    def request_id(self):
        return self.__request_id

    @property
    def patient(self):
        return self.__patient

    @property
    def units_needed(self):
        return self.__units_needed

    @property
    def urgency(self):
        return self.__urgency

    @property
    def requested_on(self):
        return self.__requested_on

    @property
    def status(self):
        return self.__status

    @property
    def is_pending(self):
        return self.__status == RequestStatus.PENDING

    @property
    def allocated_units(self):
        return tuple(self.__allocated)       # tuple copy: callers cannot edit the list

    @property
    def note(self):
        return self.__note

    def _require_pending(self):
        if self.__status != RequestStatus.PENDING:
            raise IllegalStateError(
                f"Request {self.__request_id} is already {self.__status.value}.")

    def mark_fulfilled(self, unit_ids, note=""):
        self._require_pending()
        if len(unit_ids) != self.__units_needed:
            raise IllegalStateError("Cannot fulfil a request with the wrong number of units.")
        self.__allocated = list(unit_ids)
        self.__note = note
        self.__status = RequestStatus.FULFILLED

    def mark_rejected(self, reason):
        self._require_pending()
        self.__note = reason
        self.__status = RequestStatus.REJECTED

    def cancel(self):
        self._require_pending()
        self.__status = RequestStatus.CANCELLED

    def __str__(self):
        return (f"{self.__request_id}: {self.__units_needed} unit(s) for {self.__patient.name} "
                f"[{self.__patient.blood_type}] - {self.__urgency.value} - {self.__status.value}")
