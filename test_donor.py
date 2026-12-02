"""Tests for Donor eligibility rules and donation records.

Test owner: Kanaabi Fred
"""
import unittest
from datetime import date, timedelta

from bloodbank.donor import Donor
from bloodbank.exceptions import DonorNotEligibleError, InvalidDataError

TODAY = date.today()


def make_donor(dob=date(1998, 4, 12), last=None):
    return Donor("D001", "Okello Peter", "0772123456", dob, "O-", last)


class TestDonorEligibility(unittest.TestCase):
    def test_first_time_adult_donor_is_eligible(self):
        self.assertTrue(make_donor().is_eligible(TODAY))

    def test_too_young(self):
        self.assertFalse(make_donor(dob=date(TODAY.year - 15, 1, 1)).is_eligible(TODAY))

    def test_too_old(self):
        self.assertFalse(make_donor(dob=date(TODAY.year - 70, 1, 1)).is_eligible(TODAY))

    def test_56_day_gap(self):
        donor = make_donor(last=TODAY - timedelta(days=55))
        self.assertFalse(donor.is_eligible(TODAY))
        self.assertTrue(donor.is_eligible(TODAY + timedelta(days=1)))

    def test_record_donation_updates_totals_and_blocks_repeat(self):
        donor = make_donor()
        donor.record_donation(TODAY, 450)
        self.assertEqual((donor.donation_count, donor.total_donated_ml, donor.last_donation), (1, 450, TODAY))
        with self.assertRaises(DonorNotEligibleError):
            donor.record_donation(TODAY + timedelta(days=10), 450)
        self.assertEqual(donor.total_donated_ml, 450)        # refused donation adds nothing

    def test_donation_before_last_donation_rejected(self):
        donor = make_donor(last=TODAY)
        with self.assertRaises(DonorNotEligibleError):
            donor.record_donation(TODAY - timedelta(days=100), 450)

    def test_bad_totals_rejected(self):
        for kwargs in ({"total_donated_ml": -1}, {"donation_count": -2}, {"donation_count": True}):
            with self.assertRaises(InvalidDataError):
                Donor("D9", "Test Person", "0772123456", date(2000, 1, 1), "A+", **kwargs)

    def test_bad_donation_volume_rejected(self):
        with self.assertRaises(InvalidDataError):
            make_donor().record_donation(TODAY, -450)

    def test_universal_donor_introduction(self):
        self.assertIn("universal donor", make_donor().introduce())


if __name__ == "__main__":
    unittest.main()
