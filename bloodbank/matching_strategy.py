"""
MatchingStrategy - the common interface for choosing blood bags
===============================================================
POLYMORPHISM (Strategy pattern): every strategy has the SAME method

    select(patient_type, candidates, count, on_date) -> list of BloodUnit

but each subclass chooses bags in its own way. The BloodBank calls
strategy.select(...) without knowing WHICH strategy it has, so a new rule
is just one new subclass and no other code changes (Open/Closed principle).

ABSTRACTION: MatchingStrategy is abstract - you cannot create it directly.

Module owner: Andia Rose Christiana
"""
from abc import ABC, abstractmethod


class MatchingStrategy(ABC):
    """Common interface for all matching strategies."""

    name = "Base"

    @abstractmethod
    def select(self, patient_type, candidates, count, on_date):
        """Return a list of exactly ``count`` units chosen from ``candidates``,
        or fewer if not enough are suitable. ``candidates`` are already
        compatible, available and unexpired."""

    def describe(self):
        return self.name

    def __str__(self):
        return self.name
