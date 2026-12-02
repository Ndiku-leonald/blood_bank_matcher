# Blood Bank Matcher

A command-line blood bank management system written in Python using object-oriented
programming. It registers donors and patients, tracks every bag of blood from donation
to transfusion, checks blood-type compatibility, and matches hospital requests to the
right bags using interchangeable matching strategies.

**Course:** CSC2105 Object Oriented Programming - Uganda Christian University (Advent 2026)
**Language:** Python 3.10+ (standard library only, nothing to install)

---

## Team

| Member | Reg. No. | Access No. | Module responsibility |
|--------|----------|------------|-----------------------|
| Ndikuryayo Leonald (team lead) | S25B13/086 | B35011 | Core engine: `blood_bank.py`, `blood_type.py`, `exceptions.py`, package setup, UML |
| Kanaabi Fred | S25B13/043 | B34747 | People: `person.py`, `donor.py`, `patient.py` |
| Stecia Kakande Nabuyinza | S25B13/079 | B35004 | Blood stock: `blood_unit.py`, `unit_status.py`, unit life cycle |
| Loku David Anthony | S25B13/058 | B34864 | Requests: `request.py`, `request_enums.py`, request workflow |
| Andia Rose Christiana | S25B13/067 | B34928 | Matching strategies: `matching_strategy.py` and the three strategies |
| Elimu Brian Joshua | S25B13/083 | B35008 | User interface: `terminal.py`, `prompts.py`, `menu.py`, `demo.py`, `main.py` |

---

## Features

* Register **donors** and **patients** with validated names, phone numbers, birth dates and blood types.
* **Donor eligibility rules** - age 18 to 65 and at least 56 days between donations.
* Every bag of blood is a **BloodUnit** with a 42-day expiry and a strict life cycle
  (Available → Reserved → Issued, or Discarded).
* Full **ABO / Rh compatibility** table (O- universal donor, AB+ universal recipient).
* **Three matching strategies** chosen by urgency, and swappable at run time:
  * `NormalStrategy` - exact type first, then the bag closest to expiry.
  * `EmergencyStrategy` - any compatible bag, closest to expiry first.
  * `RareTypeSaverStrategy` - protects rare types such as O- for patients who need them.
* **All-or-nothing** request processing - a request is either completely filled or rejected, never half filled.
* Stock summary per blood type, **low-stock alerts** and automatic discarding of expired bags.
* **Save and load** the whole bank to a JSON file.
* An interactive **menu** for daily use and a scripted **demo** for presentations.
* Request history per patient and lookup of any blood unit by ID.
* **84 automated unit tests**.

---

## OOP concepts and where to find them

| Concept | Where it is used |
|---------|------------------|
| Classes and objects | Every module: `Donor`, `Patient`, `BloodUnit`, `Request`, `BloodBank`, ... |
| Encapsulation | Private attributes (`self.__code`, `self.__status`, `self.__stock`) exposed only through `@property` getters and validating setters |
| Abstraction | `Person` and `MatchingStrategy` are abstract base classes (`abc.ABC`, `@abstractmethod`) and cannot be created directly |
| Inheritance | `Donor` and `Patient` inherit from `Person`; the three strategies inherit from `MatchingStrategy`; custom exceptions inherit from `BloodBankError` |
| Multiple inheritance | `InvalidDataError(BloodBankError, ValueError)` |
| Polymorphism | One loop calls `introduce()` on donors and patients; `BloodBank` calls `strategy.select(...)` without knowing which strategy it has |
| Duck typing | Any object with a `select()` method and a `name` works as a strategy (see `DuckTypedStrategy` in `demo.py`) |
| Composition / aggregation | `BloodBank` *creates* and owns its `Request` objects and *holds* donors, patients and blood units |
| Enumerations | `UnitStatus`, `Urgency`, `RequestStatus` |
| Magic methods | `__str__`, `__repr__`, `__eq__`, `__hash__`, `__lt__`, `__len__`, `__contains__` |
| Class and static methods | `Person.is_valid_phone()`, `Person.check_birth_date()`, `BloodUnit.from_dict()`, `BloodBank.load()` |
| Exception handling | Six custom exception classes; every invalid action is refused with a clear message |
| Design pattern | **Strategy pattern** for matching blood to requests |

---

## Project structure

```
blood_bank_matcher/
├── main.py                         # Entry point (menu or demo)
├── run_tests.py                    # Runs the whole test suite
├── bloodbank/
│   ├── __init__.py                 # Package information
│   ├── exceptions.py               # Custom exception classes
│   ├── blood_type.py               # BloodType + compatibility rules
│   ├── person.py                   # Abstract Person base class
│   ├── donor.py                    # Donor (eligibility, donation records)
│   ├── patient.py                  # Patient (ward, blood needed)
│   ├── unit_status.py              # UnitStatus enum
│   ├── blood_unit.py               # BloodUnit + life-cycle state machine
│   ├── request_enums.py            # Urgency and RequestStatus enums
│   ├── request.py                  # Request for blood
│   ├── matching_strategy.py        # Abstract MatchingStrategy
│   ├── normal_strategy.py          # Exact type first
│   ├── emergency_strategy.py       # Soonest expiry first
│   ├── rare_type_saver_strategy.py # Protects rare types
│   ├── blood_bank.py               # BloodBank engine
│   ├── terminal.py                 # Coloured output helpers
│   ├── prompts.py                  # Input prompts with validation
│   ├── menu.py                     # Interactive menu
│   └── demo.py                     # Scripted presentation demo
├── tests/                          # unittest test suite
└── docs/
    ├── uml_class_diagram.png
    ├── blood_type_compatibility.md
    ├── blood_unit_lifecycle.md
    └── request_workflow.md
```

---

## How to run

Clone the repository and move into it:

```bash
git clone https://github.com/Ndiku-leonald/blood_bank_matcher.git
cd blood_bank_matcher
```

Then choose how to run it (use `python3` instead of `python` on Linux/macOS):

| Command | What it does |
|---------|--------------|
| `python main.py` | Interactive menu - register people, record donations, request blood |
| `python main.py --demo` | Presentation demo - pauses after each scene (press Enter) |
| `python main.py --auto` | Same demo, runs straight through without pausing |

### Running the tests

```bash
python run_tests.py
```

or directly with unittest:

```bash
python -m unittest discover tests -v
```

---

## UML class diagram

![UML class diagram](docs/uml_class_diagram.png)

Multiplicity is written as **1 : N** (one-to-many). See also
[blood type compatibility](docs/blood_type_compatibility.md),
[blood unit life cycle](docs/blood_unit_lifecycle.md) and
[request workflow](docs/request_workflow.md).

---

## Business rules

| Rule | Value |
|------|-------|
| Donor age | 18 - 65 years |
| Gap between donations | 56 days |
| Bag volume | 200 - 500 ml |
| Shelf life | 42 days from collection |
| Units per request | 1 - 10 |
| Low-stock alert | fewer than 2 usable units of a type |

---

## Contributing

Every member works on **their own branch**, named after them. Nothing goes on `main`
until the whole team has finished and reviewed the work.

| Member | Branch |
|--------|--------|
| Ndikuryayo Leonald | `leonald` |
| Kanaabi Fred | `fred` |
| Stecia Kakande Nabuyinza | `stecia` |
| Loku David Anthony | `david` |
| Andia Rose Christiana | `rose` |
| Elimu Brian Joshua | `brian` |

Workflow:

1. `git checkout -b <your-branch>` (first time only), afterwards `git checkout <your-branch>`
2. Add one file or change at a time: `git add <file>` then `git commit -m "Clear message"`
3. `git push -u origin <your-branch>`
4. Larger changes can be made on a small feature branch (for example `leonald/find-unit`)
   and brought into your own branch with a pull request.
5. When everyone is done, each personal branch is merged into `main` with a pull request.
