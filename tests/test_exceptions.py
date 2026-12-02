"""Tests for the custom exception hierarchy.

Test owner: Ndikuryayo Leonald
"""
import unittest

from bloodbank.exceptions import (BloodBankError, DonorNotEligibleError, DuplicateRecordError,
                                  IllegalStateError, InvalidDataError, NoCompatibleBloodError)


class TestExceptions(unittest.TestCase):
    def test_every_error_is_a_blood_bank_error(self):
        for error in (InvalidDataError, IllegalStateError, DuplicateRecordError,
                      DonorNotEligibleError, NoCompatibleBloodError):
            self.assertTrue(issubclass(error, BloodBankError), error.__name__)

    def test_invalid_data_is_also_a_value_error(self):
        # multiple inheritance: code that catches ValueError still catches our error
        self.assertTrue(issubclass(InvalidDataError, ValueError))
        with self.assertRaises(ValueError):
            raise InvalidDataError("bad value")

    def test_one_except_catches_all_bank_errors(self):
        for error in (IllegalStateError, NoCompatibleBloodError):
            try:
                raise error("refused")
            except BloodBankError as caught:
                self.assertEqual(str(caught), "refused")

    def test_base_error_is_an_exception(self):
        self.assertTrue(issubclass(BloodBankError, Exception))


if __name__ == "__main__":
    unittest.main()
