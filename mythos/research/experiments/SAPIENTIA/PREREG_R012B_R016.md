# R012B and R016: pre-registration

27 December 2026. Committed before evaluation. Development seeds 20280101, evaluation seeds 20280215 (fresh). Same bootstrap rules as `PREREG.md`; 97.5% intervals for R012B (two tests), 98.75% for R016 (four tests).

## R012B: keep one ear open

R012 found that an agent which stops buying signals can no longer learn that its source has improved. FLOOR is ADAPT that never samples to a lead below 2. The floor was chosen on development worlds from 1, 2 and 3.

- B1: VARYING, FLOOR < FIX (k = 3). B2: FIXED, FLOOR noninferior to FIX (k = 4), margin 0.003.

## R016 SYNTHESIS: do the working mechanisms work together?

The R013 rule task, but each query costs 0.002 and the agent decides when to stop (at most 40). Half the worlds have narrow truths and half wide. Loss: share of inputs predicted wrongly plus query costs. 400 worlds.

FULL = discriminating queries + both hypothesis spaces (MIX) + stopping when the expected share of wrong predictions falls below a threshold. Each comparison removes one part: RANDOM queries; NARROW space; a FIXED number of queries. PLAIN removes all three. Every arm's own threshold or number is tuned on development seeds.

- Y1 to Y4: FULL < RANDOM, NARROW, FIXED, PLAIN.

Expectation: Y1, Y2 and Y4 hold. Y3 is uncertain, because a fixed number may do as well as a stopping rule.
