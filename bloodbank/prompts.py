"""
Keyboard input helpers for the interactive menu
===============================================
Every ask_* function keeps asking until the answer is valid, so one typing
mistake never crashes the program or loses what was already entered.
The checks reuse the SAME rules as the classes (Person.is_valid_phone,
Person.check_birth_date, BloodType(...)), so the rules live in one place.

Module owner: Elimu Brian Joshua
"""
from datetime import date

from .blood_type import BloodType
from .exceptions import BloodBankError
from .person import Person
from .terminal import refused


def ask_value(prompt, convert=str, validate=None):
    while True:
        try:
            value = convert(input(prompt).strip())
            if validate is not None:
                validate(value)
            return value
        except (BloodBankError, ValueError) as error:
            refused(f"{error} Please try that field again.")


def ask_text(prompt, min_length=1, validate=None):
    def check(value):
        if len(value) < min_length:
            raise ValueError(f"Enter at least {min_length} character(s).")
        if validate is not None:
            validate(value)

    return ask_value(prompt, validate=check)


def ask_unique_id(prompt, records, record_type):
    def check(value):
        if any(record.person_id == value.upper() for record in records):
            raise ValueError(f"That {record_type} ID is already registered.")

    return ask_text(prompt, validate=check)


def ask_existing_id(prompt, lookup):
    return ask_text(prompt, validate=lookup)


def ask_choice(prompt, choices):
    def normalize(value):
        value = value.lower()
        if value not in choices:
            raise ValueError(f"Choose one of: {', '.join(choices)}.")
        return value

    return ask_value(prompt, convert=normalize)


def ask_phone():
    def normalize_and_check(value):
        value = value.replace(" ", "")
        if not Person.is_valid_phone(value):
            raise ValueError("Enter a valid phone number containing 9-13 digits, optionally prefixed by +.")
        return value

    return ask_value("Phone number: ", convert=normalize_and_check)


def ask_birth_date():
    def parse_and_validate(value):
        return Person.check_birth_date(date.fromisoformat(value))

    return ask_value("Date of birth (YYYY-MM-DD): ", convert=parse_and_validate)


def ask_blood_type(prompt):
    return ask_value(prompt, convert=BloodType)


def ask_integer(prompt, minimum, maximum=None, default=None):
    def convert(value):
        if value == "" and default is not None:
            return default
        return int(value)

    def check(value):
        if value < minimum or (maximum is not None and value > maximum):
            limit = f"{minimum} to {maximum}" if maximum is not None else f"at least {minimum}"
            raise ValueError(f"Enter a number from {limit}.")

    return ask_value(prompt, convert=convert, validate=check)


def ask_collection_date(today):
    def parse(value):
        chosen = date.fromisoformat(value) if value else today
        if chosen > today:
            raise ValueError("Collection date cannot be in the future.")
        return chosen

    return ask_value(f"Collection date YYYY-MM-DD [today {today}]: ", convert=parse)
