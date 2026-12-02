"""
Terminal output helpers (colours and tables)
============================================
Everything the user SEES is printed from here, so the classes in the rest
of the package never print anything themselves (separation of concerns).

Module owner: Elimu Brian Joshua
"""
import os

from .exceptions import BloodBankError

os.system("")                                   # turns on colours in the Windows terminal
RED, GREEN, YELLOW, CYAN, BOLD, DIM, END = ("\033[91m", "\033[92m", "\033[93m",
                                            "\033[96m", "\033[1m", "\033[2m", "\033[0m")


def ok(msg):
    print(f"  {GREEN}OK{END} {msg}")


def refused(msg):
    print(f"  {RED}REFUSED{END} {msg}")


def heading(text):
    print(f"\n{BOLD}{CYAN}{'=' * 70}\n {text}\n{'=' * 70}{END}")


def show_stock(bank, today):
    print(f"\n  {BOLD}Usable stock on {today}{END}")
    print(f"  {'Type':<5} {'Units':>5} {'Total ml':>9}")
    for code, (n, ml) in bank.stock_summary(today).items():
        colour = RED if n < bank.LOW_STOCK_THRESHOLD else GREEN
        print(f"  {code:<5} {colour}{n:>5}{END} {ml:>9}")


def show_donors(bank):
    print("\nRegistered donors")
    if not bank.donors:
        print("  No donors registered yet.")
        return
    for donor in bank.donors:
        print(f"  {donor.person_id}: {donor.name} | {donor.blood_type} | "
              f"Donated: {donor.total_donated_ml} ml across {donor.donation_count} donation(s)")


def show_patients(bank):
    print("\nRegistered patients")
    if not bank.patients:
        print("  No patients registered yet.")
        return
    for patient in bank.patients:
        print(f"  {patient.person_id}: {patient.name} | {patient.blood_type} | "
              f"Blood needed: {patient.blood_needed_ml} ml | Ward: {patient.ward}")


def try_it(label, action):
    """Run an action that SHOULD be refused, and show the system refusing it."""
    try:
        action()
        print(f"  {YELLOW}!! {label} was accepted (unexpected){END}")
    except (BloodBankError, ValueError, AttributeError, TypeError) as e:
        refused(f"{label}: {type(e).__name__}: {e}")
