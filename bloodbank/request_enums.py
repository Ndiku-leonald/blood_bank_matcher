"""
Urgency and RequestStatus - fixed lists of allowed values
=========================================================
Urgency decides which matching strategy the bank uses by default:
    ROUTINE / URGENT -> NormalStrategy      EMERGENCY -> EmergencyStrategy

RequestStatus is the life-cycle of a request:
    PENDING -> FULFILLED / REJECTED / CANCELLED   (one move only, never back)

Module owner: Loku David Anthony
"""
from enum import Enum


class Urgency(Enum):
    ROUTINE = "Routine"
    URGENT = "Urgent"
    EMERGENCY = "Emergency"

    @classmethod
    def from_letter(cls, letter):
        """'r', 'u' or 'e' (any case) -> the matching Urgency, used by the terminal menu."""
        table = {"r": cls.ROUTINE, "u": cls.URGENT, "e": cls.EMERGENCY}
        try:
            return table[str(letter).strip().lower()]
        except KeyError:
            raise ValueError("Urgency must be r (routine), u (urgent) or e (emergency).") from None


class RequestStatus(Enum):
    PENDING = "Pending"
    FULFILLED = "Fulfilled"
    REJECTED = "Rejected"
    CANCELLED = "Cancelled"
