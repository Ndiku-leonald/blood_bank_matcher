"""
NormalStrategy - used for ROUTINE and URGENT requests
=====================================================
Prefer the patient's EXACT blood type, then other compatible types.
Inside each group, issue the bag that expires soonest first
(FEFO: First Expiry, First Out), so less blood is wasted.

Module owner: Andia Rose Christiana
"""
from .matching_strategy import MatchingStrategy


class NormalStrategy(MatchingStrategy):
    """Exact type first, then soonest expiry."""

    name = "Normal (exact type first, soonest expiry first)"

    def select(self, patient_type, candidates, count, on_date):
        ordered = sorted(candidates,
                         key=lambda u: (u.blood_type != patient_type, u.expiry_date))
        return ordered[:count]
