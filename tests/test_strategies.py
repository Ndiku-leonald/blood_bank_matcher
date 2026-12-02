"""Tests for the matching strategies (polymorphism).

Test owner: Andia Rose Christiana
"""
import unittest
from datetime import date, timedelta

from bloodbank.blood_type import BloodType
from bloodbank.blood_unit import BloodUnit
from bloodbank.emergency_strategy import EmergencyStrategy
from bloodbank.matching_strategy import MatchingStrategy
from bloodbank.normal_strategy import NormalStrategy
from bloodbank.rare_type_saver_strategy import RareTypeSaverStrategy

TODAY = date.today()


class TestStrategies(unittest.TestCase):
    def setUp(self):
        self.ab_pos_late = BloodUnit("AB+", 450, TODAY - timedelta(days=1))
        self.o_neg_soon = BloodUnit("O-", 450, TODAY - timedelta(days=40))
        self.o_pos_mid = BloodUnit("O+", 450, TODAY - timedelta(days=20))
        self.units = [self.ab_pos_late, self.o_neg_soon, self.o_pos_mid]
        self.patient_type = BloodType("AB+")

    def test_base_strategy_is_abstract(self):
        with self.assertRaises(TypeError):
            MatchingStrategy()

    def test_normal_prefers_exact_type(self):
        pick = NormalStrategy().select(self.patient_type, self.units, 1, TODAY)
        self.assertEqual(pick, [self.ab_pos_late])

    def test_emergency_takes_soonest_expiry(self):
        pick = EmergencyStrategy().select(self.patient_type, self.units, 1, TODAY)
        self.assertEqual(pick, [self.o_neg_soon])

    def test_rare_saver_protects_o_negative(self):
        pick = RareTypeSaverStrategy().select(self.patient_type, self.units, 2, TODAY)
        self.assertNotIn(self.o_neg_soon, pick)

    def test_polymorphism_same_call_every_strategy(self):
        for strategy in (NormalStrategy(), EmergencyStrategy(), RareTypeSaverStrategy()):
            self.assertIsInstance(strategy, MatchingStrategy)
            self.assertEqual(len(strategy.select(self.patient_type, self.units, 2, TODAY)), 2)
            self.assertEqual(strategy.describe(), strategy.name)

    def test_never_returns_more_than_requested(self):
        self.assertEqual(len(NormalStrategy().select(self.patient_type, self.units, 10, TODAY)), 3)


if __name__ == "__main__":
    unittest.main()
