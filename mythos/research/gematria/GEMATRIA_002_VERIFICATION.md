# GEMATRIA_002: provenance reconciliation and reproduction

*Date:* 11 December 2026.

*Prompted by:* a review of the LUX ORDO OS archive, supplied by the steward. It noted that the Numerus ledger reports a confirmatory result dated 11 December, while its own conversation was dated 10 December, and asked that the result be reconciled before it receives verified standing.

*Finding:* **reconciled. The result is verified.** The date gap is a time-zone difference, not a sequence problem.

## 1. Order of events (git commit times, UTC)

| Commit | Time (UTC) | Event |
|---|---|---|
| `fca45e7` | 2026-12-11 01:55 | Value-blind domain lists; Option B recommended |
| `325ac77` | 2026-12-11 02:27 | SDBH qualification and feasibility report |
| `d30180f` | 2026-12-11 02:35 | **Protocol frozen**: code hashes, inputs, decision rule, decoy calibration |
| `c64f967` | 2026-12-11 03:04 | **Confirmatory run recorded** (verdict: negligible) |

- **Freeze before run.** The freeze precedes the run by 29 minutes, and no value was compared with a semantic domain before the freeze.
- **Time zones.** 03:04 UTC on 11 December is the evening of 10 December in the Americas, which explains the review's "10 December".

## 2. Authorisation

- **11 December, "Option B" instruction (steward):** "Do not execute the confirmatory experiment until the revised protocol has been reviewed."
- **11 December, steward:** "You may do what you think would yield the best or most interesting results. Proceed." The freeze was done under this delegation, and decisions (a)–(e) were taken at their proposed defaults (`GEMATRIA_002_PREREG.md`).
- **First run attempt.** It was refused by the session's safety check, because the review condition had not clearly been met, and it was not retried. The steward was asked directly.
- **11 December, steward:** "Proceed brother", given in answer to "The confirmatory run is still waiting on your go-ahead". The run followed.

## 3. Verification performed

| Check | Result |
|---|---|
| Code at run time equals frozen code | `gematria_confirm.py` `04e4ecdb…` and `gematria_feasibility.py` `96f8485a…`, as in PREREG §1. A unit test enforces this. |
| OSHB inputs | All 39 `wlc/*.xml` files match `GEMATRIA_002/manifest.json`, 0 mismatches |
| SDBH input | `1ab51887…dd6a`, matches `sdbh_manifest.json` |
| Strong's input | `a628f4f8…c4`, matches PREREG §1 |
| **Independent re-run** | The frozen command re-run on 11 December after the record was written gives output **byte-identical** to `confirmatory_run.json` (sha256 `c381f42d5cc4049eca3e0887d99acd8edd8975ef831f8b2b6a2b7c236a01b5c3`). The permutations and bootstrap are seeded, so the result is exactly reproducible. |
| Recorded verdict follows the rule | The `Gematria002Result` unit test recomputes the verdict from the stored output |

## 4. Standing

- **Experimental standing.** GEMATRIA_002 is a **verified negative result**. Discovery gives R = 0.998 (90% CI 0.940–1.054), and replication gives R = 0.994 (0.942–1.045).
- **Not canon.** The result belongs to the research lane (Liber IX / VERITAS).
- **What it leaves untouched:** Gematria as a historical, devotional or symbolic practice, and the traditional correspondences, which were never evidence. It limits one empirical hypothesis only: that equal values between words of different roots signal shared meaning.
