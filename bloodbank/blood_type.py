"""
BloodType - a small value object that knows the transfusion rules
=================================================================
ENCAPSULATION: the code ('O-', 'AB+' ...) is private and read-only.
The compatibility table is a CLASS attribute shared by every object.
DUNDER METHODS: __eq__ / __hash__ / __str__ make it behave like a built-in value.

KEY FACTS: O- can give to everyone (universal donor);
           AB+ can receive from everyone (universal recipient).

Module owner: Ndikuryayo Leonald
"""
from .exceptions import InvalidDataError


class BloodType:
    """One of the 8 ABO/Rh blood types, e.g. ``BloodType("O-")``.

    The compatibility table maps a RECIPIENT type to the DONOR types it may
    safely receive (red cell transfusion rules).
    """

    VALID_TYPES = ("O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+")

    # recipient -> donors it can receive from
    _CAN_RECEIVE_FROM = {
        "O-":  {"O-"},
        "O+":  {"O-", "O+"},
        "A-":  {"O-", "A-"},
        "A+":  {"O-", "O+", "A-", "A+"},
        "B-":  {"O-", "B-"},
        "B+":  {"O-", "O+", "B-", "B+"},
        "AB-": {"O-", "A-", "B-", "AB-"},
        "AB+": {"O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"},
    }

    # how rare each type is (lower = rarer); used by RareTypeSaverStrategy
    RARITY_RANK = {"AB-": 0, "B-": 1, "O-": 2, "A-": 3,
                   "AB+": 4, "B+": 5, "A+": 6, "O+": 7}

    def __init__(self, code):
        if not isinstance(code, str):
            raise InvalidDataError("Blood type must be text such as 'O-'.")
        code = code.strip().upper()
        if code not in self.VALID_TYPES:
            raise InvalidDataError(
                f"'{code}' is not a valid blood type. Use one of {', '.join(self.VALID_TYPES)}.")
        self.__code = code          # private: a blood type never changes after creation

    @property
    def code(self):
        """Read-only access to the type code (no setter = immutable)."""
        return self.__code

    def can_receive_from(self, donor_type):
        """True if a patient of THIS type may receive blood of ``donor_type``."""
        return donor_type.code in self._CAN_RECEIVE_FROM[self.__code]

    def can_donate_to(self, recipient_type):
        """True if blood of THIS type may be given to ``recipient_type``."""
        return recipient_type.can_receive_from(self)

    def compatible_donor_codes(self):
        """Sorted list of donor codes this recipient can accept."""
        return sorted(self._CAN_RECEIVE_FROM[self.__code])

    def compatible_recipient_codes(self):
        """Sorted list of recipient codes that can safely receive THIS type."""
        return sorted(code for code, donors in self._CAN_RECEIVE_FROM.items() if self.__code in donors)

    @classmethod
    def all_types(cls):
        """Every valid blood type as a BloodType object, in the standard order."""
        return [cls(code) for code in cls.VALID_TYPES]

    @property
    def is_universal_donor(self):
        return self.__code == "O-"

    @property
    def is_universal_recipient(self):
        return self.__code == "AB+"

    # --- dunder methods: make BloodType behave like a built-in value ---
    def __eq__(self, other):
        return isinstance(other, BloodType) and self.__code == other.__code

    def __hash__(self):                 # needed because we defined __eq__
        return hash(self.__code)

    def __str__(self):
        return self.__code

    def __repr__(self):
        return f"BloodType('{self.__code}')"
