"""
Interactive hospital menu
=========================
Starts with an EMPTY blood bank so staff (or the examiners) can type in
their own donors, patients and blood bags. The menu only USES the classes;
all rules are enforced inside the classes, and every refusal is shown
in red without stopping the program.

Module owner: Elimu Brian Joshua
"""
from .blood_bank import BloodBank
from .blood_unit import BloodUnit
from .donor import Donor
from .exceptions import BloodBankError
from .patient import Patient
from .prompts import (ask_birth_date, ask_blood_type, ask_choice, ask_collection_date,
                      ask_existing_id, ask_integer, ask_phone, ask_text, ask_unique_id)
from .request import Request
from .request_enums import Urgency
from .terminal import BOLD, END, ok, refused, show_donors, show_patients, show_stock

ACTIONS = {
    "1": "Register donor", "2": "Register patient", "3": "Record donor donation",
    "4": "Receive blood from another facility", "5": "Show usable stock",
    "6": "Fulfil patient blood request", "7": "List donors",
    "8": "List patients", "9": "Discard expired blood", "0": "Exit",
}


def register_donor(bank):
    donor_id = ask_unique_id("Donor ID: ", bank.donors, "donor")
    name = ask_text("Donor name: ", min_length=2)
    phone = ask_phone()
    dob = ask_birth_date()
    blood_type = ask_blood_type("Donor blood type (for example O- or A+): ")
    donor = bank.register_donor(Donor(donor_id, name, phone, dob, blood_type))
    ok(donor.introduce())


def register_patient(bank):
    patient_id = ask_unique_id("Patient ID: ", bank.patients, "patient")
    name = ask_text("Patient name: ", min_length=2)
    phone = ask_phone()
    dob = ask_birth_date()
    blood_type = ask_blood_type("Patient blood type (for example O- or A+): ")
    ward = ask_text("Hospital ward: ")
    diagnosis = input("Diagnosis (optional): ").strip()
    blood_needed_ml = ask_integer("How many ml of blood does this patient need? ", 1)
    patient = bank.register_patient(Patient(patient_id, name, phone, dob, blood_type, ward,
                                            diagnosis, blood_needed_ml))
    ok(patient.introduce())


def record_donation(bank, today):
    donor_id = ask_existing_id("Registered donor ID: ", bank.find_donor)
    volume_ml = ask_integer("Blood volume in ml (200-500): ", BloodUnit.MIN_VOLUME_ML, BloodUnit.MAX_VOLUME_ML)
    unit = bank.collect_donation(donor_id, volume_ml, today)
    ok(f"Donation recorded: {unit}")


def receive_blood(bank, today):
    blood_type = ask_blood_type("Blood type of received unit: ")
    volume_ml = ask_integer("Blood volume in ml (200-500): ", BloodUnit.MIN_VOLUME_ML, BloodUnit.MAX_VOLUME_ML)
    collected_on = ask_collection_date(today)
    unit = bank.add_unit(BloodUnit(blood_type, volume_ml, collected_on))
    ok(f"Hospital stock updated: {unit}")


def fulfil_request(bank, today):
    patient_id = ask_existing_id("Registered patient ID: ", bank.find_patient)
    patient = bank.find_patient(patient_id)
    suggested = min(patient.suggested_units(), Request.MAX_UNITS_PER_REQUEST)
    units_needed = ask_integer(f"Number of units needed [suggested {suggested} for {patient.blood_needed_ml} ml]: ",
                               1, Request.MAX_UNITS_PER_REQUEST, default=suggested)
    urgency = Urgency.from_letter(ask_choice("Urgency (r=routine, u=urgent, e=emergency): ", ("r", "u", "e")))
    request = bank.create_request(patient_id, units_needed, urgency, today)
    print(request)
    try:
        for unit in bank.process_request(request, today):
            ok(f"Issued {unit}")
    finally:
        print(request)


def run_menu(today):
    print(f"{BOLD}Blood Bank Matcher - interactive hospital terminal{END} (date {today})")
    print("This session starts with an empty bank; enter your own records below.")
    bank = BloodBank(ask_text("Hospital / blood bank name: "))
    while True:
        print("\n" + "  ".join(f"[{key}] {label}" for key, label in ACTIONS.items()))
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                register_donor(bank)
            elif choice == "2":
                register_patient(bank)
            elif choice == "3":
                record_donation(bank, today)
            elif choice == "4":
                receive_blood(bank, today)
            elif choice == "5":
                show_stock(bank, today)
            elif choice == "6":
                fulfil_request(bank, today)
            elif choice == "7":
                show_donors(bank)
            elif choice == "8":
                show_patients(bank)
            elif choice == "9":
                discarded = bank.discard_expired(today)
                print(f"  Discarded {len(discarded)} expired bag(s).")
            elif choice == "0":
                print("Goodbye.")
                break
            else:
                print("Choose one of the listed menu numbers.")
        except (BloodBankError, ValueError, KeyError) as e:
            refused(str(e))
