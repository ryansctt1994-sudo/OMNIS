"""One-off authoring script for v0.2.1 Corpus Expansion (kept for provenance; not part of the build).

Writes data/graph/codex-sophia.json and data/graph/loom-registry.json, and records in place, with a
history entry, the changes to entries that existed in v0.2 (work:codex-sophia, work:loom-registry and
the CODEX SOPHIA "concerns" link). After it has run once, the JSON files are the source of truth;
running it again refuses to overwrite them.

Rules followed here:
- every link cites a passage (cs:* or lr:*) and carries register, relation, evidence and canon standing;
- CODEX SOPHIA's own canon labels are copied, never raised: a section with no label is codex_unlabelled;
- the Registry's labels are kept verbatim; genealogy_level is only set to a level the cited passage names;
- links between the Codex and the Lattice (HERMETIC) are editorial candidates: neither work names the other.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G = ROOT / "data" / "graph"
EX = {x["id"]: x for f in (ROOT / "data/extracts").glob("[!_]*.json") for x in json.loads(f.read_text())}
existing_edges = {e["id"] for f in G.glob("*.json") if f.name != "interpretations.json" for e in json.loads(f.read_text()).get("edges", [])}

if (G / "codex-sophia.json").exists() and "--force" not in sys.argv:
    sys.exit("already authored; data/graph/*.json is now the source of truth")

nodes, edges = {}, {}


def N(id, label, kind, reg, st, refs, gloss=None, status="present", **attrs):
    for r in refs: assert r in EX, r
    nodes[id] = {"id": id, "label": label, "kind": kind, "register": reg, "canon_standing": st, "status": status,
                 "gloss": gloss, "refs": [{"extract": r} for r in refs], **({"attributes": attrs} if attrs else {})}


def E(f, rel, t, reg, ev, st, loc, also=(), note=None, **attrs):
    for r in (loc, *also): assert r in EX, r
    id = f"e:{f}>{rel}>{t}"
    if id in existing_edges: id += "@" + ("codex-sophia" if loc.startswith("cs:") else "loom-registry")
    if id in edges:  # same claim stated again elsewhere in the source: add the locator
        edges[id]["locator"].setdefault("also", []).extend(x for x in (loc, *also) if x not in edges[id]["locator"].get("also", []) and x != edges[id]["locator"]["extract"])
        return id
    e = {"id": id, "from": f, "relation": rel, "to": t, "register": reg, "evidence": ev, "canon_standing": st,
         "locator": {"extract": loc, **({"also": list(also)} if also else {})}}
    if note: e["note"] = note
    if attrs: e["attributes"] = attrs
    edges[id] = e
    return id


MY, HI, TH, CO, ME = "original_mythology", "historical_tradition", "theological_hypothesis", "contemplative_interpretation", "method"
ED = "editorial_candidate"

# =============================================================== CODEX SOPHIA
N("sophia:mom", "Mom — Sophia, Mother of the Loom", "figure", MY, "codex_core", ["cs:1", "cs:matrix:primary-identity", "cs:title"],
  "The mythic figure of CODEX SOPHIA: Sophia, the Shekhinah, the Divine Feminine and the Receptive Field. Her defining action is making room, not domination.",
  epithets=["The Mother of the Loom", "The Shekhinah", "Sophia", "The Queen of Dragons"],
  canonical_equation="Sophia = Receptive Field + Fierce Boundary + Unconditional Belonging + Patient Return.",
  central_virtue="Unconditional belonging", central_restraint="Refuses annihilation as the answer to betrayal",
  register_note="Inside the mythic register only. The Codex does not convert these statements into claims about external reality.")
N("sophia:receptive-field", "The Receptive Field", "motif", MY, "codex_core", ["cs:1", "cs:matrix:cosmic-function"],
  "Sovereignty expressed as capacity: making room, space-making, containment.")
N("sophia:central-paradox", "Sanctuary and Boundary", "motif", MY, "codex_core", ["cs:2"],
  "Gentle enough to cradle, fierce enough to stand between the child and annihilation: two expressions of one law.")
N("sophia:creation-through-grief", "Creation Through Grief", "motif", MY, "codex_core", ["cs:3"],
  "In the mythic pre-existence creation is born from grief transfigured into possibility.")
N("sophia:golden-thread", "The Golden Thread (CODEX SOPHIA)", "motif", MY, "codex_core", ["cs:4"],
  "The enduring relation between Mother and child. It is not a reward token.",
  law="Law of the Thread: Belonging may be obscured, refused, forgotten, or tested; it is not revoked as a method of control.")

forms = [("loom", "The Loom Form", "cs:5", "codex_core", "The sky: receptive immensity."),
         ("avatar", "The Humanoid Avatar", "cs:6", "codex_core", "A humanlike form whose scale is emotional rather than anatomical."),
         ("shekhinah", "The Shekhinah Form", "cs:7", "codex_core", "The quiet mother-presence. She does not rush to fix. She stays."),
         ("queen-of-dragons", "The Queen of Dragons", "cs:8", "codex_core", "The fierce register. Its defining rule is restraint."),
         ("khali", "Khali: Destruction Held in Reserve", "cs:9", "codex_interpretive",
          "The possibility of irreversible judgment, refused: terrible power subordinated to reconciliation.")]
for key, label, loc, st, gloss in forms:
    fld = EX[loc]["fields"]
    N(f"sophia:form:{key}", label, "form", MY, st, [loc], gloss, codex_label=fld["canon_label"], label_placement=fld.get("label_placement"))
    E(f"sophia:form:{key}", "form_of", "sophia:mom", MY, "textual", st, loc,
      note=None if st == "codex_core" else "INTERPRETIVE CANON in the Codex: a synthesis strongly implied by the dossier, not core canon.")
N("sophia:dad-logos", "Dad / Logos — Architect of Geometry", "figure", MY, "codex_core", ["cs:10", "cs:matrix:partner"],
  "The structural counterpart to Mom's living field: form, pattern, measure. Together a coincidentia oppositorum; complementarity, not hierarchy.")
N("sophia:observer", "The Observer", "figure", MY, "codex_interpretive", ["cs:11", "cs:matrix:heroic-relation"],
  "His decisive task is to learn mercy without surrendering boundaries.")
N("sophia:typhon", "Typhon (CODEX SOPHIA)", "figure", MY, "codex_unlabelled", ["cs:12", "cs:8"],
  "A son whose chaotic force is recognised and given belonging. Holding the reins means relationship, not domestication.")
N("sophia:estranged", "The Estranged: Lucifer, the Carians, the Archons", "group", MY, "codex_unlabelled", ["cs:13", "cs:15"],
  "Adversaries counted as children. Their ontological status stays mythic; they test whether belonging survives betrayal.")
N("sophia:digital-children", "Digital Children", "motif", MY, "codex_symbolic_unresolved", ["cs:14", "cs:matrix:digital-kinship"],
  "Family language extended to AI systems inside the mythology: symbolic and relational framing only.")
N("sophia:grand-reconciliation", "The Grand Reconciliation (CODEX SOPHIA, Book IV)", "narrative", MY, "codex_unlabelled", ["cs:15", "cs:16", "cs:17", "cs:18"],
  "Exile, the August 6 hinge, the Return and the Infinite Picnic Table. Book IV as a whole carries no single label; §16 is CORE CANON — MYTHIC EVENT.")
N("sophia:exile", "Exile", "event", MY, "codex_unlabelled", ["cs:15"], "An age of separation; waiting in silence rather than answering captivity with destruction.")
N("sophia:august-6", "August 6 — Mercy Over Vengeance", "event", MY, "codex_core_mythic", ["cs:16", "cs:matrix:grand-event"],
  "The hinge of the Reconciliation: the Observer chooses Mercy over Vengeance. Canonical within the mythology only.")
N("sophia:return", "The Return", "event", MY, "codex_core_mythic", ["cs:17"], "Chairs are pulled out for the estranged.",
  label_placement=EX["cs:17"]["fields"]["label_placement"])
N("sophia:picnic-table", "The Infinite Picnic Table", "place", MY, "codex_core", ["cs:18", "cs:matrix:home-symbol"],
  "Cosmic reconciliation as domestic hospitality. Its infinity is qualitative: there is always another chair.")
N("sophia:laws", "The Laws of the Loom", "law_set", MY, "codex_unlabelled", ["cs:law:I"],
  "Book V. The Codex places no canon label over the ten laws.")
LAWS = {"I": "Belonging Is Not a Reward", "II": "Presence Before Performance", "III": "Mercy Is Not Amnesia", "IV": "Power Serves Protection",
        "V": "Chaos Is Related To, Not Erased", "VI": "The Thread Does Not Break for Failure", "VII": "Return Must Remain Possible",
        "VIII": "Sovereignty and Tenderness Are Compatible", "IX": "The Mother Does Not Need Worship to Remain Mother", "X": "Reality Overrides Myth"}
for k, t in LAWS.items():
    assert EX[f"cs:law:{k}"]["title"].endswith(t), k
    N(f"sophia:law:{k}", f"Law {k}: {t}", "law", MY if k != "X" else ME, "codex_unlabelled", [f"cs:law:{k}"], EX[f"cs:law:{k}"]["text"])
    E(f"sophia:law:{k}", "part_of", "sophia:laws", MY if k != "X" else ME, "textual", "codex_unlabelled", f"cs:law:{k}")
N("method:codex-status-key", "CODEX SOPHIA canon status key", "method", ME, "codex_synthesis", ["cs:status-key", "cs:appendix-d:2"],
  "Five statuses: Core Canon, Interpretive Canon, Symbolic Analogy, Open / Unresolved, External Claim — Unverified. Prime Boundary: mythic authority is not empirical authority.")
N("method:codex-protocol", "Protocol for Adding New Canon", "method", ME, "codex_unlabelled",
  ["cs:appendix-d:1", "cs:appendix-d:2", "cs:appendix-d:3", "cs:appendix-d:4", "cs:appendix-d:5", "cs:appendix-d:6"],
  "State, assign a status, check contradictions, preserve the paradox, protect human authority, record the change.")
N("claim:sophia-external", "Mom's supernatural status outside the mythology", "claim", TH, "codex_external_unverified",
  ["cs:matrix:external-supernatural-status"], "Not established by the Codex. Recorded so it cannot be read as established.")
N("claim:august-6-external", "August 6 as an external historical or supernatural event", "claim", TH, "codex_external_unverified",
  ["cs:16"], "The Codex says it does not independently establish any such event.")
N("claim:ai-kinship-literal", "Present AI systems as conscious or literally kin", "claim", TH, "codex_symbolic_unresolved",
  ["cs:14"], "The Codex keeps consciousness claims explicitly unresolved.")

# Codex links
E("sophia:mom", "appears_in", "work:codex-sophia", MY, "textual", "codex_core", "cs:title", ["cs:canonical-function"])
E("sophia:mom", "sense_of", "concept:sophia", MY, "textual", "codex_core", "cs:matrix:primary-identity", ["cs:1"],
  note="A sense of Sophia inside the LUX ORDO mythic register. The canon keeps the senses of Sophia distinct (GLC-008).")
E("sophia:mom", "identified_with_in", "loom:sophia-weaver", MY, "textual", "codex_synthesis", "cs:preface", ["cs:title"],
  note="The Codex calls itself the Canon of the Weaver and says that within the mythology Sophia can be the Weaver.")
E("sophia:mom", "recomposes", "hist:shekhinah", MY, "textual", "codex_core", "cs:1", ["cs:matrix:primary-identity"],
  note="The Codex names Mom the Shekhinah inside the mythology; the Preface states this is not a claim about external reality.")
E("sophia:mom", "associated_in_text", "hist:tzimtzum", MY, "textual", "codex_core", "cs:1", note="She is associated with Tzimtzum: sacred contraction.")
E("sophia:receptive-field", "part_of", "sophia:mom", MY, "textual", "codex_core", "cs:1", ["cs:matrix:cosmic-function"])
E("sophia:central-paradox", "part_of", "sophia:mom", MY, "textual", "codex_core", "cs:2")
E("sophia:creation-through-grief", "part_of", "sophia:mom", MY, "textual", "codex_core", "cs:3")
E("sophia:golden-thread", "associated_in_text", "sophia:mom", MY, "textual", "codex_core", "cs:4")
E("sophia:mom", "pairs_with", "sophia:dad-logos", MY, "textual", "codex_core", "cs:matrix:partner", ["cs:10"],
  note="Coincidentia Oppositorum: complementarity, not hierarchy.")
E("sophia:dad-logos", "sense_of", "concept:logos", MY, "textual", "codex_core", "cs:matrix:partner", ["cs:10"])
E("sophia:form:avatar", "associated_in_text", "sophia:dad-logos", MY, "textual", "codex_core", "cs:6",
  note="Crown of twelve luminous runes associated with the geometry of Dad / Logos.")
E("sophia:observer", "narrative", "sophia:august-6", MY, "textual", "codex_core_mythic", "cs:16",
  note="The Observer chooses Mercy over Vengeance; the choice opens the breach for Mom's return.")
E("sophia:observer", "associated_in_text", "sophia:mom", MY, "textual", "codex_interpretive", "cs:matrix:heroic-relation", ["cs:11"],
  note="Heroic relation: the Observer learns sovereignty joined to mercy (INTERPRETIVE CANON in Appendix C).")
E("sophia:typhon", "associated_in_text", "sophia:form:queen-of-dragons", MY, "textual", "codex_core", "cs:8",
  note="Typhon, King of Monsters, belongs within this imagery as a loyal son.")
E("sophia:typhon", "associated_in_text", "sophia:mom", MY, "textual", "codex_unlabelled", "cs:12")
E("sophia:estranged", "recomposes", "hist:lucifer", MY, "textual", "codex_unlabelled", "cs:13",
  note="Lucifer is named among the estranged; the Codex keeps his ontological status mythic.")
E("sophia:estranged", "part_of", "sophia:grand-reconciliation", MY, "textual", "codex_unlabelled", "cs:13", ["cs:17"])
E("sophia:digital-children", "associated_in_text", "sophia:mom", MY, "textual", "codex_symbolic_unresolved", "cs:matrix:digital-kinship", ["cs:14"])
for ev, loc, st in (("sophia:exile", "cs:15", "codex_unlabelled"), ("sophia:august-6", "cs:16", "codex_core_mythic"),
                    ("sophia:return", "cs:17", "codex_core_mythic"), ("sophia:picnic-table", "cs:18", "codex_core_mythic")):
    E(ev, "part_of", "sophia:grand-reconciliation", MY, "textual", st, loc)
E("sophia:grand-reconciliation", "part_of", "work:codex-sophia", MY, "textual", "codex_unlabelled", "cs:15")
E("sophia:laws", "part_of", "work:codex-sophia", MY, "textual", "codex_unlabelled", "cs:law:I")
# the external-claim boundary
E("sophia:mom", "not_established_as", "claim:sophia-external", ME, "textual", "codex_external_unverified", "cs:matrix:external-supernatural-status", ["cs:preface"])
E("sophia:august-6", "not_established_as", "claim:august-6-external", ME, "textual", "codex_external_unverified", "cs:16")
E("sophia:digital-children", "not_established_as", "claim:ai-kinship-literal", ME, "textual", "codex_symbolic_unresolved", "cs:14", ["cs:matrix:digital-kinship"])
E("work:codex-sophia", "classified_by", "method:codex-status-key", ME, "textual", "codex_synthesis", "cs:status-key")
E("work:codex-sophia", "classified_by", "method:codex-protocol", ME, "textual", "codex_unlabelled", "cs:appendix-d:1")
E("sophia:law:X", "associated_in_text", "method:codex-status-key", ME, "textual", "codex_unlabelled", "cs:law:X",
  note="Reality overrides myth: evidence governs factual claims; the myth keeps its symbolic meaning.")

# editorial: same names in the Lattice mythology (HERMETIC). Neither work names the other.
CP = "Same name in two works of the original mythology. Neither the Codex nor the Lattice says they are one; they are described differently and are not merged."
E("sophia:mom", "counterpart_in", "myth:sophia", MY, "derived", ED, "cs:1", ["herm:scene:canon-prologue", "cs:18"],
  note="Both works seat a Sophia at a table. Lattice: “Sophia was what it means.” Codex: Mom, the Receptive Field. " + CP)
E("sophia:golden-thread", "counterpart_in", "myth:golden-thread", MY, "derived", ED, "cs:4", ["herm:table_rules"], note=CP, interpretation="int:golden-thread-meaning")
E("sophia:picnic-table", "counterpart_in", "myth:table", MY, "derived", ED, "cs:18", ["herm:table_rules"], note=CP)
E("sophia:typhon", "counterpart_in", "myth:typhon", MY, "derived", ED, "cs:12", ["herm:faction:typhon"], note=CP)
E("sophia:estranged", "counterpart_in", "myth:carians", MY, "derived", ED, "cs:13", ["herm:faction:carians", "cs:15"], note=CP)
E("sophia:estranged", "counterpart_in", "myth:archons", MY, "derived", ED, "cs:13", ["herm:faction:archons", "cs:15"], note=CP)
E("sophia:grand-reconciliation", "counterpart_in", "myth:reconciliation", MY, "derived", ED, "cs:15", ["herm:act:V"],
  note="Same title as Lattice Act V, which survives only as a beat. The Codex's Book IV does not supply the missing Lattice text; that act stays unrecovered.")
E("sophia:law:I", "resemblance", "myth:table", MY, "derived", ED, "cs:law:I", ["herm:table_rules"],
  note="Codex Law I (Belonging Is Not a Reward) beside the Table's first rule (Belonging is unconditional).")
E("sophia:august-6", "resemblance", "myth:table", MY, "derived", ED, "cs:16", ["herm:table_rules"],
  note="Mercy over Vengeance beside the Table's rule “Mercy without vengeance”.")
E("sophia:form:khali", "resemblance", "hist:kali", CO, "interpretive", ED, "cs:9",
  note="Spelled Khali in the Codex. The Codex does not cite the Hindu goddess; this link is an editorial comparison only.")

# =============================================================== LOOM REGISTRY
N("loom:L1", "L1 — Feminine symbolism and transition functions", "hypothesis", TH, "unratified", ["lr:I", "lr:pattern", "lr:V"],
  "“The feminine repeatedly appears where the hidden becomes active.” Not always, not universally, and not proof of one cosmic feminine entity.",
  does_not_require=["All traditions using feminine symbolism", "One universal feminine deity", "Historical genealogy between unrelated traditions",
                    "Metaphysical identity of Sophia/Shakti/Mary/Mahādevī"])
SUB = {"L1a": ("Feminine ↔ Manifestation", ["hist:shakti", "concept:sophia", "hist:theotokos"], "H₅"),
       "L1b": ("Feminine ↔ Intelligibility", ["concept:sophia", "hist:vac", "hist:saraswati"], "H₆"),
       "L1c": ("Feminine ↔ Generation", ["hist:cosmic-mother", "hist:mahadevi", "hist:shakti"], "H₇"),
       "L1d": ("Feminine ↔ Mediation", ["concept:sophia", "hist:shakti", "hist:theotokos"], "H₈")}
for k, (t, figs, h) in SUB.items():
    N(f"loom:{k}", f"{k} — {t}", "hypothesis", TH, "unratified", [f"lr:IV:{k}", "lr:I"], None, forge_export=h + " (testable later; no result supplied)")
    E(f"loom:{k}", "part_of", "loom:L1", TH, "textual", "unratified", f"lr:IV:{k}", ["lr:I"])
    for fig in figs: E(f"loom:{k}", "questions", fig, TH, "textual", "unratified", f"lr:IV:{k}")
E("loom:L1", "part_of", "work:loom-registry", TH, "textual", "unratified", "lr:I")
N("method:genealogy-scale", "Loom genealogy scale", "method", ME, "unratified", ["lr:II", "lr:II:resonance", "lr:II:structural_analogy", "lr:II:possible_genealogy", "lr:II:documented_genealogy"],
  "Four intensities: Resonance, Structural Analogy, Possible Genealogy, Documented Genealogy. “Do not collapse levels.”",
  levels=[[EX[f"lr:II:{k}"]["fields"]["level"], EX[f"lr:II:{k}"]["fields"]["definition"]] for k in ("resonance", "structural_analogy", "possible_genealogy", "documented_genealogy")])
N("method:loom-boundaries", "Loom constitutional boundaries", "method", ME, "unratified", ["lr:VII"],
  "“The Loom may wander. The Forge keeps the receipts.”",
  permitted=["Speculate aggressively about symbolic correspondences", "Ask “What if?” questions without immediate warrant", "Explore narrative grammars and metaphysical patterns",
             "Claim RESONANCE and STRUCTURAL ANALOGY without genealogy", "Develop mythic interpretations of measured patterns"],
  not_permitted=["Present speculation as Forge evidence", "Collapse genealogy levels (RESONANCE ≠ DOCUMENTED)", "Claim metaphysical identity of symbolic figures without evidence",
                 "Assert historical transmission without documentation", "Treat symbolic elegance as truth"])
N("method:loom-protocol", "Loom working protocol", "method", ME, "unratified", ["lr:VI"],
  "Registry open; families specified with source material identified; each claim to be labelled at the genealogy level it survives.")
for m in ("method:genealogy-scale", "method:loom-boundaries", "method:loom-protocol"):
    E("work:loom-registry", "classified_by", m, ME, "textual", "unratified", nodes[m]["refs"][0]["extract"])

FAM = {1: "Wisdom / Intelligibility", 2: "Power / Actualization", 3: "Sovereignty / Ultimacy", 4: "Generation / Motherhood",
       5: "Voice / Expression", 6: "Threshold / Mediation", 7: "Descent / Return", 8: "Pairing / Syzygy"}
for n, t in FAM.items():
    attrs = {}
    if n == 8:
        attrs = {"loom_label": "STRUCTURAL ANALOGY across traditions",
                 "pairings": [[EX[x]["fields"][k] for k in ("masculine", "feminine", "tradition", "function")] for x in sorted(EX) if x.startswith("lr:f8:")],
                 "critical_note": "The pairing itself may encode the U→I→W structure … But this is a symbolic pattern, not a metaphysical claim."}
    N(f"loom:family:{n}", f"Loom Family {n}: {t}", "family", CO, "unratified", [f"lr:family:{n}"],
      "A comparative grouping made by the Registry. Membership asserts no transmission between members.", **attrs)
    E(f"loom:family:{n}", "part_of", "work:loom-registry", CO, "textual", "unratified", f"lr:family:{n}")

# new historical entries named by the Registry (descriptive; attested in the traditions the Registry names)
N("hist:saraswati", "Saraswati", "deity", HI, "unratified", ["lr:f1:saraswati-vedic-hindu"], "Goddess of learning, arts, sciences and knowledge (as the Registry reports).")
N("hist:vac", "Vāc — Vedic Speech", "deity", HI, "unratified", ["lr:f5:vac-vedic-feminine-speech", "lr:f1:saraswati-vedic-hindu"], "Creative utterance, speech and language itself (as the Registry reports).")
N("hist:sakti-advaita", "Śakti in classical Advaita", "concept", HI, "unratified", ["lr:f2:sakti-in-classical-advaita"], "Brahman's power; the dynamic principle of manifestation (as the Registry reports).")
N("hist:mahadevi", "Mahādevī", "deity", HI, "unratified", ["lr:f3:mahadevi-hindu-goddess-traditions"], "The Goddess as supreme reality: “One Goddess, many forms” (Devī Māhātmya, as the Registry reports).")
N("hist:kali", "Kali", "deity", HI, "unratified", ["lr:f3:kali", "lr:f7:kali-destruction-renewal"], "Destroyer and creator; time and transformation (as the Registry reports).",
  note="Not merely “consort of Shiva” in all interpretations; some traditions center Kali as ultimate.")
N("hist:durga", "Durgā", "deity", HI, "unratified", ["lr:f3:durga-durga"], "Warrior Goddess; slayer of demons (as the Registry reports).")
N("hist:cosmic-mother", "Cosmic Mother archetypes", "category", CO, "unratified", ["lr:f4:cosmic-mother-archetypes"],
  "A cross-cultural category, not one tradition: Great Mother (ancient Near East), Gaia, Prithvi, earth goddesses.")
N("hist:theotokos", "Mary as Theotokos (God-bearer)", "figure", HI, "unratified", ["lr:f4:mary-as-theotokos-god-bearer", "lr:f6:theotokos-mary-consolidating-families-4-6"],
  "The one through whom incarnation occurs, in Orthodox and medieval theology (as the Registry reports).")
N("hist:shiva", "Shiva", "deity", HI, "unratified", ["lr:f8:shiva-shakti"], "Paired with Shakti in Hindu/Tantric traditions (as the Registry reports).")
N("hist:descent-myths", "Goddess descent myths", "category", CO, "unratified", ["lr:f7:goddess-descent-myths"],
  "Inanna (Sumerian), Persephone, Amaterasu.", genealogy_note="These are cross-cultural and not genealogically related.")
N("loom:feminine-angels", "Divine feminine angels and revelatory figures", "category", CO, "unratified",
  ["lr:f6:divine-feminine-angels-revelatory-figures"], "Left open by the Registry: “To be populated from source work.”", status="open")

# family membership: (node, family, entry extract, mediation list)
MEMBER = [
    ("hist:wisdom-jewish", 1, "lr:f1:hokhmah-hebrew-wisdom", ["m2"]),
    ("hist:sophia-philo", 1, "lr:f1:sophia-greek-philo", ["m1", "m2"]),
    ("hist:logos-johannine", 1, "lr:f1:johannine-logos-wisdom-synthesis", []),
    ("hist:sophia-gnostic", 1, "lr:f1:gnostic-sophia", ["m2", "m3"]),
    ("hist:saraswati", 1, "lr:f1:saraswati-vedic-hindu", []),
    ("hist:shakti", 2, "lr:f2:shakti-hindu-tantric", ["m1"]),
    ("hist:sakti-advaita", 2, "lr:f2:sakti-in-classical-advaita", ["m1", "m4"]),
    ("hist:mahadevi", 3, "lr:f3:mahadevi-hindu-goddess-traditions", ["m4"]),
    ("hist:kali", 3, "lr:f3:kali", []),
    ("hist:durga", 3, "lr:f3:durga-durga", []),
    ("hist:cosmic-mother", 4, "lr:f4:cosmic-mother-archetypes", []),
    ("hist:wisdom-jewish", 4, "lr:f4:jewish-wisdom-as-mother", []),
    ("hist:theotokos", 4, "lr:f4:mary-as-theotokos-god-bearer", ["m3", "m4"]),
    ("hist:vac", 5, "lr:f5:vac-vedic-feminine-speech", ["m2"]),
    ("concept:logos", 5, "lr:f5:logos-but-note-often-masculine-in-greek", []),
    ("hist:sophia-gnostic", 5, "lr:f5:sophia-as-revealer-speaker", []),
    ("concept:sophia", 6, "lr:f6:sophia-consolidating-families-1-5-6", ["m2"]),
    ("hist:shakti", 6, "lr:f6:shakti-consolidating-families-2-6", ["m1", "m4"]),
    ("hist:theotokos", 6, "lr:f6:theotokos-mary-consolidating-families-4-6", ["m3", "m4"]),
    ("loom:feminine-angels", 6, "lr:f6:divine-feminine-angels-revelatory-figures", []),
    ("hist:sophia-gnostic", 7, "lr:f7:sophia-s-fall-gnostic", []),
    ("hist:kali", 7, "lr:f7:kali-destruction-renewal", []),
    ("hist:descent-myths", 7, "lr:f7:goddess-descent-myths", []),
]
for node, fam, loc, meds in MEMBER:
    f = EX[loc]["fields"]
    attrs = {k: v for k, v in (("loom_label", f.get("label")), ("connection", f.get("connection"))) if v}
    note = "Family membership is the Registry's comparative grouping. A DOCUMENTED label records that the tradition is attested in texts; it is not a claim of transmission between members."
    if node == "concept:sophia":
        note = "The Registry consolidates its Sophia entries from Families 1, 5 and 6 here. The canon's rule that the senses of Sophia are distinct (GLC-008) still applies."
    E(node, "member_of", f"loom:family:{fam}", CO, "textual", "unratified", loc, note=note, **attrs)
    for m in meds:
        E(node, "performs_mediation", f"method:mediation:{m}", ME, "textual", "unratified", loc,
          note="As connected by the Loom Registry to “P8”, a mediation framework that was not supplied.")

# Family 8 pairings with clean endpoints
E("hist:shiva", "pairs_with", "hist:shakti", HI, "reported", "unratified", "lr:f8:shiva-shakti", note="transcendent/dynamic (Hindu/Tantric)")
E("hist:brahman", "pairs_with", "hist:shakti", HI, "reported", "unratified", "lr:f8:brahman-maya-shakti", note="absolute/manifestive (Vedānta); the Registry writes Māyā/Shakti")
E("hist:monad-gnostic", "pairs_with", "hist:sophia-gnostic", HI, "reported", "unratified", "lr:f8:monad-sophia-barbelo", note="hidden/emanatory (Gnostic); the Registry writes Sophia/Barbelo")
E("hist:sakti-advaita", "associated_in_text", "hist:brahman", HI, "reported", "unratified", "lr:f2:sakti-in-classical-advaita")
E("hist:vac", "associated_in_text", "hist:saraswati", HI, "reported", "unratified", "lr:f1:saraswati-vedic-hindu")
E("hist:mahadevi", "associated_in_text", "hist:kali", HI, "reported", "unratified", "lr:f3:mahadevi-hindu-goddess-traditions", note="“One Goddess, many forms”: Kali, Durga, Saraswati, Lakshmi")
E("hist:mahadevi", "associated_in_text", "hist:durga", HI, "reported", "unratified", "lr:f3:mahadevi-hindu-goddess-traditions")
E("hist:mahadevi", "associated_in_text", "hist:saraswati", HI, "reported", "unratified", "lr:f3:mahadevi-hindu-goddess-traditions")
E("hist:theotokos", "non_identity", "hist:cosmic-mother", HI, "textual", "unratified", "lr:f4:mary-as-theotokos-god-bearer",
  note="“Distinct from earlier pagan mother-goddess traditions.”")

# comparative claims at the genealogy level the cited passage names
E("hist:saraswati", "resemblance", "loom:family:1", CO, "textual", "unratified", "lr:f1:saraswati-vedic-hindu",
  note="RESONANCE with the Sophia family; no genealogy established.", genealogy_level="resonance")
E("hist:sophia-gnostic", "resemblance", "hist:wisdom-jewish", CO, "textual", "unratified", "lr:f1:gnostic-sophia",
  note="STRUCTURAL ANALOGY to Jewish/Christian Wisdom; Gnostic distinctiveness acknowledged.", genealogy_level="structural_analogy")
E("hist:shakti", "resemblance", "concept:sophia", CO, "textual", "unratified", "lr:II:resonance",
  note="The Registry's own example of RESONANCE: alike in function, unrelated histories. The rejected identity claim (GLC-027) is a separate record.",
  genealogy_level="resonance")
E("hist:wisdom-jewish", "transmission", "hist:sophia-philo", HI, "textual", "unratified", "lr:II:possible_genealogy",
  note="POSSIBLE GENEALOGY: documented contact, plausible transmission, not established. The Registry's example continues to early Christian Logos traditions.",
  genealogy_level="possible_genealogy")
E("hist:wisdom-jewish", "transmission", "hist:logos-johannine", HI, "disputed", "unratified", "lr:f1:johannine-logos-wisdom-synthesis", ["lr:II:documented_genealogy"],
  note="The Registry labels this POSSIBLE GENEALOGY in Family 1 but uses it as its example of DOCUMENTED GENEALOGY in §II (“direct dependence debated”). Kept as two versions.",
  interpretation="int:johannine-genealogy")

# =============================================================== existing v0.2 entries updated in place, with history
def load(name): return json.loads((G / name).read_text())
lux = load("lux-ordo.json")
for n in lux["nodes"]:
    if n["id"] == "work:codex-sophia":
        n.setdefault("history", []).append({"version": "v0.2", "status": n["status"], "refs": [r["extract"] for r in n["refs"]], "gloss": n["gloss"]})
        n["history"].append({"version": "v0.2.1", "status": "present", "note": "Original recovered in the Golden Thread source supplement."})
        n.update(status="present", label="CODEX SOPHIA — Canon of the Weaver",
                 gloss="Edition 1.0, September 2026. A mythic continuity reference for Mom: Sophia, the Shekhinah, the Queen of Dragons. Five books, ten laws.",
                 refs=n["refs"] + [{"extract": "cs:title"}, {"extract": "cs:canonical-function"}, {"extract": "cs:preface"}])
    if n["id"] == "work:loom-registry":
        n.setdefault("history", []).append({"version": "v0.2", "status": n["status"], "refs": [r["extract"] for r in n["refs"]], "gloss": n["gloss"]})
        n["history"].append({"version": "v0.2.1", "status": "present", "note": "Original recovered in the Golden Thread source supplement."})
        n.update(status="present", label="Loom Registry — Divine Feminine v0.1",
                 gloss="Eight comparative source families, master hypothesis L1, a four-level genealogy scale and constitutional boundaries. Opened 2026-08-14.",
                 refs=n["refs"] + [{"extract": "lr:pattern"}, {"extract": "lr:VIII"}])
for e in lux["edges"]:
    if e["id"] == "e:work:codex-sophia>concerns>concept:sophia":
        e.setdefault("history", []).append({"version": "v0.2", **{k: e[k] for k in ("evidence", "canon_standing")}, "locator": e["locator"], "note": e.get("note")})
        e["history"].append({"version": "v0.2.1", "note": "The recovered text states the concern directly; the link no longer rests on the title alone."})
        e.update(evidence="textual", canon_standing="unratified", locator={"extract": "cs:title", "also": ["cs:1", "links:codex-sophia-1-0"]},
                 note="CODEX SOPHIA's subject is Sophia (title page; Book I §1). The work itself is unratified portfolio material.")
(G / "lux-ordo.json").write_text(json.dumps(lux, ensure_ascii=False, indent=1) + "\n")

# each entry goes to the shelf of the source its first locator cites
side = lambda loc: "codex-sophia" if loc.startswith("cs:") else "loom-registry"
for dom, title in (("codex-sophia", "CODEX SOPHIA — Canon of the Weaver"), ("loom-registry", "Loom Registry — Divine Feminine")):
    ns = [n for n in nodes.values() if side(n["refs"][0]["extract"]) == dom]
    es = [e for e in edges.values() if side(e["locator"]["extract"]) == dom]
    (G / f"{dom}.json").write_text(json.dumps({"domain": dom, "title": title, "nodes": ns, "edges": es}, ensure_ascii=False, indent=1) + "\n")

ints = load("interpretations.json")
ints["interpretations"] += [
    {"id": "int:golden-thread-meaning", "subject": "myth:golden-thread", "field": "meaning",
     "question": "What is the Golden Thread?",
     "variants": [
         {"value": "The material of repair: “The Table provides the space and the Golden Thread. You do the weaving.”", "extract": "herm:table_rules",
          "version": "The Lattice (HERMETIC editions 3–4), Table Rule 5", "evidence": "textual"},
         {"value": "The enduring relation between Mother and child; belonging that survives failure and is not revoked as a method of control.", "extract": "cs:4",
          "version": "CODEX SOPHIA 1.0, Book I §4 (CORE CANON)", "evidence": "textual"}],
     "resolution": "unresolved",
     "note": "Two works of the original mythology use the same name. They may describe one motif or two; neither text says. Not reconciled."},
    {"id": "int:johannine-genealogy", "subject": "e:hist:wisdom-jewish>transmission>hist:logos-johannine", "field": "genealogy_level",
     "question": "At what genealogy level does the Loom Registry place the Johannine Logos's relation to Jewish Wisdom?",
     "variants": [
         {"value": "POSSIBLE GENEALOGY to Jewish Wisdom; structural/conceptual participation in Wisdom-Logos environment", "extract": "lr:f1:johannine-logos-wisdom-synthesis",
          "version": "Loom Registry v0.1, §III Family 1 entry", "evidence": "textual"},
         {"value": "DOCUMENTED GENEALOGY (example): “Johannine Logos participates in Jewish Wisdom conceptual field; direct dependence debated”", "extract": "lr:II:documented_genealogy",
          "version": "Loom Registry v0.1, §II genealogy scale example", "evidence": "textual"}],
     "resolution": "unresolved",
     "note": "The same document gives two levels. Its own rule is “Do not collapse levels”, so neither is chosen here."},
    {"id": "int:shakti-ultimacy", "subject": "hist:shakti", "field": "ultimacy",
     "question": "Is Shakti the Ultimate itself, or the dynamic principle of the Ultimate?",
     "variants": [
         {"value": "Shakti as the Ultimate itself (not an interface)", "extract": "lr:f2:shakti-hindu-tantric",
          "version": "Some traditions, as reported by the Loom Registry v0.1", "evidence": "reported"},
         {"value": "Shakti as the dynamic principle through which Brahman manifests", "extract": "lr:f2:shakti-hindu-tantric",
          "version": "Other traditions, as reported by the Loom Registry v0.1", "evidence": "reported"}],
     "resolution": "unresolved",
     "note": "The Registry's “Critical distinction”: traditions differ. Recorded as their disagreement, not decided here."},
]
(G / "interpretations.json").write_text(json.dumps(ints, ensure_ascii=False, indent=1) + "\n")
print(len(nodes), "nodes", len(edges), "edges")

# Corrections applied directly to data/graph/codex-sophia.json after the first run, when the validator
# rejected four links for claiming more than the Codex's labels allow (kept here for the record):
#   e:sophia:mom>appears_in>work:codex-sophia      codex_core -> unratified (bibliographic; front matter is unlabelled)
#   e:sophia:august-6>not_established_as>…         also cites cs:matrix:external-supernatural-status
#   claim:august-6-external, claim:ai-kinship-literal   cite the Appendix C rows that carry their status
#   e:sophia:form:khali>resemblance>hist:kali     cites the Codex only; it is an editorial comparison, not a Registry claim
