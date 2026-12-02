"""
RareTypeSaverStrategy - for times of shortage
=============================================
Protects rare and universal stock. It uses the most COMMON compatible
blood types first, so O- and AB- stay available for patients who have
no other option (an O- patient can ONLY receive O- blood).

Module owner: Andia Rose Christiana
"""
from .blood_type import BloodType
from .matching_strategy import MatchingStrategy


class RareTypeSaverStrategy(MatchingStrategy):
    """Common types first, rare types last."""

    name = "Rare-type saver (common types first)"

    def select(self, patient_type, candidates, count, on_date):
        ordered = sorted(candidates,
                         key=lambda u: (-BloodType.RARITY_RANK[u.blood_type.code], u.expiry_date))
        return ordered[:count]
