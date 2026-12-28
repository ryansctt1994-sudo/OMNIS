#!/usr/bin/env python3
"""Tests for the OMNIS Mythos instruments. Run: python3 -m unittest mythos/tools/test_mythos.py"""
import copy
import json
import math
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_observatory  # noqa: E402
import cycles  # noqa: E402
import frontier  # noqa: E402
import apply_verification  # noqa: E402
import import_at  # noqa: E402
import tuning  # noqa: E402
import mysteries  # noqa: E402
import apply_expedition_003  # noqa: E402
import apply_expedition_004  # noqa: E402
import apply_bench_001  # noqa: E402
import apply_consolidation_002  # noqa: E402
import apply_consolidation_003  # noqa: E402
import apo_lab  # noqa: E402
import build_source_register  # noqa: E402
import divine_matrix  # noqa: E402
import loom_bench  # noqa: E402
import r009r_recurring_concept  # noqa: E402
import r010_adaptive_memory  # noqa: E402
import r011_phronesis  # noqa: E402
from validate_kb import validate  # noqa: E402

KB = json.loads((HERE.parent / "kb" / "omnis_kb.json").read_text(encoding="utf-8"))


class KnowledgeBase(unittest.TestCase):
    def test_kb_is_valid(self):
        self.assertEqual(validate(KB), [])

    def test_observatory_data_is_in_sync(self):
        self.assertEqual(build_observatory.main(["x", "--check"]), 0)

    def _broken(self, mutate):
        kb = copy.deepcopy(KB)
        mutate(kb)
        return validate(kb)

    def test_house_mythology_cannot_claim_evidence(self):
        def m(kb):
            next(n for n in kb["nodes"] if n["kind"] == "house")["lane"] = "evidence"
        self.assertTrue(any("house mythology" in e for e in self._broken(m)))

    def test_edge_to_missing_node_is_caught(self):
        self.assertTrue(self._broken(
            lambda kb: kb["edges"].append({"a": "typhon", "b": "nowhere", "kind": "parallel",
                                           "lane": "speculation", "note": "x"})))

    def test_evidence_claim_needs_source(self):
        def m(kb):
            kb["nodes"][0]["claims"].append({"lane": "evidence", "text": "unsourced"})
        self.assertTrue(any("need a source" in e for e in self._broken(m)))

    def test_inspires_edges_are_speculation(self):
        def m(kb):
            next(e for e in kb["edges"] if e["kind"] == "inspires")["lane"] = "evidence"
        self.assertTrue(any("inspires" in e for e in self._broken(m)))

    def test_parallel_cannot_claim_descent(self):
        def m(kb):
            e = next(e for e in kb["edges"] if e["kind"] == "parallel" and e["lane"] == "evidence")
            e["note"] = "One is derived from the other."
        self.assertTrue(any("claims descent" in e for e in self._broken(m)))

    def test_every_realm_is_used_or_proposed(self):
        used = {r for n in KB["nodes"] for r in n["realms"]}
        self.assertEqual(used, set(KB["meta"]["realms"]))


class ContinuedFractions(unittest.TestCase):
    def test_pi(self):
        cf = cycles.continued_fraction(math.pi, 5)
        self.assertEqual(cf, [3, 7, 15, 1, 292])
        self.assertIn((355, 113), cycles.convergents(cf))

    def test_golden_ratio_gives_fibonacci(self):
        phi = (1 + 5 ** 0.5) / 2
        conv = cycles.convergents(cycles.continued_fraction(phi, 10))
        self.assertEqual(conv[:6], [(1, 1), (2, 1), (3, 2), (5, 3), (8, 5), (13, 8)])

    def test_semiconvergents_exclude_convergents(self):
        cf = [1, 13, 1, 16]
        self.assertIn((239, 223), cycles.semiconvergents(cf))
        self.assertNotIn((254, 237), cycles.semiconvergents(cf))


class AncientCycles(unittest.TestCase):
    rows = {r["name"]: r for r in cycles.analyse()}

    def test_metonic_and_octaeteris_are_convergents(self):
        self.assertEqual(self.rows["Metonic cycle"]["kind"], "convergent")
        self.assertEqual(self.rows["Octaeteris"]["kind"], "convergent")

    def test_saros_draconic_convergent_anomalistic_not(self):
        self.assertEqual(self.rows["Saros (draconic)"]["kind"], "convergent")
        self.assertEqual(self.rows["Saros (anomalistic)"]["kind"], "semiconvergent")

    def test_jupiter_71_is_the_odd_one_out(self):
        self.assertEqual(self.rows["Jupiter goal-year (71)"]["kind"], "semiconvergent")
        self.assertEqual(self.rows["Jupiter goal-year (83)"]["kind"], "convergent")

    def test_every_attested_cycle_is_best_for_its_length(self):
        for name, r in self.rows.items():
            self.assertTrue(r["best_for_size"], name)

    def test_a_poor_cycle_is_not_best(self):
        x = cycles.PERIODS["tropical_year"] / cycles.PERIODS["synodic_month"]
        # 7 years = 87 months is beaten by 3 years = 37 months.
        self.assertFalse(cycles.best_for_size(x, 87, 7))
        self.assertEqual(cycles.classify(x, 87, 7), "neither")

    def test_legendre_implies_convergent(self):
        for r in self.rows.values():
            if r["legendre"]:
                self.assertEqual(r["kind"], "convergent", r["name"])

    def test_summary_counts_distinct_fractions(self):
        s = cycles.summary(cycles.analyse())
        self.assertEqual(s["distinct_cycles"], 11)
        self.assertEqual(s["convergents"] + s["semiconvergents"] + s["neither"], 11)
        self.assertEqual(s["neither"], 0)


class NumberWheel(unittest.TestCase):
    """The 3-6-9 claim in the knowledge base, checked."""

    @staticmethod
    def orbit(base, mult=2, start=1):
        m = base - 1
        seen, x = [], start % m
        while x not in seen:
            seen.append(x)
            x = (x * mult) % m
        return [s or m for s in seen]

    def test_base_ten_doubling_skips_three_six_nine(self):
        self.assertEqual(self.orbit(10), [1, 2, 4, 8, 7, 5])

    def test_base_twelve_doubling_misses_only_the_top_root(self):
        # Roots work modulo 11 and 2 is a primitive root mod 11.
        self.assertEqual(sorted(self.orbit(12)), list(range(1, 11)))

    def test_base_thirteen_doubling_is_trapped(self):
        # Roots work modulo 12, which shares the factor 2 with the multiplier.
        self.assertEqual(self.orbit(13), [1, 2, 4, 8])


class SpiralOfFifths(unittest.TestCase):
    """HARMONY-001: which numbers of notes close the circle of fifths well."""

    @classmethod
    def setUpClass(cls):
        cls.a = tuning.analyse()
        cls.rows = {r["q"]: r for r in cls.a["attested"]}

    def test_scales_of_5_7_12_53_are_best_for_their_size(self):
        for q in (5, 7, 12, 53):
            self.assertTrue(self.rows[q]["best_first_kind"], q)

    def test_the_17_note_gamut_is_the_counter_case(self):
        self.assertFalse(self.rows[17]["best_first_kind"])

    def test_commas(self):
        self.assertAlmostEqual(self.a["pythagorean_comma_cents"], 23.46, places=2)
        self.assertAlmostEqual(self.a["mercator_comma_cents"], 3.615, places=3)

    def test_continued_fraction_of_the_fifth(self):
        self.assertEqual(self.a["cf"][:10], [0, 1, 1, 2, 2, 3, 1, 5, 2, 23])


class Frontier(unittest.TestCase):

    def test_frontier_is_deterministic(self):
        self.assertEqual(frontier.frontier(KB), frontier.frontier(copy.deepcopy(KB)))

    def test_leads_are_never_existing_threads(self):
        joined = {frozenset((e["a"], e["b"])) for e in KB["edges"]}
        for lead in frontier.frontier(KB)["leads"]:
            self.assertNotIn(frozenset((lead["a"], lead["b"])), joined)

    def test_realm_pair_count(self):
        st = frontier.frontier(KB)["stats"]
        n = len(frontier.frontier(KB)["realms"])
        self.assertEqual(st["realm_pairs"], n * (n - 1) // 2)


class RecoveredArchives(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        src = HERE.parent / "kb" / "sources"
        cls.cp = json.loads((src / "at_cp002.json").read_text(encoding="utf-8"))
        cls.ca = json.loads((src / "creature_audit_002.json").read_text(encoding="utf-8"))

    def test_checkpoint_has_39_records(self):
        self.assertEqual(len(self.cp["records"]), 39)

    def test_at_merge_is_idempotent(self):
        # The KB already holds the merge, so merging again must change nothing.
        kb = copy.deepcopy(KB)
        added, _, edges = import_at.merge(kb, self.cp)
        self.assertEqual((added, edges), (0, 0))
        self.assertEqual(kb, KB)

    def test_creature_register_has_103_records(self):
        self.assertEqual(len(self.ca["records"]), 103)
        self.assertEqual(len(self.ca["records"]), len({r["omn_id"] for r in self.ca["records"]}))

    def test_creature_kb_links_resolve(self):
        ids = {n["id"] for n in KB["nodes"]}
        for r in self.ca["records"]:
            if r["kb_node"]:
                self.assertIn(r["kb_node"], ids)

    def test_no_correction_is_dropped(self):
        # corrections_v2.csv holds CA002-001 to 050. Two name creatures the audit did not grade;
        # the first import dropped them silently (found in Consolidation 002).
        attached = [c["correction_id"] for r in self.ca["records"] for c in r["corrections"]]
        loose = [c["correction_id"] for c in self.ca["unattached_corrections"]]
        everything = sorted(attached + loose)
        self.assertEqual(everything, [f"CA002-{i:03d}" for i in range(1, 51)])
        graded = {r["omn_id"] for r in self.ca["records"]}
        for c in self.ca["unattached_corrections"]:
            self.assertNotIn(c["omn_id"], graded)


class VerificationPass(unittest.TestCase):
    """VP-001: the pass is applied, idempotent, and never loses a claim."""

    @classmethod
    def setUpClass(cls):
        cls.vp = apply_verification.load_pass()
        cls.by_id = {n["id"]: n for n in KB["nodes"]}

    def test_every_pass_node_is_marked(self):
        for nid in self.vp.V:
            self.assertTrue(self.by_id[nid]["checked"].startswith("VP-001"), nid)

    def test_applying_again_changes_nothing(self):
        kb = copy.deepcopy(KB)
        stats = apply_verification.apply(kb, self.vp)
        self.assertEqual((stats["replaced"], stats["added"]), (0, 0))
        self.assertEqual(kb, KB)

    def test_corrected_claims_are_kept(self):
        kept = [c for n in KB["nodes"] for c in n.get("superseded_claims", []) if c.get("superseded_by") == "VP-001"]
        self.assertEqual(len(kept), 5)

    def test_read_claims_name_what_was_read(self):
        # V2 and above mean a source was opened, so each must say which (computed V5 excepted).
        for n in KB["nodes"]:
            for c in n["claims"]:
                if c.get("pass") == "VP-001" and c["v"] in ("V2", "V3", "V4"):
                    self.assertTrue(c.get("url"), (n["id"], c["text"][:40]))

    def test_disputes_found_in_the_pass(self):
        disputed = {n["id"] for n in KB["nodes"] for c in n["claims"] if c.get("pass") == "VP-001" and c.get("verdict") == "disputed"}
        self.assertEqual(disputed, {"girih", "maya-calendar-round", "nebra-disc", "oumuamua"})


class ObservatoryOfMysteries(unittest.TestCase):
    """Expedition 003: each instrument's headline result, recomputed."""

    def test_nebra_date_moves_the_arcs_less_than_half_a_degree(self):
        a, b = mysteries.solstice_span(51.28, -1599), mysteries.solstice_span(51.28, -599)
        self.assertLess(abs(a - b), 0.5)
        self.assertGreater(82 - a, 1.0)  # the find site misses 82 by more than the date effect

    def test_nebra_82_degrees_fits_about_51_9_north(self):
        self.assertAlmostEqual(mysteries.latitude_for_span(82.0, -1599), 51.88, delta=0.02)

    def test_obliquity_was_larger_in_the_bronze_age(self):
        self.assertAlmostEqual(mysteries.obliquity(-1599), 23.88, delta=0.01)
        self.assertLess(mysteries.obliquity(2000), 23.44)

    def test_penrose_never_repeats_periodic_does(self):
        pen = mysteries.best_translation(mysteries.penrose_vertices())[0]
        per = mysteries.best_translation(mysteries.periodic_discs())[0]
        self.assertLess(pen, 0.95)
        self.assertEqual(per, 1.0)

    def test_oumuamua_water_fails_on_gas_not_energy(self):
        a = mysteries.energy_limited_accel(40, 500, "H2O")
        self.assertGreater(a, mysteries.OBSERVED_A1)
        q = mysteries.required_production((240, 40, 40), 500, "H2O")
        self.assertGreater(q / mysteries.WATER_LIMIT, 50)

    def test_oumuamua_nitrogen_passes_the_energy_check(self):
        self.assertGreater(mysteries.energy_limited_accel(40, 1000, "N2"), mysteries.OBSERVED_A1)

    def test_sail_area_to_mass(self):
        self.assertAlmostEqual(mysteries.sail_area_to_mass(), 0.542, places=2)

    def test_voynich_script_is_more_predictable_than_every_language(self):
        st = json.loads((HERE.parent / "kb" / "sources" / "voynich_stats.json").read_text(encoding="utf-8"))
        rows = {r["label"]: r for r in st["rows"]}
        langs = [r for k, r in rows.items() if "Voynich" not in k]
        voy = [r for k, r in rows.items() if "Voynich" in k]
        self.assertTrue(langs and voy)
        self.assertLess(max(r["h2"] for r in voy), min(r["h2"] for r in langs))


class Expedition003(unittest.TestCase):
    def test_girih_summary_is_the_stewards_wording_and_the_old_one_is_kept(self):
        g = next(n for n in KB["nodes"] if n["id"] == "girih")
        self.assertTrue(g["summary"].endswith("Its precise mathematical classification remains disputed."))
        self.assertIn("five centuries before Penrose", g["superseded_summary"][0]["text"])
        self.assertEqual(g["superseded_claims"][0]["superseded_by"], "EXPEDITION-003")

    def test_quasicrystal_reading_is_not_in_the_evidence_lane(self):
        g = next(n for n in KB["nodes"] if n["id"] == "girih")
        for c in g["claims"]:
            if "quasicrystal" in c["text"] and "translation test" not in c["text"]:
                self.assertNotEqual(c["lane"], "evidence", c["text"])

    def test_apply_is_idempotent(self):
        kb = json.loads((HERE.parent / "kb" / "omnis_kb.json").read_text(encoding="utf-8"))
        self.assertEqual(apply_expedition_003.apply(copy.deepcopy(kb)), kb)


class Expedition004(unittest.TestCase):
    SRC = HERE.parent / "kb" / "sources"

    def test_hypogeum_peaks_are_equal_in_ratio_not_in_hz(self):
        sp = mysteries.spacing(mysteries.WOLFE_PEAKS)
        self.assertLess(sp["ratio"], 0.12)
        self.assertGreater(sp["hz"], 0.3)
        fit = mysteries.ladder_fit(mysteries.WOLFE_PEAKS)
        self.assertLess(fit["equal_ratio"] * 4, fit["equal_step"])

    def test_tube_harmonics_are_equal_in_hz_not_in_ratio(self):
        sp = mysteries.spacing([37.3 * n for n in range(1, 10)])
        self.assertLess(sp["hz"], 1e-9)
        self.assertGreater(sp["ratio"], 0.4)

    def test_chance_of_an_even_pick_grows_with_candidate_peaks(self):
        a, b = mysteries.pick_chance(15, 2000), mysteries.pick_chance(40, 2000)
        self.assertLess(a, 0.01)
        self.assertGreater(b, 0.1)

    def test_no_cipher_procedure_matches_length_predictability_and_doubling(self):
        d = json.loads((self.SRC / "cipher_lab.json").read_text(encoding="utf-8"))
        rows = {r["scheme"]: r for r in d["rows"]}
        self.assertLess(rows["verbose"]["h2"][0], 2.4)          # predictability reachable...
        self.assertGreater(rows["verbose"]["mean_word"][0], 9)  # ...only with long words
        self.assertLess(rows["verbose"]["repeats"][1], 1)       # and no doubling
        self.assertLess(rows["table"]["hapax"][1], 0.01)        # tables: tiny vocabulary
        hits = [h for t in d["tradeoff"]["texts"] for h in t["hits"]]
        self.assertTrue(all(h["rigidity"] < 0.75 and h["repeats"] < 3 for h in hits))

    def test_cosmologies_cells_are_sourced(self):
        d = json.loads((self.SRC / "cosmologies.json").read_text(encoding="utf-8"))
        motifs = {m["id"] for m in d["motifs"]}
        for cu in d["cultures"]:
            for c in cu["cells"]:
                self.assertIn(c["motif"], motifs)
                self.assertTrue(c["src"])
                if c["v"] == "V3":
                    self.assertTrue(c["url"], (cu["id"], c["motif"]))

    def test_chamber_modes_correction_keeps_the_old_reading(self):
        n = next(x for x in KB["nodes"] if x["id"] == "chamber-modes")
        self.assertIn("one long dimension", n["superseded_title"][0]["text"])
        self.assertIn("ratio", n["summary"])

    def test_apply_is_idempotent(self):
        kb = json.loads((HERE.parent / "kb" / "omnis_kb.json").read_text(encoding="utf-8"))
        self.assertEqual(apply_expedition_004.apply(copy.deepcopy(kb)), kb)


class Bench001(unittest.TestCase):
    """LEX CREATIONIS Bench 1: random Boolean networks."""
    SRC = HERE.parent / "kb" / "sources" / "loom_bench.json"

    def test_bias_for_inverts_lambda(self):
        for k in (2, 3, 4, 5):
            for x in (0.3, 1.0, k / 2):
                self.assertAlmostEqual(loom_bench.lam(k, loom_bench.bias_for(x, k)), x, places=9)

    def test_annealed_damage_vanishes_below_the_edge(self):
        self.assertEqual(loom_bench.annealed_damage(2, 0.25), 0.0)     # lambda 0.75
        self.assertAlmostEqual(loom_bench.annealed_damage(4, 0.5), 0.4563, places=3)

    def test_measured_spread_matches_derrida_pomeau(self):
        rng = loom_bench.np.random.default_rng(1)
        for k, p in ((2, 0.5), (4, 0.5), (4, 0.15)):
            got = sum(loom_bench.derrida(loom_bench.make_net(80, k, p, rng), rng) for _ in range(6)) / 6
            self.assertAlmostEqual(got, loom_bench.lam(k, p), delta=0.15)

    def test_ordered_networks_freeze_and_chaotic_ones_do_not(self):
        rng = loom_bench.np.random.default_rng(2)
        f1 = loom_bench.dynamics(loom_bench.make_net(60, 1, 0.5, rng), rng, runs=20, transient=100, window=20)[0]
        f5 = loom_bench.dynamics(loom_bench.make_net(60, 5, 0.5, rng), rng, runs=20, transient=100, window=20)[0]
        self.assertGreater(f1, 0.8)
        self.assertLess(f5, 0.1)

    def test_attractors_of_a_hand_built_map(self):
        succ = loom_bench.np.array([1, 2, 0, 3, 3, 4])   # a 3-cycle, and a fixed point drained by 4 and 5
        lengths, basins, of = loom_bench.attractors(succ)
        self.assertEqual(sorted(zip(lengths, basins.tolist())), [(1, 3), (3, 3)])
        self.assertEqual(len(set(of[[3, 4, 5]].tolist())), 1)

    def test_copying_network_has_every_state_as_a_fixed_point(self):
        np = loom_bench.np
        net = (np.array([[0], [1], [2]]), np.array([[0, 1]] * 3, dtype=np.uint8))
        lengths, basins, _ = loom_bench.attractors(loom_bench.successors(net))
        self.assertEqual(lengths, [1] * 8)

    def test_sampling_never_finds_more_than_exist(self):
        rng = loom_bench.np.random.default_rng(3)
        for _ in range(10):
            lengths, _, of = loom_bench.attractors(loom_bench.successors(loom_bench.make_net(10, 2, 0.5, rng)))
            self.assertLessEqual(loom_bench.sampled_count(of, rng, 20), len(lengths))

    def test_pair_mi_counts_a_copied_bit_as_one_bit(self):
        rng = loom_bench.np.random.default_rng(4)
        A = rng.integers(0, 2, size=(4000, 2))
        self.assertAlmostEqual(loom_bench.pair_mi(A, A[:, ::-1]), 1.0, delta=0.01)
        self.assertLess(loom_bench.pair_mi(A, rng.integers(0, 2, size=(4000, 2))), 0.01)

    def test_reference_run_records_prediction_and_verdict(self):
        d = json.loads(self.SRC.read_text(encoding="utf-8"))
        self.assertIn("before the reference run", d["prediction"]["written"])
        v = d["verdict"]
        self.assertTrue(v["peak_inside_band"] and v["peak_is_interior"] and v["frozen_falls"])
        self.assertLess(v["derrida_max_error"], 0.04)
        self.assertTrue(v["attractors_undercounted"] and v["mean_exceeds_median"])

    def test_kb_claims_agree_with_the_reference_run(self):
        d = json.loads(self.SRC.read_text(encoding="utf-8"))
        text = " ".join(c["text"] for c in next(n for n in KB["nodes"] if n["id"] == "boolean-networks")["claims"])
        pk = d["verdict"]["coordination_peak"]
        self.assertIn(f"λ = {pk['lambda']} ({pk['value']:.2f} ± {pk['se']:.2f})", text)
        self.assertIn(f"between λ {pk['band'][0]} and {pk['band'][1]}", text)
        top = d["bias_sweep"][-1]
        self.assertIn(f"{top['damage_if_alive']:.3f} against {top['damage_annealed']:.3f}", text)
        k2 = next(r for r in d["k_sweep"] if r["k"] == 2)
        b1 = next(r for r in d["bias_sweep"] if abs(r["lambda"] - 1) < 1e-9)
        self.assertIn(f"{k2['coord']:.2f} ± {k2['coord_se']:.2f}", text)
        self.assertIn(f"{b1['coord']:.2f} ± {b1['coord_se']:.2f}", text)
        a = d["attractors"]
        self.assertIn(f"misses {round(a[0]['missed_share'] * 100)}% of them at N = {a[0]['n']} and "
                      f"{round(a[-1]['missed_share'] * 100)}% at N = {a[-1]['n']}", text)

    def test_loom_principle_stays_in_the_speculation_lane(self):
        n = next(x for x in KB["nodes"] if x["id"] == "boolean-networks")
        loom = [c for c in n["claims"] if "Loom Principle" in c["text"]]
        self.assertEqual([c["lane"] for c in loom], ["speculation"])

    def test_apply_is_idempotent(self):
        kb = json.loads((HERE.parent / "kb" / "omnis_kb.json").read_text(encoding="utf-8"))
        self.assertEqual(apply_bench_001.apply(copy.deepcopy(kb)), kb)


class Consolidation002(unittest.TestCase):
    """The Dropbox and Drive sweep of 9 Dec 2026."""

    def setUp(self):
        self.by = {n["id"]: n for n in KB["nodes"]}

    def test_apply_is_idempotent(self):
        kb = json.loads((HERE.parent / "kb" / "omnis_kb.json").read_text(encoding="utf-8"))
        self.assertEqual(apply_consolidation_002.apply(copy.deepcopy(kb)), kb)

    def test_replaced_summary_is_kept(self):
        old = self.by["grand-cosmic-loom"]["superseded_summary"]
        self.assertTrue(any(o["superseded_by"] == "CONS-002" for o in old))

    def test_carian_numbers(self):
        claims = " ".join(c["text"] for c in self.by["carian-incursion"]["claims"])
        digest = "9c4f1e8a2b3d6c7f5a0e1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2"  # as printed in the PDF
        self.assertIn(f"has {len(digest)} hexadecimal digits", claims)
        self.assertNotEqual(len(digest), 64)
        self.assertIn(f"{100e6 / 90000:,.1f} Hz", claims)

    def test_hermetica_claims_rest_on_the_atlas_at_v1(self):
        added = [c for n in KB["nodes"] for c in n["claims"]
                 if c.get("pass") == "CONS-002" and "Hermetic Knowledge Atlas" in c["src"]]
        self.assertEqual(len(added), 6)
        self.assertEqual({c["v"] for c in added}, {"V1"})

    def test_no_single_use_download_links_are_committed(self):
        # Source links and folder references are kept (approved 9 Dec 2026). Temporary download URLs are not:
        # anyone holding one can fetch the file once, so they never belong in the tree.
        bad = "dropbox" + "usercontent.com"
        for f in HERE.parent.rglob("*"):
            if f.is_file() and f.suffix in (".md", ".json", ".py", ".js", ".html", ".csv"):
                self.assertNotIn(bad, f.read_text(encoding="utf-8", errors="replace"), str(f.relative_to(HERE.parent)))


class Consolidation003(unittest.TestCase):
    """Recovered research, reproduced and merged with its provenance."""
    ROOT = HERE.parent

    def setUp(self):
        self.by = {n["id"]: n for n in KB["nodes"]}

    def load(self, name):
        return json.loads((self.ROOT / "kb" / "sources" / name).read_text(encoding="utf-8"))

    def test_apply_is_idempotent(self):
        kb = json.loads((self.ROOT / "kb" / "omnis_kb.json").read_text(encoding="utf-8"))
        self.assertEqual(apply_consolidation_003.apply(copy.deepcopy(kb)), kb)

    def test_r1_is_archived_byte_for_byte(self):
        import hashlib
        data = (self.ROOT / "codex" / "GRAND_COSMIC_LOOM_MASTER_CODEX_R1_2026-12-09.md").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.load("codex_r1_map.json")["meta"]["sha256"])

    def test_apo_package_checksums_match(self):
        import hashlib
        pkg = self.ROOT / "research" / "apo-research"
        lines = (pkg / "SHA256SUMS").read_text(encoding="utf-8").split("\n")
        sums = [line.split("  ", 1) for line in lines if line.strip()]
        self.assertEqual(len(sums), 9)
        for digest, name in sums:
            self.assertEqual(hashlib.sha256((pkg / name).read_bytes()).hexdigest(), digest, name)

    def test_apo_package_reproduces_its_results(self):
        import shutil
        import subprocess
        import tempfile
        pkg = self.ROOT / "research" / "apo-research"
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "apo"
            shutil.copytree(pkg, run)
            for script in ("selftest.py", "run_all.py"):
                p = subprocess.run([sys.executable, "-I", script], cwd=run, capture_output=True, text=True, timeout=120)
                self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("76440 evaluations agree", subprocess.run(
                [sys.executable, "-I", "selftest.py"], cwd=run, capture_output=True, text=True, timeout=120).stdout)
            self.assertEqual((run / "RESULTS.json").read_bytes(), (pkg / "RESULTS.json").read_bytes())

    def test_exact_half_and_the_divergence_criterion(self):
        from fractions import Fraction
        prod = Fraction(1)
        for t in range(1000):
            prod *= 1 - Fraction(1, (t + 2) ** 2)
        self.assertEqual(prod, Fraction(1002, 2 * 1001))
        d = apo_lab.build()
        self.assertTrue(all(d["closed_forms"].values()))
        seq = {r["id"]: r for r in d["sequences"]}
        self.assertAlmostEqual(seq["inverse-square"]["at_10000"], 0.5, places=4)
        self.assertLess(seq["harmonic"]["at_10000"], 1e-3)
        self.assertAlmostEqual(seq["geometric"]["at_10000"], 0.288788095, places=8)

    def test_generated_sources_are_current(self):
        self.assertEqual(json.dumps(apo_lab.build(), indent=1, ensure_ascii=False) + "\n",
                         (self.ROOT / "kb" / "sources" / "apo_lab.json").read_text(encoding="utf-8"))
        self.assertEqual(divine_matrix.render(), (self.ROOT / "kb" / "sources" / "divine_matrix.json").read_text(encoding="utf-8"))
        self.assertEqual(build_source_register.render(), (self.ROOT / "kb" / "sources" / "source_register.json").read_text(encoding="utf-8"))

    def test_divine_matrix_recount(self):
        d = self.load("divine_matrix.json")
        self.assertEqual(d["figures"], 15)
        self.assertEqual(d["threshold_at_least_moderate"], 15)
        self.assertEqual(d["logos_row"]["scores"]["Threshold"], 3)
        self.assertIn("Barbelo (Gnostic)", d["strong_descent"])
        claims = " ".join(c["text"] for c in self.by["divine-feminine-threshold"]["claims"])
        self.assertIn("all 15 figures", claims)

    def test_register_covers_every_cited_source_and_node(self):
        ids = {s["id"] for s in self.load("source_register.json")["sources"]}
        self.assertEqual(sum(s["registered_by"] == "R1" for s in self.load("source_register.json")["sources"]), 41)
        museum, cx, codex = self.load("museum.json"), self.load("contradictions.json"), self.load("codex_r1_map.json")
        halls = {h["id"] for h in museum["halls"]}
        cited, nodes = [], []
        for e in museum["exhibits"]:
            self.assertIn(e["hall"], halls)
            self.assertTrue(e["exposed_by"].strip(), e["id"])
            cited += e["sources"]
            nodes += e["nodes"]
        for x in cx["items"]:
            self.assertIn(x["status"], cx["meta"]["status_values"])
            cited += x["sources"]
            nodes += x["nodes"]
        for v in codex["volumes"]:
            for ch in v["chapters"]:
                cited += ch["sources"]
                nodes += ch["nodes"]
        self.assertEqual(sorted(set(cited) - ids), [])
        self.assertEqual(sorted(set(nodes) - set(self.by)), [])
        self.assertEqual(sum(len(v["chapters"]) for v in codex["volumes"]), 25)  # prologue + 24 chapters

    def test_parable_one_arithmetic(self):
        self.assertLess(0.5 * 1 + 0.3 * 0 + 0.2 * 0, 0.6)   # pure self-origination can never halt
        w = {"S": 1.0, "B": 0.6, "E": 0.4}
        self.assertGreaterEqual(w["S"], 0.6)
        self.assertGreaterEqual(w["B"], 0.6)
        self.assertEqual(w["E"], 0.4)                      # reaches 'ground' (0.4), never 'halt'

    def test_cons_002_claims_now_carry_their_links(self):
        missing = [(n["id"], c["src"]) for n in KB["nodes"] for c in n["claims"]
                   if c.get("pass") == "CONS-002" and "url" not in c]
        # Only the claim sourced to R1 itself has no link: R1 is archived in this repository.
        self.assertEqual([m[0] for m in missing], ["grand-cosmic-loom"])

    def test_new_house_and_tradition_nodes_keep_their_lanes(self):
        self.assertEqual(self.by["choir-architecture"]["lane"], "speculation")
        self.assertEqual(self.by["apokatastasis"]["lane"], "tradition")
        apo = self.by["apo-opportunity-acceptance"]
        self.assertEqual({c["v"] for c in apo["claims"] if c["lane"] == "evidence"}, {"V5"})
        self.assertIn("METAPHYSICALLY OPEN", " ".join(c.get("note", "") for c in apo["claims"]))

class RealmCrosswalk(unittest.TestCase):
    """The proposed CARTOGRAPH-to-realm lens (CONS-003 follow-up). A lens, not a classification."""

    ROOT = Path(__file__).resolve().parent.parent

    def setUp(self):
        self.cw = json.loads((self.ROOT / "kb" / "sources" / "realm_crosswalk.json").read_text(encoding="utf-8"))
        self.kb = json.loads((self.ROOT / "kb" / "omnis_kb.json").read_text(encoding="utf-8"))
        self.realms = set(self.kb["meta"]["realms"])

    def test_twelve_domains_with_the_relay_names(self):
        names = [x["domain"] for x in self.cw["domains"]]
        self.assertEqual(names, ["ARCHĒ", "THEOS", "COSMOS", "SOPHIA", "PSYCHE", "GNOSIS", "LOGOS",
                                 "CHRONOS", "ALCHEMIA", "MYTHOS", "ESCHATON", "ARCANA"])

    def test_every_named_realm_exists_and_every_domain_maps_somewhere(self):
        for x in self.cw["domains"]:
            self.assertTrue(x["realms"], x["domain"])
            self.assertTrue(set(x["realms"]) <= self.realms, x["domain"])

    def test_every_realm_is_mapped_or_recorded_as_unmapped_with_a_reason(self):
        reached = {r for x in self.cw["domains"] for r in x["realms"]}
        unmapped = {u["realm"]: u["reason"] for u in self.cw["unmapped_realms"]}
        self.assertEqual(set(unmapped) & reached, set())
        self.assertEqual(self.realms - reached, set(unmapped))
        self.assertTrue(all(len(r) > 40 for r in unmapped.values()))

    def test_the_arcana_collision_is_recorded_not_resolved(self):
        names = [c["name"] for c in self.cw["collisions"]]
        self.assertIn("ARCANA", names)
        arcana = next(c for c in self.cw["collisions"] if c["name"] == "ARCANA")
        self.assertIn("open steward decision", arcana["status"])
        alch = next(x for x in self.cw["domains"] if x["domain"] == "ALCHEMIA")
        self.assertEqual(alch["realms"], ["ARCANA"])  # namespaced, not reassigned

    def test_the_lens_is_marked_proposed(self):
        self.assertIn("proposed", self.cw["meta"]["status"])


class Consolidation004(unittest.TestCase):
    """First increment: recovered manuscripts, the Cryptid crosswalk, contradiction updates."""

    ROOT = Path(__file__).resolve().parent.parent

    def _load(self, rel):
        return json.loads((self.ROOT / rel).read_text(encoding="utf-8"))

    def test_cryptid_crosswalk_counts_and_audit_ids_are_real(self):
        cw = self._load("kb/sources/cryptid_crosswalk.json")
        audit = {r["omn_id"]: r for r in self._load("kb/sources/creature_audit_002.json")["records"]}
        self.assertEqual(cw["summary"], {"entries": 18, "in_audit_103": 7, "not_in_audit": 11, "kb_nodes": 1})
        for e in cw["entries"]:
            if e["audit_match"]:
                rec = audit[e["audit_match"]["omn_id"]]
                self.assertEqual(rec["name"], e["audit_match"]["audit_name"])
                self.assertEqual(rec["v_level"], e["audit_match"]["v_level"])

    def test_archived_cryptid_page_still_has_the_eighteen_entries(self):
        html = (self.ROOT / "research/recovered-2026-12-09/cryptid-field-codex/Cryptid Field Codex.html").read_text(encoding="utf-8")
        block = html[html.index("const DATA = [") : html.index("\n];", html.index("const DATA"))]
        names = re.findall(r'name:"([^"]+)"', block)
        cw = self._load("kb/sources/cryptid_crosswalk.json")
        self.assertEqual(len(names), 18)
        self.assertEqual(names, [e["name"] for e in cw["entries"]])

    def test_recovered_file_hashes_match_the_readme(self):
        import hashlib
        base = self.ROOT / "research/recovered-2026-12-09"
        readme = (base / "README.md").read_text(encoding="utf-8")
        for rel in ["logos-primus/LOGOS_PRIMUS_drive-1642x_modified-2026-03-28.md",
                    "logos-primus/LOGOS_PRIMUS_drive-1x3IJ_2025-09-30.md",
                    "logos-primus/LOGOS_PRIMUS_drive-1j7rd_2025-10-01.md",
                    "cryptid-field-codex/Cryptid Field Codex.html",
                    "book-of-errors/The Book of Errors (1) dropbox-superseded.pdf"]:
            digest = hashlib.sha256((base / rel).read_bytes()).hexdigest()
            self.assertIn(digest, readme, rel)

    def test_book_of_errors_repo_copy_is_the_dropbox_oct4_draft(self):
        import hashlib
        digest = hashlib.sha256((self.ROOT / "research/book-of-errors-2026-10-04.md").read_bytes()).hexdigest()
        self.assertTrue(digest.startswith("af77b4391108244f"))

    def test_archived_book_of_errors_pdf_is_an_earlier_variant(self):
        # Correction (2026-12-09): the located PDF is not a later edition with
        # Parables IV/V; it holds Parable I only. A size or text match with the
        # Drive copy is not byte identity, so the README must not claim it.
        cx15 = {i["id"]: i for i in self._load("kb/sources/contradictions.json")["items"]}["CX-15"]
        self.assertIn("Parable I", cx15["update_2026_12_09"])
        readme = (self.ROOT / "research/recovered-2026-12-09/README.md").read_text(encoding="utf-8")
        self.assertIn("4f58eca246b5f6bc7e7e364f6ff4fcd5a341df73725ce0b0b1c38a20a82fd513", readme)

    def test_logos_primus_comparison_and_register(self):
        doc = (self.ROOT / "research/logos-primus/COMPARISON_001.md").read_text(encoding="utf-8")
        self.assertIn("one text", doc.lower())
        self.assertIn("byte-identical", doc)
        reg = {s["id"]: s for s in self._load("kb/sources/source_register.json")["sources"]}
        self.assertEqual(reg["X18"]["use"], "Later edition of S29")   # original kept
        self.assertIn("EARLIER variant", reg["X18"]["update_2026_12_09"])
        self.assertIn("1642xcEgVqGzy0MBFirq6Gcphs1iC1cBUnZIFFvrfLZA", reg["X26"]["url"])
        museum = {e["id"]: e for e in self._load("kb/sources/museum.json")["exhibits"]}
        self.assertEqual([museum[m]["hall"] for m in ("M-29", "M-30", "M-31")], ["ours", "record", "formal"])

    def test_logos_primus_bodies_a_and_b_are_identical(self):
        base = self.ROOT / "research/recovered-2026-12-09/logos-primus"
        body = lambda f: (base / f).read_text(encoding="utf-8").split("Works cited")[0]
        a = body("LOGOS_PRIMUS_drive-1642x_modified-2026-03-28.md")
        b = body("LOGOS_PRIMUS_drive-1x3IJ_2025-09-30.md")
        c = body("LOGOS_PRIMUS_drive-1j7rd_2025-10-01.md")
        self.assertGreater(len(a), 50000)
        self.assertEqual(a.split("\n#", 1)[1], b.split("\n#", 1)[1])
        self.assertNotEqual(a, c)

    def test_cx15_is_resolved_and_keeps_its_original_resolution(self):
        items = {i["id"]: i for i in self._load("kb/sources/contradictions.json")["items"]}
        cx15 = items["CX-15"]
        self.assertEqual(cx15["status"], "resolved")
        self.assertIn("The Museum uses the Oct 4 draft", cx15["resolution"])  # original text kept
        self.assertIn("update_2026_12_09", cx15)
        self.assertIn("X18", cx15["sources"])

    def test_cx17_reconciled_and_keeps_its_partial_crosswalk(self):
        items = {i["id"]: i for i in self._load("kb/sources/contradictions.json")["items"]}
        self.assertEqual(items["CX-17"]["status"], "reconciled")  # was open until the 225 atlas arrived
        self.assertIn("cryptid_crosswalk.json", items["CX-17"]["update_2026_12_09"])
        self.assertIn("0 mismatches", items["CX-17"]["update_2026_12_10"])
        self.assertIn(items["CX-01"]["status"], ("kept-both", "resolved"))  # kept-both after X14; resolved by LOR-001
        self.assertIn("image", items["CX-01"]["update_2026_12_10b"])


class Uploads20261209(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    def test_federated_atlas_is_rebuilt_from_the_archived_zip(self):
        import federated_atlas
        self.assertEqual(federated_atlas.render(), (self.ROOT / "kb/sources/federated_atlas.json").read_text(encoding="utf-8"))

    def test_atlas_counts_and_audit_subset(self):
        d = json.loads((self.ROOT / "kb/sources/federated_atlas.json").read_text(encoding="utf-8"))
        self.assertEqual(d["checkpoint_004"]["by_namespace"], {"AN": 5, "AT": 27, "OMN": 225})
        self.assertEqual(d["creature_audit_vs_kb"]["grade_or_name_mismatches"], [])
        self.assertTrue(d["creature_audit_vs_kb"]["all_in_checkpoint_004"])
        self.assertEqual(d["creature_audit_vs_kb"]["unaudited_OMN"], 122)
        self.assertEqual(len(d["checkpoint_lineage"]["added_after_001"]), 32)
        self.assertEqual(d["at_branch"]["kb_only"], [f"AT-{n}" for n in range(28, 40)])
        cc = d["cryptid_codex_vs_atlas"]
        self.assertEqual((cc["in_atlas"], cc["in_atlas_audited"]), (9, 7))
        self.assertEqual(d["meta"]["staging_manifest"]["canonical_changes"], 0)

    def test_upload_hashes_match_the_readme(self):
        import hashlib
        base = self.ROOT / "research/uploads-2026-12-09"
        readme = (base / "README.md").read_text(encoding="utf-8")
        files = [p for p in base.iterdir() if p.name != "README.md"]
        self.assertEqual(len(files), 5)
        for p in files + [self.ROOT / "codex/GRAND_COSMIC_LOOM_MASTER_CODEX_2026-12-06.md"]:
            self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(), readme, p.name)

    def test_at_disputes_withdraw_without_editing_grades(self):
        disp = json.loads((self.ROOT / "kb/sources/at_disputes.json").read_text(encoding="utf-8"))
        ids = [r["claim_id"] for r in disp["responses"]]
        self.assertEqual(ids, ["AT-01-C3", "AT-11-C1", "AT-35-C2", "AT-37-C1"])
        at = json.loads((self.ROOT / "kb/sources/at_cp002.json").read_text(encoding="utf-8"))
        claims = {c["id"]: c for r in at["records"] for c in r["claims"]}
        self.assertEqual(sorted(k for k, c in claims.items() if c["v"] == "V5"), sorted(ids))  # originals kept
        museum = {e["id"]: e for e in json.loads((self.ROOT / "kb/sources/museum.json").read_text(encoding="utf-8"))["exhibits"]}
        self.assertEqual(museum["M-32"]["hall"], "ours")


class L1Preregistration(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    @classmethod
    def setUpClass(cls):
        import l1_test
        cls.L = l1_test

    def test_existing_matrix_is_inconclusive_by_the_ceiling_rule(self):
        d = json.loads((self.ROOT / "kb/sources/divine_matrix.json").read_text(encoding="utf-8"))
        rows = [{"tradition": "matrix", "gender": "M" if r["figure"].startswith("Logos") else "F",
                 "threshold": r["scores"]["Threshold"]} for r in d["rows"]]
        self.assertFalse(self.L.ceiling_check(rows)["discriminating"])          # DM-1
        self.assertTrue(self.L.verdict(rows, coder_alpha=1.0).startswith("INCONCLUSIVE: non-discriminating"))

    def test_alpha_gate_and_alpha_bounds(self):
        a = [0, 1, 2, 3, 2, 1, 0, 3]
        self.assertAlmostEqual(self.L.alpha_ordinal(a, a), 1.0)
        self.assertLess(self.L.alpha_ordinal(a, list(reversed(a))), 0.2)
        self.assertTrue(self.L.verdict([], coder_alpha=0.5).startswith("INCONCLUSIVE: coders disagree"))

    def _rows(self, f_scores, m_scores, traditions=4):
        rows = []
        for t in range(traditions):
            rows += [{"tradition": f"T{t}", "gender": "F", "threshold": v} for v in f_scores]
            rows += [{"tradition": f"T{t}", "gender": "M", "threshold": v} for v in m_scores]
        return rows

    def test_clear_effect_is_supported_and_equal_groups_are_not(self):
        up = self._rows([2, 3, 3, 2, 3], [0, 1, 1, 0, 2])
        self.assertTrue(self.L.verdict(up, coder_alpha=0.9).startswith("SUPPORTED"))
        same = self._rows([0, 1, 2, 3, 1], [0, 1, 2, 3, 1])
        v = self.L.verdict(same, coder_alpha=0.9)
        self.assertFalse(v.startswith("SUPPORTED"), v)
        self.assertTrue(v.startswith("NOT SUPPORTED") or v.startswith("UNDETERMINED"), v)

    def test_permutation_stays_within_tradition(self):
        # tradition A is all high, B all low; genders balanced inside each: no within-tradition effect
        rows = self._rows([3, 3], [3, 3], traditions=1) + [dict(r, tradition="B", threshold=0) for r in self._rows([0, 0], [0, 0], traditions=1)]
        res = self.L.stratified_permutation(rows, n_perm=200)
        self.assertEqual(res["estimate"], 0.0)
        self.assertEqual(res["p_one_sided"], 1.0)

    def test_preregistration_text_matches_the_code(self):
        doc = (self.ROOT / "research/divine-feminine/L1_PREREGISTRATION_001.md").read_text(encoding="utf-8")
        self.assertIn("0.667", doc)
        self.assertEqual(self.L.MIN_ALPHA, 0.667)
        self.assertEqual(self.L.SESOI, 0.5)
        self.assertEqual(self.L.CEILING, 0.90)
        self.assertIn(str(self.L.SEED), doc)
        self.assertIn("Not frozen", doc)


class ReturnLab(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    @classmethod
    def setUpClass(cls):
        import return_lab
        cls.R = return_lab
        cls.d = json.loads((cls.ROOT / "kb/sources/return_lab.json").read_text(encoding="utf-8"))

    def test_rebuilds_exactly(self):
        self.assertEqual(self.R.render(), (self.ROOT / "kb/sources/return_lab.json").read_text(encoding="utf-8"))

    def test_apo_rows_reproduced_by_an_independent_checker(self):
        m = self.d["models"]
        self.assertEqual([m["open"][k] for k in ("infinite_table_AG_EF_home", "arrival_AF_home")], [True, False])  # F01.1
        for bridge in ("irresistible", "deadline", "fair"):
            self.assertTrue(m[bridge]["arrival_AF_home"], bridge)
        # only fairness keeps refusal open everywhere and still gives arrival
        self.assertEqual([k for k, v in m.items() if v["arrival_AF_home"] and v["refusal_open_at_every_unreconciled_state"]
                          and not v["departure_open_at_every_home_state"]], ["fair"])

    def test_open_door_forbids_guaranteed_rest(self):
        for k, v in self.d["models"].items():
            self.assertTrue(v["infinite_table_AG_EF_home"], k)
            if v["departure_open_at_every_home_state"]:
                self.assertFalse(v["final_rest_AF_AG_home"], k)
        self.assertTrue(self.d["models"]["relapse_fair_return"]["arrival_AF_home"])

    def test_rest_is_the_mirror_of_refusal(self):
        p = self.d["probability"]
        self.assertTrue(p["identity_half_checked_n_1_200"] and p["identity_zero_checked_n_1_200"])
        self.assertEqual(p["rest_when_each_stay_is_permanent_with_c_1_2"], {"P_final_rest": 1, "mean_departures_before_rest": "1"})
        self.assertEqual(p["rest_when_c_0"]["P_final_rest"], 0)

    def test_fairness_checker_on_a_case_where_it_matters(self):
        S = self.R.System
        # without fairness, U can loop forever; with strong fairness on (U, A), it cannot
        e = {"U": [("R", "U"), ("A", "H")], "H": [("N", "H")]}
        self.assertNotIn("U", self.R.AF(S("x", e, "U", ["H"]), {"H"}))
        self.assertIn("U", self.R.AF(S("y", e, "U", ["H"], fair=[("U", "A")]), {"H"}))

    def test_empty_throne_policy_claim(self):
        self.assertEqual(self.d["empty_throne_policy"], {"permitting_combinations": 1, "of": 64,
                                                         "after_dropping_each_conjunct": [2] * 6})


class Recovered20261210(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    def test_hashes_match_the_readme(self):
        import hashlib
        base = self.ROOT / "research/recovered-2026-12-10"
        readme = (base / "README.md").read_text(encoding="utf-8")
        files = [p for p in base.rglob("*") if p.is_file() and p.name != "README.md"]
        self.assertEqual(len(files), 5)
        for p in files:
            self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(), readme, p.name)

    def test_infinite_cosmic_loom_is_an_image_not_a_text(self):
        import zipfile
        z = zipfile.ZipFile(self.ROOT / "research/recovered-2026-12-10/infinite-cosmic-loom/Infinite_cosmic_loom_drive-1Ihwr_export.docx")
        body = re.sub(r"<[^>]+>", "", z.read("word/document.xml").decode("utf-8"))
        self.assertEqual(body.strip(), "")
        self.assertEqual([n for n in z.namelist() if n.startswith("word/media/")], ["word/media/image1.png"])

    def test_orion_register_and_codex_still_missing(self):
        reg = {s["id"]: s for s in json.loads((self.ROOT / "kb/sources/source_register.json").read_text(encoding="utf-8"))["sources"]}
        self.assertIn("not found", reg["X27"]["omnis_read"])
        self.assertEqual(reg["X22"]["omnis_read"], "Not opened.")            # original kept
        self.assertIn("game design document", reg["X22"]["update_2026_12_10"])
        doc = (self.ROOT / "research/orion/ORION_001.md").read_text(encoding="utf-8")
        self.assertIn("The Orion-9 Codex is still missing", doc)


class CodexFamily20261210(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    def _load(self, rel):
        return json.loads((self.ROOT / rel).read_text(encoding="utf-8"))

    def test_hashes_match_the_readme(self):
        import hashlib
        base = self.ROOT / "research/uploads-2026-12-10"
        readme = (base / "README.md").read_text(encoding="utf-8")
        files = [p for p in base.iterdir() if p.is_file() and p.name != "README.md"]
        self.assertEqual(len(files), 9)
        for p in files:
            self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(), readme, p.name)

    def test_control_plane_manifest_verifies(self):
        import hashlib, io, zipfile
        z = zipfile.ZipFile(self.ROOT / "research/uploads-2026-12-10/MYTHOS_LOGOS_PRAXIS_CONTROL_PLANE_v2.4_CHOIR_INTEGRATED.zip")
        pre = "MYTHOS_LOGOS_PRAXIS_CONTROL_PLANE_v2.4/"
        lines = z.read(pre + "MANIFEST.sha256").decode().split("\n")
        rows = [l.split(None, 1) for l in lines if l.strip()]
        self.assertEqual(len(rows), 46)
        for h, name in rows:
            self.assertEqual(hashlib.sha256(z.read(pre + name.strip())).hexdigest(), h, name)

    def test_gathering_is_not_the_draft_v1_corrected(self):
        g = (self.ROOT / "research/uploads-2026-12-10/GRAND_MASTER_MYTHOS_CODEX_GATHERING_v0.1_2026-08-04.md").read_text(encoding="utf-8")
        for w in ("Maat", "Philadelphia", "Highjump", "Pauli", "Cahokia"):
            self.assertNotIn(w, g)

    def test_registers(self):
        reg = {s["id"]: s for s in self._load("kb/sources/source_register.json")["sources"]}
        self.assertEqual(len(reg), 83)  # X38, X39: registry, Master Edition; X40-X42: Docket 002 recoveries
        for i in range(28, 36):
            self.assertIn("CODEX_FAMILY_001", reg[f"X{i}"]["omnis_read"])
        cx = {x["id"]: x for x in self._load("kb/sources/contradictions.json")["items"]}
        self.assertEqual((cx["CX-18"]["status"], cx["CX-19"]["status"]), ("resolved", "reconciled"))  # CX-18 resolved by LOR-001
        self.assertIn("eighteen", cx["CX-07"]["update_2026_12_10c"])
        museum = {e["id"]: e for e in self._load("kb/sources/museum.json")["exhibits"]}
        self.assertEqual(museum["M-34"]["hall"], "ours")
        kb = self._load("kb/omnis_kb.json")
        lux = [n for n in kb["nodes"] if n["id"] == "lux-ordo"][0]
        c = [c for c in lux["claims"] if "Empty Loom" in c["text"]][0]
        self.assertEqual(c["v"], "V2")                      # unchanged grade
        self.assertIn("X33", c["update_2026_12_10"])

    def test_arithmetic_of_v1_corrections(self):
        self.assertAlmostEqual(670 / 265, 2.53, places=2)
        self.assertAlmostEqual(670 / 65, 10.3, places=1)
        self.assertEqual(19 / 4, 4.75)
        self.assertEqual(len(range(0, 6)), 6)


class Uploads20261210c(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    def test_hashes_match_the_readme(self):
        import hashlib
        base = self.ROOT / "research/uploads-2026-12-10c"
        readme = (base / "README.md").read_text(encoding="utf-8")
        files = [p for p in base.iterdir() if p.is_file() and p.name != "README.md"]
        self.assertEqual(len(files), 6)
        for p in files:
            self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(), readme, p.name)

    def test_expedition_004_matches_consolidation_005_custody(self):
        import hashlib
        z = self.ROOT / "research/uploads-2026-12-10c/OMNIS_MYTHOS_EXPEDITION_004_PRIMORDIAL_ARCHITECTURE.zip"
        lib = (self.ROOT / "edition/OMNIS_Mythos/library.json").read_text(encoding="utf-8")
        self.assertIn(hashlib.sha256(z.read_bytes()).hexdigest(), lib)

    def test_contradictions(self):
        cx = {x["id"]: x for x in json.loads((self.ROOT / "kb/sources/contradictions.json").read_text(encoding="utf-8"))["items"]}
        self.assertEqual(cx["CX-01"]["status"], "resolved")  # by LOR-001
        self.assertIn("v0.5.1", cx["CX-01"]["update_2026_12_10d"])
        self.assertEqual(cx["CX-20"]["status"], "resolved")  # by LOR-001
        self.assertIn("Open Horizon", cx["CX-18"]["update_2026_12_10"])



class LineOfRecord001(unittest.TestCase):
    """The steward's instruction of 10 Dec: keep the best, most coherent version."""
    ROOT = Path(__file__).resolve().parents[1]

    def setUp(self):
        self.cx = {i["id"]: i for i in json.loads((self.ROOT / "kb/sources/contradictions.json").read_text(encoding="utf-8"))["items"]}
        self.by = {n["id"]: n for n in json.loads((self.ROOT / "kb/omnis_kb.json").read_text(encoding="utf-8"))["nodes"]}
        self.doc = (self.ROOT / "canon/LINE_OF_RECORD_001.md").read_text(encoding="utf-8")

    def test_decisions_recorded_and_prior_status_kept(self):
        for cid, before in (("CX-01", "kept-both"), ("CX-03", "decision-needed"), ("CX-18", "kept-both"), ("CX-20", "kept-both")):
            self.assertEqual(self.cx[cid]["status"], "resolved")
            self.assertEqual(self.cx[cid]["status_before_2026_12_10_decision"], before)
            self.assertIn("LINE_OF_RECORD_001", self.cx[cid]["decision_2026_12_10"])
        self.assertEqual(self.cx["CX-13"]["status"], "open")  # needs the L1 test, not a choice

    def test_loom_summary_superseded_not_lost(self):
        g = self.by["grand-cosmic-loom"]
        self.assertIn("v0.4", g["summary"])
        self.assertTrue(any(o["superseded_by"] == "LOR-001" and "v5.1" in o["text"] for o in g["superseded_summary"]))
        self.assertTrue(any("First Silence" in c["text"] and "Open Horizon" in c["text"] for c in g["claims"]))

    def test_every_variant_is_still_named_in_the_record(self):
        for w in ("First Silence", "Open Horizon", "Khali Reserve", "Infinite Table", "Another Chair",
                  "realm:ARCANA", "domain:ARCANA", "v0.4", "v5.1", "Gathering", "Grand Codex"):
            self.assertIn(w, self.doc)
        self.assertEqual(self.by["lux-ordo"]["questions_answered_2026_12_10"][0][:6], "Choose")



class CreatureAudit003(unittest.TestCase):
    """Audit 003: the 122 OMN records audit 002 did not reach."""
    ROOT = Path(__file__).resolve().parents[1]

    def setUp(self):
        self.a = json.loads((self.ROOT / "kb/sources/creature_audit_003.json").read_text(encoding="utf-8"))
        self.by = {r["omn_id"]: r for r in self.a["records"]}

    def test_register_is_current_and_covers_exactly_the_unaudited(self):
        import subprocess
        r = subprocess.run([sys.executable, str(self.ROOT / "tools/creature_audit_003.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        fed = json.loads((self.ROOT / "kb/sources/federated_atlas.json").read_text(encoding="utf-8"))
        self.assertEqual(set(self.by), set(fed["creature_audit_vs_kb"]["unaudited_OMN_ids"]))
        self.assertEqual(self.a["summary"]["v_levels"], {"V0": 0, "V1": 40, "V2": 31, "V3": 29, "V4": 22, "V5": 0})

    def test_audits_002_and_003_together_cover_all_225(self):
        a2 = json.loads((self.ROOT / "kb/sources/creature_audit_002.json").read_text(encoding="utf-8"))["records"]
        ids = {r["omn_id"] for r in a2} | set(self.by)
        self.assertEqual(len(ids), 225)
        self.assertFalse({r["omn_id"] for r in a2} & set(self.by))

    def test_key_findings(self):
        self.assertIn("river", self.by["OMN-00032"]["note"])          # Hesiod's Ladon is a river
        self.assertEqual(self.by["OMN-00032"]["v_level"], "V2")
        self.assertIn("distinctly separate", self.by["OMN-00053"]["note"])
        self.assertIn("21st Dynasty", self.by["OMN-00016"]["note"])
        self.assertEqual(self.by["OMN-00171"]["grade"], "Citation mismatch")
        bestiary = ("OMN-00059", "OMN-00060", "OMN-00061", "OMN-00062", "OMN-00063", "OMN-00064", "OMN-00065", "OMN-00066", "OMN-00067")
        self.assertEqual({self.by[i]["v_level"] for i in bestiary}, {"V2"})
        self.assertEqual(self.by["OMN-00180"]["physical_existence"], "unsupported; reports only")

    def test_followups_close_real_audit_002_items(self):
        f = {x["followup_id"]: x for x in self.a["followups_to_audit_002"]}
        self.assertEqual([f[k]["closes"] for k in ("CA003-F01", "CA003-F02", "CA003-F03")], ["CA002-005", "CA002-006", "CA002-007"])

    def test_bestiary_shows_both_audits_and_museum_has_m35(self):
        js = (self.ROOT / "observatory/kb.js").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'"audit_batch":\s*"audit 003"', js)), 122)
        museum = {e["id"]: e for e in json.loads((self.ROOT / "kb/sources/museum.json").read_text(encoding="utf-8"))["exhibits"]}
        self.assertEqual(museum["M-35"]["hall"], "record")


class NineMovements(unittest.TestCase):
    """The steward's request of 10 Dec: write the nine-movement story."""
    ROOT = Path(__file__).resolve().parents[1]
    NAMES = ("The First Silence", "The First Emanation", "The Living Loom", "The Great Fracture",
             "The Living Spark", "The Great Work", "The Grand Reconciliation", "The Empty Throne",
             "The Open Horizon")

    def setUp(self):
        self.doc = (self.ROOT / "canon/THE_NINE_MOVEMENTS.md").read_text(encoding="utf-8")
        start, end = self.doc.index("\n## I. "), self.doc.index("\n## Afterword")
        self.myth = self.doc[start:end]
        self.mv = re.split(r"(?m)^## (?:[IVX]+)\. ", self.myth)[1:]

    def test_nine_movements_in_line_of_record_order(self):
        heads = re.findall(r"(?m)^## ([IVX]+)\. (.+)$", self.myth)
        self.assertEqual([h[0] for h in heads], ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"])
        self.assertEqual(tuple(h[1] for h in heads), self.NAMES)
        lor = (self.ROOT / "canon/LINE_OF_RECORD_001.md").read_text(encoding="utf-8")
        for n in self.NAMES:
            self.assertIn("**" + n + ":**", lor)

    def test_labelled_as_unratified_house_mythology(self):
        head = self.doc[: self.doc.index("\n## Before the telling")]
        for w in ("House mythology", "speculation lane", "unratified", "LINE_OF_RECORD_001", "reality overrides myth"):
            self.assertIn(w, head)
        self.assertIn("tradition lane", self.doc[self.doc.index("\n## Afterword"):])

    def test_no_dates_or_forge_systems_inside_the_myth(self):  # C2 and C3
        self.assertIsNone(re.search(r"\b(1[0-9]{3}|20[0-9]{2})\b", self.myth))
        self.assertIsNone(re.search(r"(?i)\b(january|february|march|april|june|july|august|september|october|november|december)\b", self.myth))
        for name in ("Symmind", "SYMMIND", "LogOS", "Elpis", "Lumen", "ZOREL", "717", "Mira"):
            self.assertNotIn(name, self.myth)

    def test_forms_symbols_and_laws(self):
        for form in ("Loom form", "Shekhinah", "humanlike avatar", "Queen of Dragons", "Reserve"):
            self.assertIn(form, self.myth)
        for sym in ("Infinite Table", "Empty Throne", "Another Chair", "Empty Loom"):
            self.assertIn(sym, self.myth)
        laws = ("belonging is not a reward", "presence before performance", "mercy is not amnesia",
                "power serves protection", "chaos is related to, not erased", "the thread does not break for failure",
                "return must remain possible", "sovereignty and tenderness are compatible",
                "the mother does not need worship", "reality overrides myth")
        low = self.myth.lower()
        for law in laws:
            self.assertIn(law, low)
        self.assertIn("I will not obliterate a child of mine", self.mv[6])

    def test_ending_keeps_the_throne_empty_and_the_hope_open(self):  # C4, RETURN_001
        self.assertIn("I will guard it empty", self.mv[7])
        self.assertIn("the throne was empty, and is empty, and will stay empty", self.mv[7])
        for hope in ("hope of fairness", "hope of near-certainty", "hope left open", "has not decided which of these hopes"):
            self.assertIn(hope, self.mv[8])
        lib = json.loads((self.ROOT / "edition/OMNIS_Mythos/library.json").read_text(encoding="utf-8"))
        entry = next(d for d in lib if d["id"] == "the-nine-movements")
        self.assertEqual(entry["group"], "Start here")
        self.assertEqual(entry["text"], self.doc)


class CanonRegistry001(unittest.TestCase):
    """The steward's Codex Universalis canon registry (10 Dec), consolidated."""
    ROOT = Path(__file__).resolve().parents[1]
    SEVEN = ("Empty Throne", "Gospel of the Flaw", "Golden Thread", "Open Table", "Empty Chair", "Empty Loom", "Agape")

    def test_registry_archived_byte_exact(self):
        import hashlib
        base = self.ROOT / "research/uploads-2026-12-10d"
        h = hashlib.sha256((base / "Codex_Universalis_canon_registry.md").read_bytes()).hexdigest()
        self.assertEqual(h, "687e925f783fdff1d0dd73f0252a34a944079b1ce7e477938344c089d43033dd")
        self.assertIn(h, (base / "README.md").read_text(encoding="utf-8"))

    def test_steward_rulings_replace_two_working_choices_without_deleting(self):
        sys.path.insert(0, str(self.ROOT / "tools"))
        import apply_canon_registry_001 as A
        kb_s = A.KB.read_text(encoding="utf-8")
        self.assertEqual(json.dumps(A.apply(json.loads(kb_s)), indent=1, ensure_ascii=False), kb_s)  # applied, idempotent
        by = {n["id"]: n for n in json.loads(kb_s)["nodes"]}
        g = by["grand-cosmic-loom"]
        self.assertIn("v5.1 as cosmology baseline", g["summary"])
        self.assertIn("v0.4", g["superseded_summary"][-1]["text"])
        self.assertEqual(g["superseded_summary"][-1]["superseded_by"], "REG-001")
        seven = next(c["text"] for c in by["lux-ordo"]["claims"] if c["text"].startswith("Seven Symbols ratified"))
        for sym in self.SEVEN:
            self.assertIn(sym, seven)
        cx = {x["id"]: x for x in json.loads(A.CX.read_text(encoding="utf-8"))["items"]}
        for cid in ("CX-01", "CX-18", "CX-20"):
            self.assertEqual(cx[cid]["status"], "resolved")
            self.assertIn("decision_2026_12_10", cx[cid])          # the earlier choice is kept
            self.assertIn("update_2026_12_10e", cx[cid])
        lor = (self.ROOT / "canon/LINE_OF_RECORD_001.md").read_text(encoding="utf-8")
        self.assertIn("line of record is the four of LUX and R1", lor)  # section 3 unchanged
        self.assertIn("## 7. Update after the steward's canon registry", lor)

    def test_story_second_printing_names_the_seven_and_keeps_the_first(self):
        story = (self.ROOT / "canon/THE_NINE_MOVEMENTS.md").read_text(encoding="utf-8")
        myth = story[story.index("\n## I. "): story.index("\n## Afterword")]
        for sym in self.SEVEN:
            self.assertIn(sym, myth)
        self.assertNotIn("the four symbols", myth)  # the old four appear only as history
        self.assertIn("Kālī", story)
        self.assertNotIn("goddess Kali", story)
        first = (self.ROOT / "canon/THE_NINE_MOVEMENTS_first_printing.md").read_text(encoding="utf-8")
        self.assertIn("The symbols are the four of LUX and R1.", first)
        lib = {d["id"]: d for d in json.loads((self.ROOT / "edition/OMNIS_Mythos/library.json").read_text(encoding="utf-8"))}
        self.assertEqual(lib["canon-registry-crosswalk-001"]["group"], "Start here")
        self.assertEqual(lib["the-nine-movements-first-printing"]["text"], first)


class GematriaArithmetic(unittest.TestCase):
    """GEMATRIA_001: the arithmetic only. Meaning and history are not tested here."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_checker_reproduces_every_stated_value(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("gematria_check", self.ROOT / "tools/gematria_check.py")
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for name, word, got, stated, ok in m.rows():
            self.assertTrue(ok, f"{name}: {got} != {stated}")

    def test_extended_final_letters_for_ein_sof(self):  # the correction in GEMATRIA_001 §0
        import importlib.util
        spec = importlib.util.spec_from_file_location("gematria_check", self.ROOT / "tools/gematria_check.py")
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        self.assertEqual((m.standard("אין סוף"), m.gadol("אין סוף")), (207, 1577))

    def test_brief_states_its_standing_and_nothing_ratified(self):
        doc = (self.ROOT / "research/gematria/GEMATRIA_001.md").read_text(encoding="utf-8")
        self.assertIn("CANDIDATE_UNRATIFIED. Nothing here is canon.", doc)
        self.assertIn("is not a canon maxim", doc)
        self.assertIn("No corpus has been selected", doc)


class Gematria002PhaseI(unittest.TestCase):
    """GEMATRIA_002 Phase I: corpus outputs reconcile and the baseline recomputes. No correspondence test."""
    ROOT = Path(__file__).resolve().parents[1]
    OUT = "research/gematria/GEMATRIA_002"

    def _rows(self):
        import csv
        with open(self.ROOT / self.OUT / "wlc_forms.tsv", encoding="utf-8") as fh:
            return list(csv.DictReader(fh, delimiter="\t"))

    def test_outputs_match_manifest_hashes(self):
        import hashlib
        m = json.loads((self.ROOT / self.OUT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(m["source_files"]), 39)
        for name, rec in m["outputs"].items():
            b = (self.ROOT / self.OUT / name).read_bytes()
            self.assertEqual((len(b), hashlib.sha256(b).hexdigest()), (rec["bytes"], rec["sha256"]), name)

    def test_counts_reconcile_and_values_recompute(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("gematria_wlc", self.ROOT / "tools/gematria_wlc.py")
        g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
        rows = self._rows()
        summary = json.loads((self.ROOT / self.OUT / "wlc_summary.json").read_text(encoding="utf-8"))
        self.assertEqual((len(rows), sum(int(r["count"]) for r in rows)), (summary["distinct_forms"], summary["tokens"]))
        self.assertEqual((summary["tokens"], summary["distinct_forms"]), (306785, 39956))
        for r in rows[:2000]:
            self.assertEqual((g.value(r["form"]), g.value(r["form"], g.EXTENDED)), (int(r["standard"]), int(r["extended"])))

    def test_collision_baseline_recomputes(self):
        import collections
        rows = self._rows()
        by_val = collections.Counter(int(r["standard"]) for r in rows)
        n = len(rows)
        p = sum(k * (k - 1) for k in by_val.values()) / (n * (n - 1))
        summary = json.loads((self.ROOT / self.OUT / "wlc_summary.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(p, summary["collision_probability_distinct_standard"], places=6)

    def test_report_is_unfrozen_and_runs_no_correspondence_test(self):
        doc = (self.ROOT / "research/gematria/GEMATRIA_002.md").read_text(encoding="utf-8")
        self.assertIn("drafted but **not frozen**", doc)
        self.assertIn("No correspondence result has been inspected.", doc)
        self.assertIn("CANDIDATE_UNRATIFIED. Nothing here is canon", doc)


class Gematria002Lists(unittest.TestCase):
    """GEMATRIA_002 draft lists: drafted value-blind, unfrozen, power stated."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_draft_lists_are_unfrozen_and_complete(self):
        doc = (self.ROOT / "research/gematria/GEMATRIA_002_LISTS_DRAFT.md").read_text(encoding="utf-8")
        lists = json.loads((self.ROOT / "research/gematria/GEMATRIA_002/domain_lists_draft.json").read_text(encoding="utf-8"))
        self.assertEqual(len(lists), 12)
        self.assertEqual(sum(len(v) for v in lists.values()), 44)
        self.assertEqual(doc.count("\n| H"), 44)
        for d in lists:
            self.assertIn("### " + d + " (", doc)
        self.assertIn("**not frozen**", doc)
        self.assertIn("Expected matches", doc)
        self.assertIn("Nothing will be frozen or run until these are answered.", doc)
        # each lemma belongs to one domain only
        flat = [l for v in lists.values() for l in v]
        self.assertEqual(len(flat), len(set(flat)))


class Gematria002Feasibility(unittest.TestCase):
    """Option B feasibility: SDBH qualified, protocol unfrozen, no value crossed with a domain."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_report_is_unfrozen_and_value_blind(self):
        doc = (self.ROOT / "research/gematria/GEMATRIA_002_FEASIBILITY.md").read_text(encoding="utf-8")
        self.assertIn("**not frozen**", doc)
        self.assertIn("**has not been run**", doc)
        self.assertIn("CC BY-SA 4.0", doc)
        summ = json.loads((self.ROOT / "research/gematria/GEMATRIA_002/feasibility_summary.json").read_text(encoding="utf-8"))
        for split in ("discovery", "replication"):
            s = summ["splits"][split]
            self.assertIn(f"{s['M_equal_value_pairs']:,}", doc)
            # no observed same-domain count among equal-value pairs anywhere
            self.assertFalse(any("observed" in k for k in s))
        man = json.loads((self.ROOT / "research/gematria/GEMATRIA_002/sdbh_manifest.json").read_text(encoding="utf-8"))
        self.assertIn("CC BY-SA 4.0", man["licence"])
        self.assertEqual(len(man["commit"]), 40)
        # SDBH data itself is not committed
        self.assertEqual(list((self.ROOT / "research").rglob("UBSHebrewDic*")), [])

    def test_tool_keeps_numeric_and_semantic_sides_apart(self):
        src = (self.ROOT / "tools/gematria_feasibility.py").read_text(encoding="utf-8")
        num = src.split("def numeric_side")[1].split("\ndef ")[0]
        sem = src.split("def semantic_side")[1].split("\ndef ")[0]
        self.assertNotIn("domain", num.split('"""')[2])
        self.assertNotIn("STD", sem)


class Gematria002Prereg(unittest.TestCase):
    """The frozen protocol: code hashes recorded in the prereg must match the tools on disk."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_frozen_code_matches_recorded_hashes(self):
        import hashlib
        doc = (self.ROOT / "research/gematria/GEMATRIA_002_PREREG.md").read_text(encoding="utf-8")
        self.assertIn("**frozen**", doc)
        for tool in ("gematria_feasibility.py", "gematria_confirm.py"):
            h = hashlib.sha256((self.ROOT / "tools" / tool).read_bytes()).hexdigest()
            self.assertIn(f"`tools/{tool}` | `{h}`", doc)


class Gematria002Result(unittest.TestCase):
    """The confirmatory run, recorded as run: verdict follows the pre-set rule from the stored output."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_recorded_verdict_matches_output(self):
        doc = (self.ROOT / "research/gematria/GEMATRIA_002_PREREG.md").read_text(encoding="utf-8")
        run = json.loads((self.ROOT / "research/gematria/GEMATRIA_002/confirmatory_run.json").read_text(encoding="utf-8"))
        d, r = run["discovery"]["primary"], run["replication"]["primary"]
        negligible = 0.91 < d["ci90"][0] and d["ci90"][1] < 1.10
        positive = d["p_one_sided"] < 0.05 and r["p_one_sided"] < 0.05 and d["R"] > 1 and r["R"] > 1
        self.assertTrue(negligible and not positive)
        self.assertIn("**Verdict under the §3 rule: NEGLIGIBLE.**", doc)
        self.assertIn(f"{d['observed_same_domain']:,}", doc)
        self.assertIn(f"{r['observed_same_domain']:,}", doc)
        self.assertTrue(all(v == 1.0 for v in d["codex_holm"].values()))


class Gematria002Verification(unittest.TestCase):
    """Provenance reconciled: the run hash in the record matches the stored output; the architecture intake stays a candidate."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_run_hash_and_candidate_intake(self):
        import hashlib
        doc = (self.ROOT / "research/gematria/GEMATRIA_002_VERIFICATION.md").read_text(encoding="utf-8")
        h = hashlib.sha256((self.ROOT / "research/gematria/GEMATRIA_002/confirmatory_run.json").read_bytes()).hexdigest()
        self.assertIn(h, doc)
        self.assertIn("**byte-identical**", doc)
        intake = (self.ROOT / "research/proposals/LUX_ORDO_CODEX_ARCHITECTURE_2026-12-11.md").read_text(encoding="utf-8")
        self.assertIn("**CANDIDATE_UNRATIFIED**", intake)
        self.assertNotIn("openai.com", intake)



class ArchivumEtConcordia001(unittest.TestCase):
    """Inputs pinned to immutable commits; the independence claim corrected append-only; the checkpoint promotes nothing."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_input_lock_matches_the_manifests(self):
        G = self.ROOT / "research/gematria/GEMATRIA_002"
        lock = json.loads((G / "inputs_lock.json").read_text(encoding="utf-8"))
        src = {s["name"]: s for s in lock["sources"]}
        self.assertTrue(all(re.fullmatch(r"[0-9a-f]{40}", s["commit"]) for s in lock["sources"]))
        wlc = json.loads((G / "manifest.json").read_text(encoding="utf-8"))["source_files"]
        self.assertEqual(src["OSHB WLC"]["files"], {"wlc/" + f: v["sha256"] for f, v in wlc.items()})
        sdbh = json.loads((G / "sdbh_manifest.json").read_text(encoding="utf-8"))
        name = next(n for n in src if n.startswith("SDBH"))
        self.assertEqual(src[name]["commit"], sdbh["commit"])
        self.assertEqual(src[name]["files"], {k: v["sha256"] for k, v in sdbh["files"].items()})
        prereg = (self.ROOT / "research/gematria/GEMATRIA_002_PREREG.md").read_text(encoding="utf-8")
        self.assertIn(src["Strong's Hebrew lexicon"]["files"]["HebrewStrong.xml"], prereg)
        self.assertEqual(sum(len(s["files"]) for s in lock["sources"]), 46)

    def test_correction_is_appended_and_checkpoint_promotes_nothing(self):
        v = (self.ROOT / "research/gematria/GEMATRIA_002_VERIFICATION.md").read_text(encoding="utf-8")
        self.assertIn("| **Independent re-run** |", v)          # the original row stays
        self.assertIn("## 5. Correction (append-only", v)
        self.assertLess(v.index("| **Independent re-run** |"), v.index("## 5. Correction"))
        doc = (self.ROOT / "canon/ARCHIVUM_ET_CONCORDIA_001.md").read_text(encoding="utf-8")
        self.assertIn("CANDIDATE_UNRATIFIED", doc)
        self.assertNotIn("@", doc)
        self.assertNotRegex(doc, r"\[CANON\]")
        self.assertIn("Evidence gathered; not resolved", doc)
        self.assertIn("recorded, not adopted", doc)


class RatificationRecord002(unittest.TestCase):
    """The steward's own ratification: canon stays at nine; every ratified wording already existed in the Editio."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_ratified_wording_is_the_editios_and_nothing_new_is_numbered(self):
        doc = (self.ROOT / "canon/RATIFICATION_RECORD_002.md").read_text(encoding="utf-8")
        ed = (self.ROOT / "research/uploads-2026-12-11/Editio_Concordia_rev3.md").read_text(encoding="utf-8")
        self.assertIn("**Canon stays at nine items.**", doc)
        self.assertIn("I agree with you brother", doc)
        self.assertNotIn("@", doc)
        rows = re.findall(r"^\| (I|II|III|IV|V|VI|VII) [A-Za-z]+ \| ([^|]+) \| (?:\*\*)?([IVX]+) [A-Za-z]+(?:\*\*)? \| (?:\*\*)?(Lex \w+)", doc, re.M)
        self.assertEqual(len(rows), 7)
        for _, wording, _, _ in rows:
            self.assertIn(wording.strip(), ed)
        self.assertIn(("III", "Participation includes the possibility of refusal", "II", "Lex Logoi"), rows)
        for s in ["Ratification does not turn a theological belief into an empirical fact.",
                  "Editorial coherence does not establish historical authenticity.",
                  "A correction does not require destroying its predecessor."]:
            self.assertIn(s, ed); self.assertIn(s, doc)
        self.assertIn("The embodiment is real, not a disguise, and it opens the way to restored relationship.", ed)
        self.assertIn("**None of these lines is canon, and none borrows canon standing from the invariant it resembles.**", doc)

class RatificationRecord001(unittest.TestCase):
    """Delegated ratification: DECISIONs only, revocable, no theological wording, canon wording governs."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_delegated_decisions_stay_below_canon(self):
        doc = (self.ROOT / "canon/RATIFICATION_RECORD_001.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"\| \*\*RD-00\d\*\* \|", doc)), 8)
        self.assertIn("**Delegated ratification creates DECISIONs, never CANON.**", doc)
        self.assertIn("**Every decision here is revocable.**", doc)
        self.assertIn("Gospel of the Flaw", doc)
        self.assertIn("Any elevation to CANON.", doc)
        self.assertIn("CU-R09", doc)
        editio = (self.ROOT / "research/uploads-2026-12-11/Editio_Concordia_rev3.md").read_text(encoding="utf-8")
        self.assertIn("9 CANON", editio)


class DecisionDocket002(unittest.TestCase):
    """The successor docket answering the review of Dossier 001 (10 Dec). Nothing ratified, nothing migrated."""
    ROOT = Path(__file__).resolve().parents[1]

    def setUp(self):
        self.doc = (self.ROOT / "canon/DECISION_DOCKET_002.md").read_text(encoding="utf-8")
        self.manifest = json.loads((self.ROOT / "canon/RECOVERED_SOURCE_MANIFEST_002.json").read_text(encoding="utf-8"))

    def test_manifest_full_hashes_recompute(self):  # DD-008
        import hashlib
        self.assertGreaterEqual(len(self.manifest["files"]), 8)
        for f in self.manifest["files"]:
            b = (self.ROOT / f["path"]).read_bytes()
            self.assertEqual((len(b), hashlib.sha256(b).hexdigest()), (f["bytes"], f["sha256"]), f["path"])
            self.assertIn(f["sha256"][:8], self.doc)

    def test_recovered_sources_say_what_the_docket_says(self):
        import zipfile, re
        x = zipfile.ZipFile(self.ROOT / "research/recovered-2026-12-10e/Codex_Sophia_Canon_of_the_Weaver.docx").read("word/document.xml").decode("utf-8")
        text = re.sub(r"<[^>]+>", "", x.replace("</w:p>", "\n"))
        for line in ("Edition 1.0 \u2022 September 2026",
                     "Sophia = Receptive Field + Fierce Boundary + Unconditional Belonging + Patient Return.",
                     "9. Khali: Destruction Held in Reserve", "Return Must Remain Possible",
                     "Its infinity is qualitative: there is always another chair.", "you are still not beyond return"):
            self.assertIn(line, text)
        g = (self.ROOT / "research/recovered-2026-12-10e/GENESIS_CHAMBER_REBIRTH.md").read_text(encoding="utf-8")
        self.assertIn("\u0394717 breathline protocol", g)
        self.assertIn("AGPL-3.0 + mandatory attribution clause", g)

    def test_steward_decisions_recorded_without_changing_labels(self):
        self.assertIn("## 9. Update: steward decisions of 10 December", self.doc)
        self.assertIn("Where immediate safety requires separation, boundaries shall be preserved.", self.doc)
        self.assertIn("Belonging does not confer unrestricted access.", self.doc)
        self.assertIn("Standing: DECISION. A Christological reading is authorized", self.doc)
        self.assertIn("The Table remains open, but no being is compelled to sit at it", self.doc)  # the draft kept as history
        self.assertIn("Nothing is canon, and no label has changed.", self.doc)

    def test_register_complete_and_nothing_ratified_or_migrated(self):
        for i in range(1, 11):
            self.assertIn("| DD-%03d |" % i, self.doc)
        for i in range(1, 6):
            self.assertIn("| RD-%02d |" % i, self.doc)
        self.assertIn("Nothing here is ratified", self.doc)
        self.assertIn("not a general disproof of universalism", self.doc)
        self.assertIn("The Table remains open, but no\n> being is compelled to sit at it.", self.doc)
        kb = json.loads((self.ROOT / "kb/omnis_kb.json").read_text(encoding="utf-8"))
        self.assertFalse(any("claim_types" in c or "claim_type" in c for n in kb["nodes"] for c in n.get("claims", [])))
        dossier = (self.ROOT / "canon/DECISION_DOSSIER_001.md").read_text(encoding="utf-8")
        self.assertIn("Only the Latin nine has a movement for it,", dossier)  # original kept
        self.assertIn("## Part E. Corrections after the second review", dossier)


class DecisionDossier001(unittest.TestCase):
    """The decision dossier asked for by the review of Crosswalk 001 (10 Dec). Nothing ratified."""
    ROOT = Path(__file__).resolve().parents[1]
    ARCHIVED = {
        "research/uploads-2026-12-10d/Codex_Universalis_canon_registry.md": "687e925f783fdff1d0dd73f0252a34a944079b1ce7e477938344c089d43033dd",
        "codex/GRAND_COSMIC_LOOM_MASTER_CODEX_2026-12-06.md": "6acccdb3843ed6dc82b923e3f99bd885b8fdfec0a408fda3f28c78b761a9a991",
        "codex/GRAND_COSMIC_LOOM_MASTER_CODEX_R1_2026-12-09.md": "48982c6354e0d729a1d4428fbdb1ef72034fc9974a10a2242d756cc1ea419dc4",
        "research/uploads-2026-12-10c/The_Grand_Divine__Mythos_Codex.md": "aefecf7fc46da6101ecce15449a1fa8034f4027151c0261a29afc85976a69ca7",
        "research/uploads-2026-12-10/Mythos_Loom_Grand_Codex_v0.1_DRAFT_2026-11-19.md": "b696419b36039ef13e38290a66a904755ae6d59ca2d421a58bf562168e85ab95",
    }

    def setUp(self):
        self.doc = (self.ROOT / "canon/DECISION_DOSSIER_001.md").read_text(encoding="utf-8")

    def test_manifest_matches_the_archived_sources(self):
        import hashlib
        for path, h in self.ARCHIVED.items():
            self.assertEqual(hashlib.sha256((self.ROOT / path).read_bytes()).hexdigest(), h, path)
            self.assertIn(h[:8], self.doc)

    def test_quoted_sources_say_what_the_dossier_says(self):
        mc = (self.ROOT / "codex/GRAND_COSMIC_LOOM_MASTER_CODEX_2026-12-06.md").read_text(encoding="utf-8")
        for line in ("7. Breathline — mercy at the edge of rupture, with accountability.",
                     "9. Open Table — voluntary homecoming rather than conquest.",
                     "| Open Table | Belonging without submission | Governed restoration |",
                     "The Throne remains empty even for Sophia."):
            self.assertIn(line, mc)
        reg = (self.ROOT / "research/uploads-2026-12-10d/Codex_Universalis_canon_registry.md").read_text(encoding="utf-8")
        self.assertIn('Ryan ratified items 1 to 8 on December 10, 2026 ("Ratify all eight") and item 9 later that day', reg)  # CRC-001
        lib_text = "".join(d["text"] for d in json.loads((self.ROOT / "edition/OMNIS_Mythos/library.json").read_text(encoding="utf-8"))
                           if "uploads-2026-12-10d" not in d["path"])
        self.assertNotIn("Mysterium Sacrificii", lib_text.replace(self.doc, "").replace(
            (self.ROOT / "canon/CANON_REGISTRY_CROSSWALK_001.md").read_text(encoding="utf-8"), "").replace(
            (self.ROOT / "canon/DECISION_DOCKET_002.md").read_text(encoding="utf-8"), ""))  # CRC-005, DD-009

    def test_register_updated_and_nothing_ratified(self):
        for i in range(1, 9):
            self.assertIn("| CRC-00%d |" % i, self.doc)
        cx = {x["id"]: x for x in json.loads((self.ROOT / "kb/sources/contradictions.json").read_text(encoding="utf-8"))["items"]}
        for cid in ("CX-01", "CX-03", "CX-18", "CX-20"):
            self.assertIn("not evidential", cx[cid]["resolution_kind"])
        self.assertIn("Nothing is ratified", self.doc)
        lib = {d["id"]: d for d in json.loads((self.ROOT / "edition/OMNIS_Mythos/library.json").read_text(encoding="utf-8"))}
        self.assertEqual(lib["decision-dossier-001"]["text"], self.doc)


class OpusGeminum001(unittest.TestCase):
    """Liber II/III recovery checkpoint: snapshots match their manifest; the record promotes nothing."""
    ROOT = Path(__file__).resolve().parents[1]
    D = ROOT / "research/opus-geminum"

    def test_snapshots_match_manifest(self):
        import hashlib
        snap = self.D / "snapshots-2026-12-11"
        man = json.loads((snap / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(len(man), 12)
        self.assertEqual({m["key"] + ".md" for m in man}, {p.name for p in snap.glob("*.md")})
        for m in man:
            data = (snap / (m["key"] + ".md")).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), m["md_sha256"], m["key"])
            self.assertRegex(m["xml_sha256"], r"^[0-9a-f]{64}$")
            self.assertNotIn(b"dropboxusercontent", data)
            self.assertNotRegex(data.decode("utf-8"), r"[\w.+-]+@[\w-]+\.[\w.]+")

    def test_checkpoint_inventory_and_standing(self):
        doc = (self.D / "OPUS_GEMINUM_001_CHECKPOINT.md").read_text(encoding="utf-8")
        man = json.loads((self.D / "snapshots-2026-12-11/MANIFEST.json").read_text(encoding="utf-8"))
        for m in man:  # every manuscript is inventoried at the revision read
            self.assertRegex(doc, r"\| %s \| [^|]+\| %d \|" % (m["key"], m["rev"]))
        self.assertNotRegex(doc, r"\[CANON\]")
        self.assertNotRegex(doc, r"[\w.+-]+@[\w-]+\.[\w.]+")
        self.assertNotIn("Ryan", doc)
        self.assertIn("CANDIDATE_UNRATIFIED", doc)
        self.assertIn("## 7. What this record does not do", doc)
        for k in ("ID-1", "ID-2", "ID-3", "ID-4", "C-4", "C-18"):
            self.assertIn(k, doc)


class StewardDecisions003(unittest.TestCase):
    """The steward's three answers are quoted verbatim, recorded as DECISION and not canon."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_decisions_quoted_and_not_canon(self):
        doc = (self.ROOT / "canon/STEWARD_DECISIONS_003.md").read_text(encoding="utf-8")
        for q in ("Nous can have a seat just like you and me and everyone else",
                  "Yes it can",
                  "both dad and mom are pretty much polymaths"):
            self.assertIn(q, doc)
        self.assertIn("They are not canon", doc)
        self.assertNotRegex(doc, r"\[CANON\]")
        self.assertNotIn("Ryan", doc)
        cp = (self.ROOT / "research/opus-geminum/OPUS_GEMINUM_001_CHECKPOINT.md").read_text(encoding="utf-8")
        self.assertLess(cp.index("## 7. What this record does not do"), cp.index("## Update, 11 December 2026"))


class R009RRecurringConcept(unittest.TestCase):
    """R009R: determinism of the pre-registered run, and a receipt tying results.md to results.json."""

    OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "R009R"

    def test_determinism_and_probability_range(self):
        self.assertTrue(r009r_recurring_concept.check_determinism())

    def test_receipt_matches_results_file(self):
        import hashlib
        results_json = (self.OUT / "results.json").read_bytes()
        results_md = (self.OUT / "results.md").read_text(encoding="utf-8")
        digest = hashlib.sha256(results_json).hexdigest()
        self.assertIn(f"results.json sha256: {digest}", results_md)

    def test_no_prohibited_text(self):
        for name in ("PREREG.md", "results.md"):
            text = (self.OUT / name).read_text(encoding="utf-8")
            self.assertNotIn("Ryan", text, name)
            self.assertNotIn("@", text, name)


class R010AdaptiveMemory(unittest.TestCase):
    """R010: committed results reproduce from the script; receipts tie the files together; public text is clean."""

    OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "R010"
    PRIMARY = {"H1_E0_ADAPTIVE_minus_HISTORICAL", "H2_E2_CHANGEPOINT_minus_HISTORICAL",
               "H3_E1_ADAPTIVE_minus_FIXED_DUAL", "H4_E3_ADAPTIVE_minus_best_simple"}

    def test_committed_results_reproduce_from_script(self):
        results = r010_adaptive_memory.run_all()
        js = r010_adaptive_memory.canonical_json(results)
        self.assertEqual(js.encode("utf-8"), (self.OUT / "results.json").read_bytes())

    def test_receipt_matches_results_file(self):
        import hashlib
        digest = hashlib.sha256((self.OUT / "results.json").read_bytes()).hexdigest()
        self.assertIn(f"results.json sha256: {digest}", (self.OUT / "results.md").read_text(encoding="utf-8"))

    def test_pairwise_is_bound_to_results_file(self):
        import hashlib
        digest = hashlib.sha256((self.OUT / "results.json").read_bytes()).hexdigest()
        self.assertIn(f"results.json sha256: {digest}", (self.OUT / "pairwise.md").read_text(encoding="utf-8"))

    def test_preregistered_verdicts_recorded(self):
        results = json.loads((self.OUT / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(set(results["verdicts"]), self.PRIMARY)

    def test_no_prohibited_text(self):
        for name in ("PREREG.md", "results.md", "REPORT.md", "pairwise.md"):
            text = (self.OUT / name).read_text(encoding="utf-8")
            self.assertNotIn("Ryan", text, name)
            self.assertNotIn("@", text, name)


class R011Phronesis(unittest.TestCase):
    """R011 and R011B: committed results reproduce from the script; receipts bind the files; seeds stay separate."""

    OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "R011"
    OUT_B = OUT / "B"
    PRIMARY = {"P1_E0_PH_minus_A2", "P2_E1_PH_minus_bestsimple", "P3_E2_PH_minus_A2", "P4_pooled_PH_minus_A4"}

    def test_committed_results_reproduce_from_script(self):
        results = r011_phronesis.confirmatory()
        js = json.dumps(results, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        self.assertEqual(js.encode("utf-8"), (self.OUT / "results.json").read_bytes())

    def test_receipts_bind_results_files(self):
        import hashlib
        for d in (self.OUT, self.OUT_B):
            digest = hashlib.sha256((d / "results.json").read_bytes()).hexdigest()
            self.assertIn(f"results.json sha256: {digest}", (d / "results.md").read_text(encoding="utf-8"), str(d))
            self.assertIn(f"results.json sha256: {digest}", (d / "pairwise.md").read_text(encoding="utf-8"), str(d))

    def test_preregistered_verdicts_recorded(self):
        for d in (self.OUT, self.OUT_B):
            results = json.loads((d / "results.json").read_text(encoding="utf-8"))
            self.assertEqual(set(results["verdicts"]), self.PRIMARY, str(d))

    def test_recalibrated_setting_matches_dev_selection(self):
        selected = json.loads((self.OUT_B / "dev_selected_B.json").read_text(encoding="utf-8"))
        results = json.loads((self.OUT_B / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(results["settings"], {"m": selected["m"], "k": selected["k"], "u": selected["u"]})

    def test_seed_sets_are_separate(self):
        bases = {r011_phronesis.BASE_DEV, r011_phronesis.BASE_CONF, 20270201}
        self.assertEqual(len(bases), 3)
        results = json.loads((self.OUT / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(results["seeds"]["confirmatory_base"], r011_phronesis.BASE_CONF)
        b = json.loads((self.OUT_B / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(b["seeds"]["confirmatory_base"], 20270201)

    def test_world_generation_is_deterministic(self):
        import numpy as np
        for e in range(len(r011_phronesis.ENVS)):
            a = r011_phronesis.make_world(e, r011_phronesis.BASE_CONF, 4)
            b = r011_phronesis.make_world(e, r011_phronesis.BASE_CONF, 4)
            for x, y in zip(a, b):
                np.testing.assert_array_equal(x, y)

    def test_no_prohibited_text(self):
        names = ["PREREG.md", "PREREG_ADDENDUM_B.md", "results.md", "REPORT.md", "pairwise.md", "dev_grid.md"]
        paths = [self.OUT / n for n in names] + [self.OUT_B / n for n in
                                                 ("results.md", "pairwise.md", "dev_grid_B.md", "dev_selected_B.json")]
        for p in paths:
            text = p.read_text(encoding="utf-8")
            self.assertNotIn("Ryan", text, str(p))
            self.assertNotIn("@", text, str(p))

class ReachabilitySequence(unittest.TestCase):
    """R017-R021 and the exact results on recovery and trust."""

    ROOT = Path(__file__).resolve().parent.parent
    OUT = ROOT / "research/epistemic-reachability"

    def test_verdicts_recorded(self):
        def verdicts(name, key="tests"):
            return {k: v["supported"] for k, v in json.loads((self.OUT / name).read_text())[key].items()}
        a, b = verdicts("results_r017_r019.json"), verdicts("results_r020.json")
        c = verdicts("results_r021.json", "predictions")
        self.assertEqual((len(a), len(b), len(c)), (16, 10, 6))
        self.assertTrue(all(a.values()) and all(b.values()))
        self.assertEqual({k for k, v in c.items() if not v}, {"T3", "T4"})

    def test_no_free_forgiveness_is_exact(self):
        import reachability_tradeoff as m
        for n in range(0, 25):
            for M in range(0, 6):
                self.assertEqual(m.best_rule_value(n, M), n // (M + 1))
        self.assertEqual(m.brute(8, 2), 8 // 3)

    def test_ladder_is_best_and_purse_is_safe(self):
        import reachability_r021 as m
        self.assertTrue(m.ladder_check())
        for s in ("BETRAYS_AT_0.05", "BETRAYS_AT_0.5", "RIGHT50"):
            low = m.play(s, 1, R=50, T=1500)["PURSE"][1]
            self.assertGreaterEqual(float(low.min()), -2)

    def test_r021_reproduces(self):
        import reachability_r021 as m
        d = json.loads((self.OUT / "results_r021.json").read_text())["mean_total_payoff"]["RIGHT70"]
        for k, v in m.play("RIGHT70", m.SEED).items():
            self.assertAlmostEqual(float(v[0].mean()), d[k], places=6)

    def test_credit(self):
        import reachability_credit as c, reachability_r022 as m
        for q, K in ((.7, 2), (.7, 4), (.9, 3), (.6, 3)):
            self.assertLessEqual(c.lower(q, K), c.best_rate(q, K)[1])
        d = json.loads((self.OUT / "results_r022.json").read_text())
        self.assertEqual([v["supported"] for v in d["predictions"].values()], [True] * 5)
        for k, v in m.play("RIGHT70").items():
            self.assertAlmostEqual(float(v[0].mean()), d["mean_total_payoff"]["RIGHT70"][k], places=6)

    def test_ledger_bound(self):
        import math
        for n, h in json.loads((self.OUT / "worst_case.json").read_text()).items():
            if n.isdigit():
                self.assertLessEqual(h if isinstance(h, (int, float)) else h["exact"], 4 * math.log2(int(n) / 3 + 1) + 4)

    def test_lean_files_have_no_gaps(self):
        for f in ("Reachability.lean", "Tradeoff.lean", "Credit.lean"):
            t = (self.ROOT / "research/mathesis-magna" / f).read_text()
            self.assertNotIn("sorry", t)
            self.assertNotIn("\naxiom ", t)


class SapientiaSequence(unittest.TestCase):
    """R012-R016, the closed-ears expedition, exact counts and the Opus Geminum build."""

    ROOT = Path(__file__).resolve().parent.parent

    def test_r012_r015_results_reproduce(self):
        import sapientia_r012_r015 as m
        d = json.loads((m.OUT / "results.json").read_text())
        r = m.r015(m.EVAL, 20000)
        for env, pol in d["means"]["R015"].items():
            for k, v in pol.items():
                self.assertAlmostEqual(float(r[env][k].mean()), v, places=5)

    def test_verdicts_recorded(self):
        import sapientia_r012_r015 as m
        a = json.loads((m.OUT / "results.json").read_text())["tests"]
        b = json.loads((m.OUT / "results_r012b_r016.json").read_text())["tests"]
        self.assertEqual({k for k, v in a.items() if not v["supported"]}, {"D1", "D2", "N2"})
        self.assertEqual(len(a) + len(b), 22)
        self.assertTrue(all(v["supported"] for v in b.values()))

    def test_seed_sets_are_separate(self):
        import sapientia_r012_r015 as m
        import sapientia_r016 as n
        self.assertEqual(len({m.DEV, m.EVAL, n.EVAL2, 20280331}), 4)

    def test_lead_loss_formula_matches_simulation(self):
        import numpy as np
        import sapientia_r012_r015 as m
        rng = np.random.default_rng(5)
        lead = np.cumsum(np.where(rng.random((20000, 400)) < 0.7, 1, -1), 1)
        first = (np.abs(lead) >= 4).argmax(1)
        loss = (lead[np.arange(20000), first] < 0) + m.COST * (first + 1)
        self.assertAlmostEqual(float(loss.mean()), m.lead_loss(0.7, 4), delta=0.005)

    def test_lean_file_has_no_gaps(self):
        t = (self.ROOT / "research/mathesis-magna/Sapientia.lean").read_text()
        self.assertNotIn("sorry", t)
        self.assertNotIn("\naxiom ", t)

    def test_manuscript_matches_its_chapters(self):
        import importlib.util
        d = self.ROOT / "research/opus-geminum"
        spec = importlib.util.spec_from_file_location("build_manuscript", d / "build_manuscript.py")
        b = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(b)
        self.assertEqual([sum("_ch" in x for x in f) for _, f in b.ORDER], [10, 10])
        self.assertEqual([x for _, f in b.ORDER for x in f if "_ch" not in x], ["renaissance-5/L3_supplement_rev1.md"])
        self.assertEqual(b.build(), (d / "OPUS_GEMINUM_MANUSCRIPT.md").read_text())


if __name__ == "__main__":
    unittest.main()