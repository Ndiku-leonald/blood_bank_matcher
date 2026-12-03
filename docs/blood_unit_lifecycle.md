# Blood Unit Life Cycle

Every bag of blood in the bank is a `BloodUnit` object. Its `status` can only change
through the methods below, so a bag can never jump to an impossible state
(for example, it cannot be issued twice or issued without first being reserved).

```
                 reserve()                issue(patient_id)
   AVAILABLE  ───────────────►  RESERVED  ──────────────────►  ISSUED   (final)
      │   ▲                        │
      │   └────── release() ───────┘
      │                            │
      │ discard()                  │ discard()
      ▼                            ▼
   DISCARDED (final)  ◄────────────┘
```

| From       | Allowed next states          | Method(s)                |
|------------|------------------------------|--------------------------|
| AVAILABLE  | RESERVED, DISCARDED          | `reserve()`, `discard()` |
| RESERVED   | AVAILABLE, ISSUED, DISCARDED | `release()`, `issue()`, `discard()` |
| ISSUED     | none (final)                 | -                        |
| DISCARDED  | none (final)                 | -                        |

## Rules enforced by the class

* Volume must be a whole number between **200 ml and 500 ml**.
* The collection date cannot be in the future.
* Expiry date = collection date + **42 days** (whole blood shelf life).
* An expired unit cannot be reserved, and `BloodBank.discard_expired()` moves
  every expired AVAILABLE unit to DISCARDED.
* Any illegal move raises `IllegalStateError` and leaves the unit unchanged.

The allowed moves are stored in one table (`BloodUnit._ALLOWED`) and checked by a
single private method (`__change_status`). This is encapsulation: outside code can
read `unit.status` but can never set it directly.
