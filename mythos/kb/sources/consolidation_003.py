"""Consolidation 003 additions to the KB. Applied by tools/apply_consolidation_003.py.

Research recovered from Dropbox on 9 Dec 2026 and merged after the user approved keeping source links and
folder references. Every source here is in kb/sources/source_register.json under the ID given in `src`.

Grades follow the KB ladder: V1 located, not read; V2 work confirmed; V3 claim read; V5 computed here.
Primary-text locators written from standard editions and not opened in this pass are V1 and say so.
"""
TAG = "CONS-003"
DATE = "2026-12-09"
D = "https://www.dropbox.com/scl/fi/"

S01 = "S01 Master Mythos / Logos Codex v1.0 (4 Aug 2026)"
S02 = "S02 GOD / LOGOS Canon v1.0 (30 Aug 2026)"
S08 = "S08 Loom Registry: Divine Feminine v0.1 (14 Aug 2026)"
S09 = "S09 Divine Feminine function matrix v0.1"
S10 = "S10 CR1 Divine Feminine family definitions (conformance draft)"
S14 = "S14 Ancient / Esoteric Technology Research Layer v0.2 (19 Sep 2026)"
S28 = "S28 The Choir Architecture"
S29 = "S29 The Book of Errors (Oct 4 draft)"
X11 = "X11 APO-F01/F04/F08 research package"
U = {S01: D + "fsbo32uegxclvf1awfzw2", S02: D + "kc69pk1x6m7a93k923c2b", S08: D + "r1vmsuyjcgetivasm0yh6",
     S09: D + "kvma8hatnslnl6e95c1e5", S10: D + "ow57pzipdd2c3eduz9lki", S14: D + "zbb5et31n80gkoxqh6wdh",
     S28: D + "363whiba8nxwy8d30s7fq", S29: D + "azcvaexvj3y4r4ky3ivx8", X11: D + "azmfcgrskcu84cg77thnp"}

# CONS-002 named its sources by title only. The user has since approved links; these fill the empty url
# fields of claims whose src names the title (only where url is missing).
BACKFILL = {
    "Hermetic Knowledge Atlas v0.3": "https://drive.google.com/file/d/1wlkWbR-L7O2f-OGEB24gWLiARHb604mV/view",
    "The Mythos / Logos Codex: The Grand Cosmic Loom": D + "s56djqkg8qehtnyl4t7wx",
    "Loom Mythos Atlas v0.3.0": D + "ynlxudm1du0n6qzyp3dml",
    "Divine Loom v0.1": D + "wmahggjrfz70rkrxiemfr",
    "Carian Incursion": D + "xtauvsjy35uggr59oyomf",
}


def c(lane, v, src, text, note=None, url=None):
    out = {"lane": lane, "v": v, "src": src, "text": text}
    if url or src in U:
        out["url"] = url or U[src]
    if note:
        out["note"] = note
    return out


def node(id, title, realms, kind, lane, cls, summary, claims, questions, checked=None):
    return dict(id=id, title=title, realms=realms, kind=kind, lane=lane, **{"class": cls}, summary=summary,
                claims=claims, questions=questions, origin=TAG, checked=checked or f"{TAG} {DATE}")


CHANGES = {
    "tunguska": {
        "claims_add": [
            c("speculation", "V3", S01,
              ("The Master Codex's Two-Layer Chronicle keeps Tunguska as a FORGE record (E2: an airburst, which "
               "explains the missing crater) and files the house reading, 'an early failed brute-force "
               "intervention', as a LOOM overlay graded E0."),
              "Read in full, 9 Dec 2026. This is the house's own first version of the four lanes: the overlay "
              "is kept as story and may not borrow the grade of the event beneath it."),
        ],
    },
    "ancient-tech-atlas": {
        "claims_add": [
            c("evidence", "V1", S14,
              ("Zawar (Rajasthan) must be split in two: mining reaches into the first millennium BCE, but strong "
               "evidence for large-scale distillation of metallic zinc is medieval (early second millennium CE)."),
              "AET v0.2 calls this its most important correction. Its own sources were not opened here."),
            c("interpretation", "V3", S14,
              ("'Lost technology' is acceptable only when the lost element is named: a recipe no longer "
               "transmitted, a unique artifact, incomplete instructions, a vanished craft lineage. It does not by "
               "itself mean anomalous physics."),
              "Read. The same calibration rule the AT checkpoints apply record by record."),
        ],
        "questions_add": [
            "AET v0.2 lists ten calibration cases, including Zawar zinc and Merer's Giza logbook. Which should "
            "become AT records, and under which IDs?",
        ],
    },
    "sophia-gnostic": {
        "claims_add": [
            c("interpretation", "V3", S08,
              ("The Divine Feminine registry labels Gnostic Sophia a STRUCTURAL ANALOGY to Jewish and Christian "
               "Wisdom, not a documented genealogy, and keeps four levels apart: resonance, structural analogy, "
               "possible genealogy, documented genealogy."),
              "Read in full. The same distinction as this KB's rule that a parallel edge may not claim descent."),
        ],
    },
}

NODES = [
    node("apo-opportunity-acceptance", "Opportunity is not acceptance (APO-F01/F04/F08)",
         ["GNOSIS", "NUMERUS", "LIMEN"], "subject", "evidence", "Computationally demonstrated",
         ("Formal models of a question behind universal restoration: if every creature is always offered "
          "reconciliation, must every creature accept? In the tested semantics, no. Acceptance of all needs an "
          "extra premise. The package was re-run here and reproduced byte for byte."),
         [c("evidence", "V5", X11,
            ("An opportunity at every step does not entail eventual acceptance: the history that refuses forever "
             "(R^ω) is an exact countermodel. Each bridge that restores the entailment costs something: "
             "irresistibility or a deadline removes the open choice; a liveness constraint keeps it."),
            "F01.1–F01.5. Re-run 9 Dec 2026 with Python 3.13.18: 24 results, every assertion passes."),
          c("evidence", "V5", X11,
            ("With independent acceptance chances p_t = 1/(t+2)² at every opportunity, the chance of never "
             "accepting is exactly 1/2: the partial product telescopes to (n+2)/(2(n+1))."),
            "F01.6. Recomputed independently in exact rationals by tools/apo_lab.py."),
          c("evidence", "V5", X11,
            ("Acceptance is almost sure exactly when the chances sum to infinity (Σp_t = ∞). Even then the "
             "all-refusal history remains possible: probability one is not certainty."),
            "F01.7–F01.8. The Lab tab shows convergent and divergent sequences side by side."),
          c("evidence", "V5", X11,
            ("Closure theorem: if admissible histories are limit-closed and refusal is open at every unreconciled "
             "stage, then refusing forever is admissible. Corroborated over all 2,854 qualifying structures with at "
             "most three unreconciled states."),
            "F04.2: proved in general (König's lemma for finite systems); the bounded check is corroboration only."),
          c("evidence", "V5", X11,
            ("Open choice at every stage plus guaranteed reconciliation occurs in 32 small structures with a "
             "fairness (Büchi) constraint and in none without."),
            "F04.5 is BOUNDED only (at most two unreconciled states). The package says so itself."),
          c("evidence", "V5", X11,
            ("'The creature will be reconciled' is false (Peircean), indeterminate (supervaluation) or "
             "history-relative (Ockhamist) in the same open branching model. The answer depends on the semantics "
             "of 'will'."),
            "F08.2. The selftest cross-checks the evaluator against a naive one: 76,440 agreements."),
          c("interpretation", "V3", X11,
            ("The results say what follows from stated assumptions in stated models. They do not say which model "
             "describes reality, whether 'local alternatives' is the right formalisation of freedom, or anything "
             "about persons, divine action or the eschaton."),
            "The package's own standing: CANDIDATE_UNRATIFIED · METAPHYSICALLY OPEN.")],
         ["APO-F03 waits for the complete Sijuwade article (DOI 10.1007/s11841-025-01103-8). What does it add?",
          "Would graded acceptance, relapse after acceptance, or correlated chances change F01.6–F01.9?"],
         checked=f"{TAG} {DATE} V5 (package re-run; RESULTS.json byte-identical)"),

    node("apokatastasis", "Apokatastasis (the restoration of all things)", ["GNOSIS", "LIMEN"], "subject",
         "tradition", "Traditionally claimed",
         ("The hope that all creatures, perhaps even the devil, are finally restored to God. Associated with "
          "Origen and Gregory of Nyssa; contested ever since. The formal question inside it is whether a "
          "universal offer guarantees universal acceptance."),
         [c("tradition", "V1", "Acts 3:21 (Greek New Testament)",
            "The word appears in Acts 3:21: 'the times of the restoration (apokatastasis) of all things'.",
            "Locator from the standard text; not opened in this pass."),
          c("tradition", "V1", "Origen, On First Principles 1.6 and 3.6",
            "Origen speculates that the end will be like the beginning, with all rational beings restored.",
            "Locators from the standard edition; not opened in this pass. The text survives mostly in Rufinus' Latin."),
          c("evidence", "V1", "Anathemas against Origen associated with the Council of Constantinople (553)",
            ("Fifteen anathemas condemn Origenist teaching on restoration. Whether the council itself formally "
             "adopted them is debated."),
            "From memory of the standard scholarship; not opened."),
          c("interpretation", "V3", "R1 chapter 8, with X11",
            ("Master Codex R1 calls the house version 'a table that remains open': an offer is not a demand, a "
             "return is not coerced, and permanent departure remains a question whose assumptions must be stated."),
            "Read in R1. The APO package supplies the formal content.")],
         ["Gregory of Nyssa's On the Soul and the Resurrection is the other classic source. Which passages?",
          "Does any patristic author distinguish 'offered to all' from 'accepted by all' as sharply as APO-F01?"],
         checked=f"{TAG} {DATE} V1"),

    node("divine-feminine-threshold", "The feminine at the threshold (Loom hypothesis L1)",
         ["MYTHOS", "GNOSIS", "LIMEN"], "hypothesis", "interpretation", "Hypothetical reconstruction",
         ("The house's comparative hypothesis: feminine symbolism appears preferentially where the hidden "
          "becomes active (wisdom, power, voice, the threshold). The registry, matrix and CR1 schema are "
          "careful work. Recounting the matrix shows what it cannot yet test: it has no comparison set."),
         [c("interpretation", "V3", S08,
            ("L1: 'Feminine symbolism is preferentially associated with metaphysical transition functions.' Not "
             "always, not universally, and not proof of one cosmic feminine entity: 'a symbolic grammar worth "
             "pursuing'. Eight families: wisdom, power, sovereignty, generation, voice, threshold, descent, pairing."),
            "Read in full. Its rule: 'The Loom may wander. The Forge keeps the receipts.'"),
          c("evidence", "V5", "recount of S09 by tools/divine_matrix.py",
            ("The matrix scores Threshold strong or moderate for all 15 figures, and never weak or absent. A "
             "column with no variation cannot correlate with anything inside the table."),
            "kb/sources/divine_matrix.json, finding DM-1.", url=U[S09]),
          c("evidence", "V5", "recount of S09 by tools/divine_matrix.py",
            ("Every row was chosen because it is a feminine figure, so 'preferentially' has no base rate. The one "
             "row the matrix calls grammatically masculine, Logos/Divine Word, scores strong on Threshold."),
            "Findings DM-2 and DM-3. Master Codex R1 already notes that masculine figures can fill these roles.",
            url=U[S09]),
          c("evidence", "V5", "recount of S09 by tools/divine_matrix.py",
            ("The matrix's prose and its table disagree twice: Descent is strong for five figures, not the four "
             "named (Barbelo is left out), and Mahādevī is scored moderate on Wisdom, not absent."),
            "Findings DM-4 and DM-5. The table is the record; the prose summary drifted.", url=U[S09]),
          c("interpretation", "V3", S10,
            ("CR1 repaired the schema and passed four hostile tests (name-stripped coding among them). Pass 2, "
             "checking every exemplar against an edition and locator, has not been run: the draft says its "
             "exemplar source lines are 'reconstructed paraphrases', not quotations."),
            "Read. Freeze is blocked until Pass 2 closes."),
          c("tradition", "V1", "Odyssey 24.1–14; Ovid, Fasti 1.89–144; Rigveda 1.12.1; 1 Timothy 2:5",
            ("A comparison set the matrix lacks: Hermes leads the suitors' souls to Hades; Janus keeps doorways "
             "and beginnings; Agni carries offerings between gods and humans; 1 Timothy calls Christ 'one mediator "
             "between God and men'. All are masculine threshold figures."),
            "Locators from standard editions; not opened in this pass. A comparison set to code, not a finding.")],
         ["Code a balanced set blind to gender (feminine, masculine and ungendered figures from the same "
          "traditions) with the CR1 rules. Is Threshold more frequent among feminine figures than the base rate?",
          "Run CR1 Pass 2: edition and locator for every exemplar, starting with the Devī Māhātmya and Ṛgveda 10.125."],
         checked=f"{TAG} {DATE} V3 (matrix recounted)"),

    node("mediation-four-functions", "Four kinds of mediation (M1–M4)", ["GNOSIS", "NEXUS"], "hypothesis",
         "interpretation", "Hypothetical reconstruction",
         ("The GOD / LOGOS Canon's comparative frame: causal (how the Absolute acts), epistemic (how it is known), "
          "relational (how persons relate to it) and ontological (what bridges levels of being). It keeps Logos "
          "or Sophia from being treated as doing the same work everywhere."),
         [c("speculation", "V3", S02,
            ("M1 causal, M2 epistemic, M3 relational and M4 ontological mediation, offered as 'the strongest "
             "comparative framework' in the accumulated corpus."),
            "Read. House framework; its sources are the P8 scaffold and P4."),
          c("speculation", "V3", S02,
            ("Twelve axioms, among them: structural analogy does not establish identity, genealogy, causation or a "
             "common supernatural referent; sacred geometry can be real mathematics without being a physical "
             "mechanism; 'a seal freezes a version, not truth'."),
            "Read. The same separations this KB enforces with lanes and edge rules.")],
         ["Does sorting the Divine Feminine families by M1–M4 dissolve the 'threshold' column into distinct, "
          "testable functions?"]),

    node("cahokia", "Cahokia and the Emerald Acropolis", ["ANCIENTIS", "COSMOS"], "subject", "evidence",
         "Archaeologically documented",
         ("The great Mississippian city east of present-day St Louis, at its height around 1050–1200. The "
          "Master Codex treats it as the archive's local anchor, holding archaeology and metaphor apart."),
         [c("evidence", "V1", "Pauketat, Alt and Kruchten, 'The Emerald Acropolis', Antiquity 91 (2017), doi:10.15184/aqy.2016.253",
            ("An eleventh-century shrine complex on a processional route, with orientations to the major lunar "
             "standstill and water-laminated silts in many closure deposits."),
            "Cited by S01 (its S12); the paper was not opened here.", url="https://doi.org/10.15184/aqy.2016.253"),
          c("evidence", "V1", "Emerson et al., 'Paradigms Lost', American Antiquity 81(3) (2016), doi:10.1017/S0002731600003929",
            ("A bioarchaeological reanalysis of Mound 72's beaded burial found male–female pairs, not the single "
             "male 'Birdman' of earlier readings, and proposed creation and fertility symbolism."),
            "Cited by S01 (its S13); not opened here.", url="https://doi.org/10.1017/S0002731600003929"),
          c("evidence", "V1", "Rankin et al., 'Evaluating narratives of ecocide with the stratigraphic record at Cahokia', Geoarchaeology (2021)",
            ("A stable buried soil surface in the Cahokia Creek floodplain rejects the specific claim that upland "
             "deforestation caused the late flooding. It does not name a replacement cause for the depopulation."),
            "Cited by S01 (its S14); not opened here."),
          c("speculation", "V3", S01,
            ("The house reading: a landscape shaped to take part in celestial cycles, 'alignment rather than "
             "coercion'. Its own firewall: 'tuning' is a metaphor, not evidence of resonance technology or a "
             "proto-Weaver civilisation."),
            "Read. The Codex's rule: Indigenous histories are not raw material for a secret-tech mythology.")],
         ["Which Cahokia orientations are lunar and which solar, and how were they tested against chance?"],
         checked=f"{TAG} {DATE} V1"),

    node("fajada-sun-dagger", "The Sun Dagger of Fajada Butte", ["COSMOS", "ANCIENTIS"], "subject", "evidence",
         "Archaeologically documented",
         ("At Chaco Canyon, three stone slabs throw blades of light across a spiral petroglyph at the solstices "
          "and equinoxes. After visitors came the slabs shifted; by 1989 the pattern had lost its precision."),
         [c("evidence", "V1", "National Park Service, Fajada Butte solstice marker",
            "Three slabs and spiral petroglyphs mark solstices and equinoxes; by 1989 two slabs had shifted.",
            "Cited by S01 (its S15); not opened here."),
          c("interpretation", "V3", S01,
            ("'The act of observing damaged the shrine' is a fair conservation metaphor and not quantum "
             "measurement: foot traffic and erosion are ordinary causes."),
            "Read. Kept as an exhibit in the Counterexample Museum.")],
         ["Has the original light pattern been reconstructed from pre-1989 records?"],
         checked=f"{TAG} {DATE} V1"),

    node("piasa", "The Piasa", ["MYTHOS", "SEMIOSIS"], "subject", "tradition", "Historically attested in primary sources",
         ("A painted monster on the bluffs near Alton, Illinois, seen by Marquette and Jolliet in 1673. The "
          "rock was later quarried away. The famous man-eating story is from 1836."),
         [c("evidence", "V1", "Illinois State Museum, 'The Piasa Bird' (after Marquette's 1673 journal)",
            "Marquette recorded painted cliff images of a monster near present-day Alton in 1673; quarrying later destroyed them.",
            "Cited by S01 (its S16); not opened here."),
          c("interpretation", "V1", "Illinois State Museum, 'The Piasa Bird'",
            "John Russell's 1836 tale of a man-devouring bird is a later embellishment that shaped popular memory.",
            "Cited by S01. A real image lost, then a later story mistaken for the original.")],
         ["What did Marquette's journal actually describe: one creature or two?"],
         checked=f"{TAG} {DATE} V1"),

    node("choir-architecture", "The Choir and the Book of Errors", ["GNOSIS", "NEXUS"], "house", "speculation",
         "House mythology (unratified)",
         ("A governance design that borrows the nine angelic choirs to separate responsibilities: authority "
          "descends, care ascends, and the top tier never executes. Its companion, the Book of Errors, tells "
          "each engineering failure as a parable and refuses all authority: 'The system must never be allowed "
          "to pardon itself with poetry.'"),
         [c("speculation", "V2", S28,
            ("Nine tiers in three triads: Being (Seraphim, Cherubim, Thrones), Order (Dominions, Virtues, Powers) and "
             "Meaning (Principalities, Archangels, Angels). The unranked human stays outside the delegated tiers."),
            "As summarised by R1 chapter 18; the architecture files were not opened here."),
          c("evidence", "V5", S29,
            ("Parable I, checked: with D = 0.5·S + 0.3·B + 0.2·E and a halt at 0.6, a purely self-originating agent "
             "scores at most 0.5 and can never be halted. The repaired weights 1.0, 0.6 and 0.4 let S alone and B "
             "alone reach the halt while E alone stops at 'ground'."),
            "The arithmetic recomputed here. The test names are the record's; the Choir code was not run."),
          c("evidence", "V3", S29,
            ("Parable II, as reported: one blended average named 0% of forgers and grounded 98% of honest agents "
             "working near their limits (360 simulated agents). Separate one-sided CUSUM witnesses named every "
             "forger (median 9 acts) and grounded none of the honest."),
            "Read in the parable's record table; not reproduced."),
          c("evidence", "V3", S29,
            ("Parable III, as reported: a return path that needed the wings it had just removed trapped every "
             "agent from the first step (15 reachable states, none restored). The repaired road has 27 reachable "
             "states, and restoration is reachable from all of them."),
            "Read; the model check itself was not run here. Compare APO: return must remain reachable.")],
         ["Four parables remain unwritten (II–V are tabled). Does the later PDF of the Book add them?"],
         checked=f"{TAG} {DATE} house record V3"),
]

EDGES = [
    ("apo-opportunity-acceptance", "apokatastasis", "contests", "interpretation",
     "A universal offer does not by itself give universal restoration; a further premise is needed."),
    ("apokatastasis", "descent-return", "parallel", "tradition",
     "Both are stories of return; resemblance only, no claimed descent."),
    ("apo-opportunity-acceptance", "lux-ordo", "inspires", "speculation",
     "R1: the findings clarify the ethics of the Infinite Table. An offer is not a demand."),
    ("sophia-gnostic", "divine-feminine-threshold", "instance", "interpretation",
     "Sophia is the registry's first Wisdom-family figure."),
    ("divine-feminine-threshold", "mediation-four-functions", "parallel", "interpretation",
     "The threshold family reads as M1/M4 mediation, which masculine figures also perform."),
    ("metatron", "mediation-four-functions", "instance", "interpretation",
     "Heavenly scribe and intermediary: a masculine mediator figure."),
    ("cahokia", "fajada-sun-dagger", "parallel", "evidence",
     "Both encode sky cycles in built landscape; no contact is claimed."),
    ("piasa", "creature-atlas", "instance", "evidence",
     "A real image lost, then a later story taken for it: a palimpsest creature."),
    ("choir-architecture", "house-empty-throne", "parallel", "speculation",
     "The top tier never executes and the human stays unranked: the Empty Throne in governance form."),
    ("choir-architecture", "apo-opportunity-acceptance", "parallel", "speculation",
     "Parable III's law, 'from every place on the road, home must remain reachable', is APO's question in engineering form."),
]
