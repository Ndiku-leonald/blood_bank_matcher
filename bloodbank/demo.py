"""
Guided presentation demo (8 scenes)
===================================
Loads sample donors and patients, then shows every OOP idea working:

  Scene 1  people introduce themselves ........ polymorphism
  Scene 2  donations get automatic expiry ..... encapsulation
  Scene 3  bad data and illegal actions refused  data integrity
  Scene 4  routine request (Normal strategy)
  Scene 5  same patient, 4 strategies ......... polymorphism + duck typing
  Scene 6  emergency request
  Scene 7  impossible request rejected safely . all-or-nothing
  Scene 8  discard expired, low stock, save to file

Module owner: Elimu Brian Joshua
"""
from datetime import date, timedelta

from .blood_bank import BloodBank
from .blood_type import BloodType
from .blood_unit import BloodUnit
from .donor import Donor
from .emergency_strategy import EmergencyStrategy
from .exceptions import BloodBankError
from .normal_strategy import NormalStrategy
from .patient import Patient
from .rare_type_saver_strategy import RareTypeSaverStrategy
from .request_enums import Urgency
from .terminal import BOLD, DIM, END, GREEN, RED, YELLOW, heading, ok, refused, show_stock, try_it

DATA_FILE = "blood_bank_data.json"


class DuckTypedStrategy:
    """Has the same select() method and name as a strategy, but does NOT inherit
    from MatchingStrategy. Python only cares that the method exists (duck typing)."""

    name = "Duck typed (no MatchingStrategy parent)"

    def select(self, patient_type, candidates, count, on_date):
        return sorted(candidates, key=lambda unit: unit.expiry_date)[:count]


def build_bank():
    """A bank with 8 sample donors and 3 sample patients."""
    bank = BloodBank("Mukono Regional Blood Bank")
    donors = [
        Donor("D001", "Okello Peter", "0772123456", date(1998, 4, 12), "O-"),
        Donor("D002", "Nakato Faith", "0701234567", date(2001, 9, 3), "A+"),
        Donor("D003", "Mugisha Brian", "+256752000111", date(1995, 1, 20), "B+"),
        Donor("D004", "Auma Grace", "0788765432", date(2000, 6, 30), "O+"),
        Donor("D005", "Ssenyonga John", "0756111222", date(1990, 11, 5), "AB+"),
        Donor("D006", "Achieng Ruth", "0703555666", date(1999, 2, 14), "A+"),
        Donor("D007", "Tumusiime Ivan", "0789333444", date(1997, 8, 18), "O-"),
        Donor("D008", "Nabirye Joan", "0757222333", date(2002, 3, 9), "A-"),
    ]
    for d in donors:
        bank.register_donor(d)
    patients = [
        Patient("P001", "Kato Moses", "0774000001", date(1985, 3, 3), "A+", "Surgical Ward", "Hip surgery", 900),
        Patient("P002", "Namuli Sarah", "0774000002", date(1992, 7, 7), "AB+", "Maternity", "Post-partum bleeding", 1350),
        Patient("P003", "Opio Daniel", "0774000003", date(2003, 12, 1), "O-", "Emergency", "Road accident", 1350),
    ]
    for p in patients:
        bank.register_patient(p)
    return bank


def run_demo(today, auto=False):
    def scene(number, title):
        if not auto:
            input(f"\n{DIM}[Enter] for scene {number}...{END}")
        heading(f"SCENE {number}: {title}")

    print(f"{BOLD}BLOOD BANK MATCHER{END} - CSC2105 OOP group project (demo date {today})")

    scene(1, "Set up the bank and register people")
    bank = build_bank()
    ok(f"{bank}")
    print(f"\n  {BOLD}Polymorphism: one loop calls introduce() on Donors AND Patients{END}")
    for person in list(bank.donors[:3]) + list(bank.patients):
        print(f"   - [{person.role:<7}] {person.introduce()}")

    scene(2, "Collect donations (each bag gets a 42-day expiry automatically)")
    plan = [("D001", 450, 30), ("D002", 450, 35), ("D003", 450, 10), ("D004", 450, 40),
            ("D005", 450, 25), ("D006", 450, 12), ("D007", 450, 18), ("D008", 400, 8)]
    for donor_id, ml, days_ago in plan:
        donor = bank.find_donor(donor_id)
        try:
            unit = bank.collect_donation(donor_id, ml, today - timedelta(days=days_ago))
            ok(f"{donor.name:<15} -> {unit}  ({unit.days_to_expiry(today)} days left)")
        except BloodBankError as e:
            refused(f"{donor.name}: {e}")
    print(f"\n  {BOLD}Batch received from the regional transfusion centre:{END}")
    for code, days_ago in [("O+", 20), ("A+", 3), ("AB+", 39), ("B+", 28), ("O+", 50)]:
        unit = bank.add_unit(BloodUnit(code, 450, today - timedelta(days=days_ago)))
        note = f"{RED}ALREADY EXPIRED{END}" if unit.is_expired(today) else f"{unit.days_to_expiry(today)} days left"
        ok(f"{unit}  ({note})")
    show_stock(bank, today)

    scene(3, "Data integrity: the system refuses bad data and illegal actions")
    try_it("Empty donor name", lambda: Donor("D099", "  ", "0772000000", date(2000, 1, 1), "A+"))
    try_it("Blood type 'C+'", lambda: BloodType("C+"))
    try_it("Bag of -50 ml", lambda: BloodUnit("A+", -50, today))
    try_it("Phone number 'abc'", lambda: Patient("P099", "Test Person", "abc", date(2000, 1, 1), "A+", "Ward 1"))
    try_it("15-year-old donor", lambda: bank.collect_donation(
        bank.register_donor(Donor("D098", "Young Teen", "0772999888", date(today.year - 15, 5, 5), "B+")).person_id,
        450, today))
    try_it("Okello donating again after 30 days", lambda: bank.collect_donation("D001", 450, today))
    try_it("Registering donor D002 twice", lambda: bank.register_donor(
        Donor("D002", "Copy Cat", "0772111111", date(2000, 1, 1), "A+")))
    try_it("Request for 0 units", lambda: bank.create_request("P001", 0, on_date=today))
    try_it("Adding a bag straight into bank.units", lambda: bank.units.append("fake bag"))
    try_it("Reading the private stock dictionary", lambda: bank.__stock)
    print(f"  {DIM}(the stock is private; bank.units returns a read-only copy){END}")

    scene(4, "ROUTINE request - Normal strategy: exact type first, soonest expiry first")
    req = bank.create_request("P001", 2, Urgency.ROUTINE, today)
    print(f"  {req}")
    print(f"  Kato is A+, so he can receive: {', '.join(BloodType('A+').compatible_donor_codes())}")
    for unit in bank.process_request(req, today):
        ok(f"Issued {unit}  ({unit.days_to_expiry(today)} days left)")
    print(f"  {req}")

    scene(5, "Polymorphism and duck typing: same select() call, different strategy objects")
    patient_type = BloodType("AB+")
    candidates = bank.compatible_units(patient_type, today)
    print(f"  AB+ patient can use {len(candidates)} units. Each strategy-shaped object picks 2:")
    for strategy in [NormalStrategy(), EmergencyStrategy(), RareTypeSaverStrategy(), DuckTypedStrategy()]:
        picks = strategy.select(patient_type, candidates, 2, today)
        print(f"   - {strategy.name:<50} -> {', '.join(f'{u.unit_id}[{u.blood_type}]' for u in picks)}")

    scene(6, "EMERGENCY request - post-partum bleeding, AB+ (universal recipient)")
    req = bank.create_request("P002", 3, Urgency.EMERGENCY, today)
    print(f"  {req}")
    for unit in bank.process_request(req, today):
        ok(f"Issued {unit}  ({unit.days_to_expiry(today)} days left)")
    print(f"  {req}")

    scene(7, "A request the bank CANNOT meet is rejected, and nothing is issued")
    req = bank.create_request("P003", 3, Urgency.EMERGENCY, today)
    print(f"  {req}")
    print("  O- patients can ONLY receive O- blood.")
    before = len(bank.usable_units(today))
    try:
        bank.process_request(req, today)
    except BloodBankError as e:
        refused(str(e))
    print(f"  {req}")
    print(f"  Usable units before: {before}, after: {len(bank.usable_units(today))}  (all-or-nothing)")
    issued_bag = next(u for u in bank.units if u.issued_to)
    try_it(f"Issuing bag {issued_bag.unit_id} a second time", lambda: issued_bag.issue("P003"))

    scene(8, "Housekeeping: discard expired bags, low-stock alerts, save to file")
    for u in bank.discard_expired(today):
        print(f"  {YELLOW}DISCARDED{END} expired bag {u}")
    show_stock(bank, today)
    print(f"\n  {YELLOW}Low-stock alert for: {', '.join(bank.low_stock_alerts(today))}{END}")
    bank.save(DATA_FILE)
    restored = BloodBank.load(DATA_FILE)
    ok(f"Saved to {DATA_FILE} and reloaded -> {restored}")
    print(f"\n{BOLD}{GREEN}Demo complete.{END}")
