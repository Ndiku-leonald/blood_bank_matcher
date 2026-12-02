# Blood Type Compatibility

This table is produced from the rules in `bloodbank/blood_type.py`, so the code and the
documentation always agree. **Rows = patient (recipient), columns = donor.**

| Patient \ Donor | O- | O+ | A- | A+ | B- | B+ | AB- | AB+ |
|---|---|---|---|---|---|---|---|---|
| **O-** | ✔ | - | - | - | - | - | - | - |
| **O+** | ✔ | ✔ | - | - | - | - | - | - |
| **A-** | ✔ | - | ✔ | - | - | - | - | - |
| **A+** | ✔ | ✔ | ✔ | ✔ | - | - | - | - |
| **B-** | ✔ | - | - | - | ✔ | - | - | - |
| **B+** | ✔ | ✔ | - | - | ✔ | ✔ | - | - |
| **AB-** | ✔ | - | ✔ | - | ✔ | - | ✔ | - |
| **AB+** | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |

## Who can each type give to and receive from?

| Type | Can receive from | Can donate to |
|---|---|---|
| O- | O- | A+, A-, AB+, AB-, B+, B-, O+, O- |
| O+ | O+, O- | A+, AB+, B+, O+ |
| A- | A-, O- | A+, A-, AB+, AB- |
| A+ | A+, A-, O+, O- | A+, AB+ |
| B- | B-, O- | AB+, AB-, B+, B- |
| B+ | B+, B-, O+, O- | AB+, B+ |
| AB- | A-, AB-, B-, O- | AB+, AB- |
| AB+ | A+, A-, AB+, AB-, B+, B-, O+, O- | AB+ |

## Key facts

* **O-** is the *universal donor*: it can be given to every patient.
* **AB+** is the *universal recipient*: it can receive every type.
* A Rh-negative patient (O-, A-, B-, AB-) can only receive Rh-negative blood.
* An **O-** patient can only receive O-, which is why `RareTypeSaverStrategy` keeps O- for them.

In code:

```python
BloodType("A+").compatible_donor_codes()      # ['A+', 'A-', 'O+', 'O-']
BloodType("O-").compatible_recipient_codes()  # all 8 types
BloodType("B+").can_donate_to(BloodType("AB+"))  # True
```
