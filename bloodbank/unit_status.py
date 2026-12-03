"""
UnitStatus - the four states a blood bag can be in
==================================================
An Enum gives a FIXED list of allowed values, so a typo such as
"Isued" is impossible: only these four states exist.

      AVAILABLE -> RESERVED -> ISSUED          (ISSUED is final)
      AVAILABLE/RESERVED -> DISCARDED          (DISCARDED is final)

Module owner: Stecia Kakande Nabuyinza
"""
from enum import Enum


class UnitStatus(Enum):
    AVAILABLE = "Available"
    RESERVED = "Reserved"
    ISSUED = "Issued"
    DISCARDED = "Discarded"

    @property
    def is_final(self):
        """ISSUED and DISCARDED bags can never change again."""
        return self in (UnitStatus.ISSUED, UnitStatus.DISCARDED)
