# Finding LOOM-001: gene networks coordinate best just past the edge of chaos

Realms: BIOS, MORPHOS, NEXUS · Status: computed, rerunnable · LEX CREATIONIS Bench 1, 9 Dec 2026

## In one paragraph

The SOPHIA–LOGOS expeditions proposed the **Loom Principle** (SL-001, hypothesis H-B): organisation peaks at an intermediate degree of constraint. Kauffman's random Boolean networks are the oldest model of that idea, so this bench tests it there. Each gene reads K others and switches by a random rule. A single number, the sensitivity λ = 2p(1−p)K, sets how far one flipped gene's effect spreads. The prediction was written into the code before the run: *coordination between genes peaks between λ 0.7 and 1.6, while the frozen share falls and damage rises without a peak.* **It held.** Coordination is highest at λ 1.4, and every point within one standard error of the peak lies between 1.2 and 1.4: on the chaotic side of the edge, as Ribeiro and others report for finite networks. Two side results come with it:
- λ alone does not fix coordination. Unbiased networks with K = 2 coordinate four times as strongly as biased networks with K = 4 at the same λ = 1.
- Counting attractors exactly shows that Kauffman's method of sampling from random starts misses some, more as networks grow. Kauffman's √N count of cell types rested on that method, and the scaling did not survive exact enumeration in the literature.

## Lanes

| Statement | Lane |
|---|---|
| The model and the critical line λ = 1 (Kauffman 1969; Derrida and Pomeau 1986) | evidence (V2: cited, not re-opened) |
| Every number in the tables below | evidence (computed; `tools/loom_bench.py`, seed 369) |
| Finite networks peak slightly on the disordered side (Ribeiro and others 2008) | evidence (V3: abstract read) |
| Attractor counts are not √N: linear in enumerations to N = 32 (Bilke and Sjunnesson 2001); the mean grows faster than any power (Samuelsson and Troein 2003) | evidence (V3: abstracts read) |
| "Computation peaks at the edge of chaos" | contested: evolved cellular automata did not cluster there (Mitchell, Hraber and Crutchfield 1993; V3 abstract) |
| Cell types are attractors, and their number tracks √(gene count) | interpretation (Kauffman); the √N part is contradicted by the counts above |
| The Loom Principle holds for creation at every scale | **speculation**: the model rhymes with it, and proves nothing about creation |

## What was measured

100 genes per network, 16 networks per point, 100 runs per network:
- **One-step spread:** a single flip, followed for one step.
- **Frozen share:** genes that do not change over 40 steps, after a 300-step settling period.
- **Damage:** the share of genes a single flip has changed after 100 steps, both over all runs and over the runs where the flip's effect survived.
- **Coordination:** N times the mean mutual information, in bits, between one gene now and another gene one step later. The same quantity with runs paired at random (chance) is subtracted. This follows the idea of Ribeiro and others; the details of their estimator were not read, so the comparison is about where the peak falls, not its height.

### The sweep: bias varied at K = 4

| λ | bias p | one-step spread | frozen share | damage, all runs | damage where it survived | theory | coordination above chance |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.2 | 0.026 | 0.20 | 1.00 | 0.000 | 0.000 | 0.000 | 0.00 ± 0.00 |
| 0.4 | 0.053 | 0.41 | 0.99 | 0.000 | 0.017 | 0.000 | 0.01 ± 0.00 |
| 0.6 | 0.082 | 0.58 | 0.99 | 0.000 | 0.018 | 0.000 | 0.02 ± 0.01 |
| 0.8 | 0.113 | 0.78 | 0.96 | 0.002 | 0.045 | 0.000 | 0.11 ± 0.05 |
| 1.0 | 0.146 | 1.00 | 0.89 | 0.008 | 0.077 | 0.000 | 0.31 ± 0.09 |
| 1.1 | 0.165 | 1.10 | 0.80 | 0.021 | 0.112 | 0.063 | 0.74 ± 0.18 |
| 1.2 | 0.184 | 1.21 | 0.76 | 0.035 | 0.129 | 0.120 | 0.87 ± 0.13 |
| 1.3 | 0.204 | 1.26 | 0.70 | 0.053 | 0.151 | 0.173 | 0.81 ± 0.13 |
| **1.4** | 0.226 | 1.41 | 0.50 | 0.088 | 0.197 | 0.221 | **0.91 ± 0.15** |
| 1.6 | 0.276 | 1.59 | 0.11 | 0.192 | 0.306 | 0.309 | 0.54 ± 0.02 |
| 1.8 | 0.342 | 1.78 | 0.02 | 0.285 | 0.384 | 0.386 | 0.39 ± 0.01 |
| 2.0 | 0.500 | 1.98 | 0.00 | 0.362 | 0.458 | 0.456 | 0.27 ± 0.01 |

The full 20-point sweep is in `kb/sources/loom_bench.json`. "Theory" is the annealed damage map d → 2p(1−p)(1 − (1 − d)^K) of Derrida and Pomeau.

### Inputs varied at p = ½

| K | λ | one-step spread | frozen share | damage where it survived | theory | coordination above chance |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.5 | 0.51 | 0.97 | 0.021 | 0.000 | 0.09 ± 0.04 |
| 2 | 1.0 | 0.97 | 0.76 | 0.107 | 0.001 | **1.30 ± 0.38** |
| 3 | 1.5 | 1.53 | 0.05 | 0.388 | 0.382 | 0.70 ± 0.07 |
| 4 | 2.0 | 1.98 | 0.00 | 0.455 | 0.456 | 0.27 ± 0.01 |
| 5 | 2.5 | 2.50 | 0.00 | 0.479 | 0.481 | 0.14 ± 0.00 |

### Attractors counted exactly at K = 2

Every one of the 2^N states is followed to the cycle it ends in. "Found" is what 100 random starts find, the way Kauffman counted.

| Genes N | Networks | Exact, mean | Median | Most in one network | Found by 100 starts | Missed | Share with basin under 1% | Mean cycle length | √N |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 200 | 2.29 | 2 | 12 | 2.21 | 3% | 0.03 | 2.36 | 2.83 |
| 10 | 200 | 2.67 | 2 | 16 | 2.59 | 3% | 0.04 | 2.39 | 3.16 |
| 12 | 200 | 2.90 | 2 | 28 | 2.69 | 7% | 0.10 | 2.71 | 3.46 |
| 14 | 100 | 3.31 | 2 | 16 | 2.98 | 10% | 0.11 | 3.05 | 3.74 |
| 16 | 50 | 3.02 | 2 | 13 | 2.68 | 11% | 0.13 | 3.19 | 4.00 |

## Against the prediction

| Predicted (written before the run) | Result |
|---|---|
| Coordination peaks at an intermediate λ, between 0.7 and 1.6 | **Held.** Peak at 1.4; band within one error 1.2 to 1.4; low at both ends (0.00 at λ 0.2, 0.27 at 2.0) |
| The frozen share falls without a peak | **Held** (1.00 to 0.00) |
| Late damage rises without a peak | **Held** (0.000 to 0.362) |
| The exact attractor count exceeds what 100 starts find | **Held** at every N |
| …by more as N grows | **Partly.** It rose from 3% to 11%, but N = 8 and 10 are level (3.1% and 3.0%) |
| The mean count exceeds the median | **Held**: the median is 2 at every size; a few networks hold many |

Calibration: the measured one-step spread matches λ = 2p(1−p)K to within 0.04 at all 25 settings. Where a flip survives, its damage matches the annealed theory to within 0.02 from λ 1.5 upward. Near the edge, finite networks deviate from the infinite-network theory, as they should.

## What this does and does not show

- **It shows** that in Kauffman's model, the measured coordination between parts is highest in a band just past the critical line, and low in both the frozen and the chaotic regimes. That is the shape H-B predicts, found in the oldest model of it, with the prediction fixed beforehand.
- **It does not show** that the peak is set by λ alone: the same λ gives very different coordination for different rule families (1.30 against 0.31).
- **It does not show** that computation, creativity or life peak at the edge of chaos. Coordination is not computation, and the computation claim is contested.
- **It does not settle** the attractor scaling. N ≤ 16 is too small to tell √N from linear. What it does show directly is the mechanism that biases sampled counts: attractors with small basins are missed.
- **It says nothing about creation.** A model can rhyme with a principle; only the speculation lane can carry the principle itself.

## Correction to the SOPHIA–LOGOS record

SL-002 §4 repeats Kauffman's figures (about 100,000 genes, about 256 cell types, attractors scaling as √N). [CONSOLIDATION_001](../CONSOLIDATION_001.md) §6 already marked the gene count as outdated. This bench adds that the √N scaling itself did not survive exact counting. The originals in `sophia_logos/` are unchanged; the correction lives here and on the KB node `boolean-networks`.

## Rerun

```
python3 mythos/tools/loom_bench.py --json mythos/kb/sources/loom_bench.json   # about 35 s
python3 mythos/tools/apply_bench_001.py                                       # KB node and edges (idempotent)
python3 mythos/tools/build_observatory.py
```

Live version: `observatory/lab.html#loom`. A network of 96 genes runs beside its twin with one gene flipped, and the reference curves are drawn underneath.

## Next questions

1. Does the coordination peak move toward λ = 1 as N grows, as Ribeiro and others find for infinite networks? (Rerun at N = 200 and 400.)
2. Do canalizing rules, common in real gene networks, move the peak?
3. Does the share of attractors missed by sampling keep rising if exact counts are pushed to N = 20?
