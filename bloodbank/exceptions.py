"""
Custom exceptions (data integrity)
==================================
Every rule the system enforces raises its OWN clearly named error.
They all inherit from BloodBankError, so a caller can catch one specific
error, or every blood bank error at once with ``except BloodBankError``.

InvalidDataError also inherits from Python's ValueError (multiple
inheritance), so code that already catches ValueError still works.

Module owner: Ndikuryayo Leonald
"""


class BloodBankError(Exception):
    """Base class for every error raised by the blood bank system."""


class InvalidDataError(BloodBankError, ValueError):
    """Raised when a value is empty, negative, malformed or out of range."""


class IllegalStateError(BloodBankError):
    """Raised when an object is asked to make a transition it is not allowed to make
    (e.g. issuing a unit that was already issued, or reopening a fulfilled request)."""


class DuplicateRecordError(BloodBankError):
    """Raised when a donor, patient or unit ID is registered twice."""


class DonorNotEligibleError(BloodBankError):
    """Raised when a donor tries to donate before the minimum gap has passed
    or is outside the allowed donor age range."""


class NoCompatibleBloodError(BloodBankError):
    """Raised when the bank cannot supply enough compatible, unexpired units."""
