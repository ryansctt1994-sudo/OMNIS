# R020 NOESIS: predictions fixed before evaluation

Written after R017 to R019. Development seed 20290210, evaluation seed 20290220. Same statistics as `PREREG.md`.

**What is carried over.** Checking without acting (E1) and doubling the evidence after betrayal (E3) worked. Fading by time (FADE) helped only a little, so it is not used. In its place is one new mechanism, the **ledger**: the evidence needed to reopen a source doubles with every 4 points of *net harm* it has done, counting wrong minus right answers that were acted on over its whole history.

**World.** Six sources: two that alternate between good and harmful, one worthless, one that lies whenever it is trusted, one that turns bad for good, and one fair and steady (65%).

**Arms.** LEDGER; the same with fixed doubling (SCAR), with no memory of harm (TEST), acting on checks when nothing is open (OBEY), or never checking (NO_TEST). Baselines: EGREEDY, Thompson sampling with discounting, and a vote of all six. Each arm's constant was chosen in development.

- N1 to N7: LEDGER has a lower loss than SCAR, TEST, OBEY, NO_TEST, EGREEDY, THOMPSON and MAJORITY.
- L1: with one source that recovers, LEDGER is within 0.01 of TEST.
- L2: with the exploiter alone, LEDGER is within 0.005 of SCAR.
- L3: with one source that recovers, LEDGER beats SCAR.

All ten had the predicted sign in development.
