# SAPIENTIA sequence: R012 to R016, report

27 December 2026. Synthetic worlds only. Hypotheses were committed before the evaluation runs (`fd55ae3`, `919a3e7`). R012 to R015 were run twice with identical output (`results.json`, sha256 `8357ab29…`).

**In short.** Nineteen of twenty-two pre-registered predictions held. The three that failed taught the most. A system built from the mechanisms that worked beat every version with a part removed.

| Test | Prediction | Difference (interval) | Result |
|---|---|---|---|
| D1 | In a changing world, learning the source's reliability beats a fixed rule | +0.2551 [0.2503, 0.2595] | **Failed** |
| D2 | In a stable world it does about as well | +0.0681 [0.0524, 0.0846] | **Failed** |
| D3 | A fixed rule beats buying one signal at a time | −0.1849 | Held |
| D4 | Occasional probing helps the learner | −0.2002 | Held |
| N1 | Discriminating questions beat confirming ones | −0.0334 | Held |
| N2 | With the truth outside its hypotheses, discriminating does *worse* than random questions | +0.0618 [0.0476, 0.0758] | **Failed** |
| N3 | Opening a wider space of hypotheses then helps | −0.0598 | Held |
| N4 | It costs little when not needed | +0.0024 (limit 0.01) | Held |
| M1 | Adding a missing feature beats retuning | −0.0333 | Held |
| M2, M3 | It costs little when nothing is missing | +0.0006, +0.0008 (limit 0.001) | Held; M3 only just |
| M4 | Weighing all representations beats switching between them | −0.0007 | Held; tiny |
| S1, S2 | Discounting unreliable estimates helps, even with the wrong assumptions | −0.1272, −0.0690 | Held |
| S3 | It beats protecting the worst goal | −0.2155 | Held |
| S4 | Taking the first good-enough option is nearly as good | +0.0432 (limit 0.1) | Held |
| B1 | A learner that never stops listening beats the fixed rule | −0.0064 [−0.0071, −0.0057] | Held |
| B2 | It costs little in a stable world | +0.0019 (limit 0.003) | Held |
| Y1–Y4 | The full system beats it without discriminating questions, wide hypotheses, a stopping rule, or all three | −0.0555, −0.0517, −0.0076, −0.0949 | Held |

## The trap (D1, D2)

The learner lost to a rule that learns nothing: 0.481 against 0.226, where blind guessing costs 0.5. In development runs every such learner in the changing world eventually stopped listening for good, half of them by round 78 of 2,000. The effect is known as the hot stove effect (Denrell and March, 2001).

The repair was to forbid stopping altogether. It gave 0.221 against the fixed rule's 0.227, with perfect knowledge at 0.205. So learning was worth having, once it could not switch itself off. The gain is small: under a third of what perfect knowledge would have added.

## Asking the wrong questions well (N2)

I expected sharp questions to mislead an agent whose hypotheses were all wrong. They did not: they still beat random ones (0.135 against 0.197). What hurt was the narrow set of hypotheses. Widening it nearly halved the error.

## Synthesis (R016)

| System | Loss | Queries |
|---|---:|---:|
| Full | 0.0496 | 22.8 |
| Fixed number of queries | 0.0571 | 24.0 |
| Narrow hypotheses | 0.1013 | 18.7 |
| Random questions | 0.1050 | 30.8 |
| None of the three | 0.1445 | 32.0 |

What to ask and what to consider matter far more than when to stop. When the truth was in fact simple, the narrow system did better (0.029 against 0.042). Open-mindedness has a price.

## Limits

- S1 and S3 were nearly certain from the design, and serve as checks.
- R016's stopping threshold was tuned to the lowest value offered, so a lower one might do better.
- The agents are given the true error rate of their evidence and, in the wide case, a set of hypotheses that contains the truth. Real inquiry has neither.
- These are small worlds. Nothing here measures wisdom, whatever the experiments are called.

## Next

Make the source *harmful* as well as useless. Test what happens when the widest hypotheses still leave the truth out.
