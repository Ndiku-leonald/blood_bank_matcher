"""
EmergencyStrategy - used for EMERGENCY requests
===============================================
In an emergency, speed matters more than an exact match, so ANY
compatible bag is acceptable. Bags are taken strictly in order of
expiry date (soonest first), which also wastes the least blood.

Module owner: Andia Rose Christiana
"""
from .matching_strategy import MatchingStrategy


class EmergencyStrategy(MatchingStrategy):
    """Any compatible bag, soonest expiry first."""

    name = "Emergency (any compatible, soonest expiry first)"

    def select(self, patient_type, candidates, count, on_date):
        return sorted(candidates, key=lambda u: u.expiry_date)[:count]
