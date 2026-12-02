"""Tests for Request and its enumerations.

Test owner: Loku David Anthony
"""
import unittest
from datetime import date

from bloodbank.donor import Donor
from bloodbank.exceptions import IllegalStateError, InvalidDataError
from bloodbank.patient import Patient
from bloodbank.request import Request
from bloodbank.request_enums import RequestStatus, Urgency


def make_patient():
    return Patient("P001", "Kato Moses", "0774000001", date(1985, 3, 3), "A+", "Surgical Ward")


class TestRequest(unittest.TestCase):
    def test_valid_request_starts_pending(self):
        request = Request(make_patient(), 2, Urgency.URGENT)
        self.assertEqual(request.status, RequestStatus.PENDING)
        self.assertTrue(request.is_pending)
        self.assertTrue(request.request_id.startswith("RQ"))

    def test_units_must_be_1_to_10(self):
        for bad in [0, -1, 11, 2.5, "2", True]:
            with self.assertRaises(InvalidDataError):
                Request(make_patient(), bad)

    def test_only_patients_can_request(self):
        donor = Donor("D001", "Okello Peter", "0772123456", date(1998, 4, 12), "O-")
        with self.assertRaises(InvalidDataError):
            Request(donor, 1)

    def test_urgency_must_be_enum(self):
        with self.assertRaises(InvalidDataError):
            Request(make_patient(), 1, "urgent")

    def test_no_transition_after_fulfilled(self):
        request = Request(make_patient(), 1)
        request.mark_fulfilled(["BU1"])
        for action in (lambda: request.mark_rejected("x"), request.cancel, lambda: request.mark_fulfilled(["BU2"])):
            with self.assertRaises(IllegalStateError):
                action()

    def test_wrong_number_of_units(self):
        with self.assertRaises(IllegalStateError):
            Request(make_patient(), 2).mark_fulfilled(["BU1"])

    def test_rejection_keeps_reason(self):
        request = Request(make_patient(), 1)
        request.mark_rejected("No A+ blood")
        self.assertEqual((request.status, request.note), (RequestStatus.REJECTED, "No A+ blood"))

    def test_allocated_units_cannot_be_edited(self):
        request = Request(make_patient(), 1)
        request.mark_fulfilled(["BU1"])
        with self.assertRaises(AttributeError):
            request.allocated_units.append("BU9")

    def test_urgency_from_letter(self):
        self.assertEqual(Urgency.from_letter("E"), Urgency.EMERGENCY)
        with self.assertRaises(ValueError):
            Urgency.from_letter("x")


if __name__ == "__main__":
    unittest.main()
