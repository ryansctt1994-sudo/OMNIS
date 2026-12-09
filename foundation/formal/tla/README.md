# B23: formal model of CHRONICLE continuity (R10)

Approved by Ryan on 2026-12-09 ("Approve B23 (formal modelling and the TLA+ toolchain download)"). This is the first formal artifact in OMNIS.

## Tool (pinned; not committed)

| Item | Value |
|---|---|
| Source | `https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar` |
| SHA-256 | `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88` |
| Size | 2,274,532 bytes |
| Reports itself as | `TLC2 Version 2.19 of 08 August 2024 (rev: 5a47802)`; manifest `Implementation-Version: 2.0 2024-08-08` |
| Hash verification | **Trust on first use.** This session could not read GitHub's release metadata for `tlaplus/tlaplus`, so the hash was not checked against a published digest. |
| Runtime | OpenJDK 21 (container) |

The jar is kept outside the repository and is not committed.

## Reproduce

```
java -cp tla2tools.jar tlc2.TLC -workers 2 -deadlock -config NoC13.cfg     ChronicleContinuity.tla
java -cp tla2tools.jar tlc2.TLC -workers 2 -deadlock -config C13.cfg       ChronicleContinuity.tla
java -cp tla2tools.jar tlc2.TLC -workers 2 -deadlock -config WeakNoC13.cfg ChronicleContinuity.tla
```

`-deadlock` disables deadlock checking, because a bounded model runs out of fresh tokens by design.

## Results (TESTED by TLC; MaxLen = 3, MaxEvents = 5)

Expected outcomes were written into the module header before the first run.

| Config | C13 action | Verifier | Result | Evidence |
|---|---|---|---|---|
| NoC13 | disabled | strict (as the code) | **No error.** 114,708 states generated, 27,297 distinct, depth 19 | `integration_001/evidence/b23-tlc-NoC13.txt` |
| C13 | enabled | strict | **`NoUndetectedRollback` violated** in 4 states: write, checkpoint, then a coordinated rollback of store and anchor to the empty backup. The verifier accepts the empty store against the empty anchor, while the latest checkpoint was `<<1>>`. | `b23-tlc-C13.txt` |
| WeakNoC13 | disabled | weak (ignores missing rows): negative control | **violated** in 4 states: write, checkpoint, restore the store only | `b23-tlc-WeakNoC13.txt` |

The first run failed to parse: my action `Append` clashed with the `Sequences` operator of the same name. It was renamed `Write`, and no other change was made.

## Binding to the code (`test_chronicle_model_replay.py`)

TLC's result is about the model. The binding step replays the model on the code:
- Seeded random walks (120 walks per test, up to 9 steps) execute the model's actions on a real `LedgerV2` store. Tamper and truncate go through a privileged writer that drops and reinstalls the guards.
- At every step, the real `chronicle_continuity.verify` verdict must equal the model's `StrictVerdict`. All three verdicts must occur during the run.
- Without C13, the real code shows no undetected rollback. With C13, the real code accepts stale history, as TLC predicted.

**Negative controls on the code side**, applied to scratch copies; the repository verifier is untouched:
- Removing only the length check: caught, but by a verdict label (FORKED instead of REGRESSED). The code still refused the store, so this mutant does not exercise safety.
- Removing the length check **and** skipping the prefix comparison when the store is shorter, i.e. the model's `WeakVerdict` in real code: caught. The real code says PREFIX_CONSISTENT where the model says REGRESSED.

## What this establishes, and what it does not

- **Established (bounded):**
  - Within these bounds, under the stated abstraction, an accepted store extends the latest checkpoint ever made, **provided the anchor is never rolled back**.
  - Under C13, that property fails, both in the model and on the real code.
  - The real verifier's verdicts agree with the model's on every sampled step.
- **Abstraction (assumed, not proved):**
  - The hash chain is collision-free, so a checkpoint is modelled as its exact prefix.
  - Rows are unique, since real rows carry timestamps.
  - Only one table is modelled.
- **Not established:**
  - unbounded correctness;
  - an exhaustive replay of TLC's graph;
  - mechanical correspondence between the `.tla` text and the Python transcription in the replay test (checked by inspection only);
  - anything about custody: *who* holds the anchor (B6) is outside the model, because `lastCk` is an idealised ghost;
  - R11 (Evidence journal consistency), which is not modelled yet.
- `VerdictMatchesDefinition` holds by construction. It is listed so that a reader does not count it as evidence. Per Task 011, no correctness is inferred from the number of invariants checked.
