"""LEX CREATIONIS Bench 1 additions to the KB. Applied by tools/apply_bench_001.py.

The numbers in these claims come from kb/sources/loom_bench.json (tools/loom_bench.py, seed 369);
tools/test_mythos.py checks that they agree. The Loom Principle (SOPHIA-LOGOS H-B) enters only as a
speculation-lane claim: whether SOPHIA-LOGOS hypotheses become KB nodes is open (CONSOLIDATION_001 §9).
"""
TAG = "BENCH-001"
DATE = "2026-12-09"
BENCH = "tools/loom_bench.py; kb/sources/loom_bench.json (computed, seed 369)"

CHANGES = {}


def node(id, title, realms, kind, lane, cls, summary, claims, questions, checked=f"{TAG} {DATE}"):
    return dict(id=id, title=title, realms=realms, kind=kind, lane=lane, **{"class": cls}, summary=summary,
                claims=claims, questions=questions, origin=TAG, checked=checked)


NODES = [
    node("boolean-networks", "Gene networks at the edge of chaos", ["BIOS", "MORPHOS", "NEXUS"], "subject", "evidence",
         "Computationally demonstrated",
         ("Kauffman's random Boolean networks: each gene reads K others and switches by a random rule. One number, "
          "the sensitivity λ = 2p(1−p)K, separates networks that freeze (λ < 1) from networks where a single flip "
          "spreads everywhere (λ > 1). The laboratory runs them live, and a reference sweep tests whether "
          "coordination between genes peaks between the two. It does, slightly on the chaotic side. Counting "
          "attractors exactly shows that sampling from random starts misses some of them."),
         [{"lane": "evidence", "text": "Randomly constructed genetic nets as a model of gene regulation; cell types read as the net's stable cycles.",
           "src": "Kauffman 1969, J. Theor. Biol. 22: 437", "v": "V2", "url": "https://doi.org/10.1016/0022-5193(69)90015-0"},
          {"lane": "evidence", "text": "A single flip disturbs on average λ = 2p(1−p)K genes in the next step; λ = 1 is the critical line.",
           "src": "Derrida and Pomeau 1986, Europhys. Lett. 1: 45", "v": "V2", "url": "https://doi.org/10.1209/0295-5075/1/2/001"},
          {"lane": "evidence", "text": "Measured one-step spread matches λ = 2p(1−p)K to within 0.04 at all 25 settings swept (100 genes, 16 networks each).",
           "src": BENCH},
          {"lane": "evidence", "text": "Where a flip survives 100 steps, the share of genes it has changed matches the annealed theory (0.458 against 0.456 at λ = 2). Averaged over all runs it is lower, because the frozen core absorbs many flips.",
           "src": BENCH},
          {"lane": "evidence", "text": "Coordination between genes (N times the mean mutual information between one gene and another one step later, above chance) peaks at λ = 1.4 (0.91 ± 0.15); every point within one error of the peak lies between λ 1.2 and 1.4. The frozen share falls throughout.",
           "src": BENCH},
          {"lane": "evidence", "text": "For finite networks, average pairwise mutual information peaks near the critical value, slightly in the disordered regime.",
           "src": "Ribeiro, Kauffman, Lloyd-Price, Samuelsson, Socolar 2008, Phys. Rev. E 77: 011901 (abstract)", "v": "V3", "url": "https://arxiv.org/abs/0707.3642"},
          {"lane": "evidence", "text": "λ alone does not fix coordination: at λ = 1, unbiased networks with K = 2 reach 1.30 ± 0.38, biased networks with K = 4 reach 0.31 ± 0.09.",
           "src": BENCH},
          {"lane": "evidence", "text": "Counted exactly at K = 2 (all 2^N states followed to their cycles, N = 8 to 16), the mean number of attractors is 2.3 to 3.3 and the median 2. Following 100 random starts misses 3% of them at N = 8 and 11% at N = 16.",
           "src": BENCH},
          {"lane": "evidence", "text": "Full enumeration of critical networks up to N = 32 gives limit cycles growing linearly with N, in contrast to the often cited √N.",
           "src": "Bilke and Sjunnesson 2001, Phys. Rev. E 65: 016129 (abstract)", "v": "V3", "url": "https://arxiv.org/abs/cond-mat/0107035"},
          {"lane": "evidence", "text": "The average number of attractors in Kauffman networks grows faster than any power law with system size (proved).",
           "src": "Samuelsson and Troein 2003, Phys. Rev. Lett. 90: 098701 (abstract)", "v": "V3", "url": "https://arxiv.org/abs/cond-mat/0211020"},
          {"lane": "evidence", "text": "Cellular automata evolved to compute did not cluster near the 'critical' λ values, against the reading that computation peaks at the edge of chaos.",
           "src": "Mitchell, Hraber, Crutchfield 1993, Complex Systems 7: 89 (abstract)", "v": "V3", "url": "https://arxiv.org/abs/adap-org/9303003"},
          {"lane": "interpretation", "text": "The number of cell types tracks √(number of genes), because attractors do: Kauffman's argument. The √N scaling it rests on did not survive exact counting.",
           "src": "Kauffman 1969; contested by Bilke and Sjunnesson 2001 and Samuelsson and Troein 2003", "v": "V2"},
          {"lane": "speculation", "text": "The Loom Principle: organisation peaks at an intermediate degree of constraint, in creation at every scale. The bench finds the pattern in a model; it says nothing about creation.",
           "src": "SOPHIA-LOGOS SL-001, hypothesis H-B (sophia_logos/SL-001_ARCHITECTURE_OF_CREATION.md)"}],
         ["Does the coordination peak move toward λ = 1 as networks grow, as Ribeiro and others find for infinite networks?",
          "Do canalizing rules, common in real gene networks, move the peak?",
          "Does the share of attractors missed by sampling keep rising if exact counts are pushed to N = 20?"]),
]

EDGES = [
    ("boolean-networks", "kuramoto-sync", "parallel", "interpretation",
     "Both have a sharp threshold in one control number: coupling for oscillators, sensitivity λ for gene networks."),
    ("boolean-networks", "turing-morphogenesis", "parallel", "interpretation",
     "Two classic models of a cell or embryo organising itself from local rules, with no plan in the code."),
    ("grand-cosmic-loom", "boolean-networks", "inspires", "speculation",
     "The house loom read as a network poised between frozen and chaotic: a rhyme measured in a model, not in the world."),
]
