# Finding CYCLES-001: ancient calendar cycles sit on the mathematical frontier

Realms: CHRONOS, NUMERUS, NEXUS · Status: computed, rerunnable · Discovery Sweep 001, 9 Dec 2026

## In one paragraph

Every calendar and planetary cycle we tested from Babylonian, Greek, Chinese
and Maya astronomy is **the most accurate cycle of its length that exists**.
No shorter cycle, counted in events, does better. Nine of the eleven distinct
cycles are continued-fraction convergents of the ratio between two real
periods, and the other two are semiconvergents. This suggests the famous
numbers (8, 19, 223, 46, 59, 79, 83) were found, not chosen: any culture that
counts returns carefully for long enough is pushed to the same numbers. Two
cultures sharing a cycle is therefore **not, by itself, evidence of contact**.

## Lanes

| Statement | Lane |
|---|---|
| The table below: each cycle's classification, accuracy and drift | evidence (computed) |
| The cycles are attested in the named cultures | evidence (historical; sources named in the knowledge base, most not re-opened this pass) |
| Ancient astronomers found them by long observation of returns | interpretation (standard history of astronomy) |
| Shared cycles do not imply shared origin | interpretation (follows from the above) |
| Any independent lunisolar calendar will use 8, 19 or a multiple of 19 years | prediction, open to test |

## Method

`mythos/tools/cycles.py` takes mean modern periods in days, forms the ratio x
for each pair, and checks each attested cycle p/q three ways:

1. **Convergent or semiconvergent** of x's continued fraction.
2. **Legendre's criterion**: if |x − p/q| < 1/(2q²), p/q must be a convergent.
   This is a theorem, so on its own it says little about the ancients.
3. **Best for its length**: no fraction n/d with d ≤ q is closer to x. This is
   the empirical test. It asks whether the culture had the best cycle
   available at that size.

Rerun with `python3 mythos/tools/cycles.py --markdown`. The tests in
`tools/test_mythos.py` fix these results so a change to the data cannot
quietly alter them.

## Results

| Cycle | Ratio | p / q | Culture | Result | Best for its length | Legendre | Drift per cycle (days) |
|---|---|---|---|---|---|---|---:|
| Octaeteris | tropical year / synodic month | 99/8 | Greek | convergent | yes | yes | -1.59 |
| Metonic cycle | tropical year / synodic month | 235/19 | Babylonian, Greek (Meton 432 BCE) | convergent | yes | yes | -0.09 |
| Chinese zhang | tropical year / synodic month | 235/19 | Chinese (Sifen calendar) | convergent | yes | yes | -0.09 |
| Callippic cycle | tropical year / synodic month | 940/76 | Greek (Callippus 330 BCE) | convergent | yes | yes | -0.35 |
| Saros (draconic) | synodic month / draconic month | 242/223 | Babylonian; Antikythera dial | convergent | yes | yes | -0.04 |
| Saros (anomalistic) | synodic month / anomalistic month | 239/223 | Babylonian; Antikythera dial | semiconvergent | yes | no | -0.22 |
| Venus 8-year | venus synodic / sidereal year | 8/5 | Babylonian goal-year; Maya Dresden Codex | convergent | yes | yes | -2.44 |
| Mercury goal-year | mercury synodic / sidereal year | 46/145 | Babylonian goal-year texts | convergent | yes | yes | +0.44 |
| Mars goal-year (47) | mars synodic / sidereal year | 47/22 | Babylonian goal-year texts | convergent | yes | no | -8.45 |
| Mars goal-year (79) | mars synodic / sidereal year | 79/37 | Babylonian goal-year texts | convergent | yes | yes | +2.38 |
| Jupiter goal-year (71) | jupiter synodic / sidereal year | 71/65 | Babylonian goal-year texts | semiconvergent | yes | no | -5.74 |
| Jupiter goal-year (83) | jupiter synodic / sidereal year | 83/76 | Babylonian goal-year texts | convergent | yes | yes | -1.09 |
| Saturn goal-year | saturn synodic / sidereal year | 59/57 | Babylonian goal-year texts | convergent | yes | yes | +1.11 |

Summary: 11 distinct cycles (the zhang equals the Metonic fraction and the
Callippic reduces to it); 9 convergents, 2 semiconvergents, 0 neither; **11 of
11 best for their length**.

## What surprised us

- **The Saros is two cycles, and only one is forced.** 223 synodic = 242
  draconic months is a convergent: it is why eclipses repeat. That 223 months
  is also close to 239 anomalistic months, so repeat eclipses look alike, is
  only a semiconvergent: a lucky alignment on top of a forced one.
- **Jupiter's 71 and Mars's 47 are the rough ones.** Both fail Legendre's
  bound and drift by 6 to 8 days, yet the Babylonians kept them beside the
  better 83 and 79. A shorter, rougher period is useful when the better one
  is too long to have observations for. That is our reading
  (interpretation), and it is testable against the goal-year archive.
- **Venus's 8/5 is a Fibonacci ratio by orbital accident**, which is why it
  appears in golden-ratio lore. The 8/5 comes from Venus's period, not from
  any golden-ratio law (see `golden-ratio-myths` in the knowledge base).
- **The Maya Calendar Round uses a different strategy.** 52 × 365 = 73 × 260
  is a least common multiple of two counts, not an approximation of a sky
  ratio. Its Venus link (8 × 365 = 5 × 584) is a convergent.

## Limits

- Modern mean periods stand in for what each culture observed. A sensitivity
  check (varying periods by their ancient observational error) is the next
  step.
- The attested list is small and chosen from well-known cycles. An honest test
  needs the cycles a culture tried and dropped as well as the ones it kept.
- "Best for its length" depends on counting length in events. Counting in days
  instead could rank a few cycles differently.

## Next steps

1. Add the Hindu yuga numbers, the Egyptian Sothic cycle, the Hebrew
   calendar's 19-year cycle and the Islamic 30-year cycle (a pure lunar count:
   test whether 11 leap days in 30 years is a convergent of the lunar year's
   fractional day, a different kind of ratio).
2. Test the prediction on calendars known to be independent.
3. Point the engine at numbers claimed for Hamlet's Mill (72, 2,160, 25,920)
   and see whether they are convergents of anything real, or only round
   numbers near precession.
