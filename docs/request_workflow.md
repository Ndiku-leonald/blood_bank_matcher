# Request Workflow

How a hospital request for blood moves through the system.

1. **Create** - `bank.create_request(patient_id, units_needed, urgency)` builds a
   `Request` in the **PENDING** state. Units needed must be 1 to 10.
2. **Choose a strategy** - the bank looks up the matching strategy for the urgency:

   | Urgency   | Default strategy     | How it picks bags |
   |-----------|----------------------|-------------------|
   | ROUTINE   | `NormalStrategy`     | Exact blood type first, then the bag that expires soonest |
   | URGENT    | `NormalStrategy`     | Same as routine |
   | EMERGENCY | `EmergencyStrategy`  | Any compatible bag, soonest expiry first |

   `RareTypeSaverStrategy` can be plugged in with `bank.set_strategy(...)`. It keeps
   rare types such as O- for patients who can only take O-.
3. **Find compatible stock** - only bags that are AVAILABLE, not expired and
   compatible with the patient's blood type are passed to the strategy.
4. **All or nothing** - if the strategy cannot supply every unit asked for, nothing
   is issued, the request becomes **REJECTED** and `NoCompatibleBloodError` is raised.
5. **Issue** - otherwise each chosen bag is reserved and then issued to the patient,
   and the request becomes **FULFILLED** with the list of unit IDs.

```
PENDING ──► FULFILLED
   │
   ├──────► REJECTED   (not enough compatible blood)
   │
   └──────► CANCELLED  (request withdrawn)
```

A request can only be processed once, and only by the bank that created it.
