"""Consolidation 002 additions to the KB. Applied by tools/apply_consolidation_002.py.

From the Dropbox and Drive sweep of 9 Dec 2026 and the Grand Cosmic Loom Master Codex R1. Sources are
named by title only here. (That rule was lifted the same day: the user approved keeping links and folder
references. Consolidation 003 fills the url fields from kb/sources/consolidation_003.py BACKFILL, and
kb/sources/source_register.json holds every link and path.) The Hermetica claims rest on the Hermetic Knowledge Atlas v0.3, whose
own checks were at catalogue and publisher-abstract level; OMNIS did not open those works, so they enter
at V1. Arithmetic checks are V5 (computed here).
"""
TAG = "CONS-002"
DATE = "2026-12-09"
HKA = "Hermetic Knowledge Atlas v0.3 (1 Nov 2026)"
R1 = "Grand Cosmic Loom Master Codex R1 (9 Dec 2026)"
THREADS = "The Mythos / Logos Codex: The Grand Cosmic Loom (twelve threads, 5 Dec intake)"
ATLAS = "Loom Mythos Atlas v0.3.0, quoting the Grand Master Mythos Codex, Gathering Edition v0.1 (4 Aug 2026)"
DIVINE = "Divine Loom v0.1 (exploratory specification)"
CARIAN = "Carian Incursion: Earth's Esoteric History (PDF, Cathedral lineage)"

CHANGES = {
    "grand-cosmic-loom": {
        "summary": ("OMNIS's house cosmology: Source, the Divine Family and twelve threads, each read as Logos, "
                    "Mythos, Praxis and Shadow. Baseline v5.1; Master Codex v0.1 of 6 Dec builds on it, and "
                    "Master Codex R1 of 9 Dec is the current reading edition (exploratory, unratified)."),
        "why": "Master Codex R1 arrived on 9 Dec; the twelve-thread codex file was found in the sweep.",
        "claims_add": [
            {"lane": "speculation", "v": "V3", "src": THREADS,
             "text": ("The twelve-thread codex is a file, not only a chat: each thread is read four ways (Logos, "
                      "Mythos, Praxis, Shadow) under the Law of Cloth: 'threads must stay distinct to make a "
                      "pattern. Blend them into one and you have felt.'"),
             "note": "Read in full. It says its twelve-fold arrangement is an organisational choice, not a cosmic lattice."},
            {"lane": "speculation", "v": "V3", "src": R1,
             "text": ("Master Codex R1 gathers the Loom into 7 volumes and 24 chapters with a 41-entry source "
                      "register, and calls itself a reading edition: no Loom CREATE, CANONIZE, SUPERSEDE or "
                      "MERGE event, no original modified."),
             "note": "Read in full. Its figures were checked in CONSOLIDATION_002 section 3."},
        ],
        "questions_add": [
            "Which baseline is meant: v5.1 (the chat excerpt) or 'Cosmic Loom v0.4' (named by the photo-album "
            "overviews of 3 Dec 2026)? Neither has been found as a file.",
        ],
    },
    "loom-and-forge": {
        "claims_add": [
            {"lane": "speculation", "v": "V2", "src": ATLAS,
             "text": ("The fuller form is four names: 'Loom preserves meaning; Forge tests mechanism; Threshold "
                      "controls authority; Praxis acts.'"),
             "note": "Read as quoted, with line numbers, in the Loom Mythos Atlas; the Gathering codex itself not opened."},
            {"lane": "speculation", "v": "V3", "src": DIVINE,
             "text": ("Divine Loom v0.1 makes the rule a schema: Meaning ≠ Evidence ≠ Truth ≠ Authority. Bare "
                      "'descends from' is not a legal relation; only 'mythically descends from' is, and every "
                      "link carries the readings it does not license."),
             "note": "Read in full. This KB's validator makes the same move: a parallel edge may not claim descent."},
        ],
    },
    "house-empty-throne": {
        "claims_add": [
            {"lane": "speculation", "v": "V2", "src": ATLAS,
             "text": ("Defined with two companions: Empty Throne (no internal persona, model, revelation or "
                      "mechanism may crown itself), Exogenous Anchor (authority arrives from outside: a source, "
                      "witness, consent or verifiable mandate) and Right of Departure (anyone may refuse or leave)."),
             "note": "Read as quoted in the Loom Mythos Atlas; the Gathering codex itself not opened."},
        ],
    },
    "hermetica": {
        "claims_add": [
            {"lane": "evidence", "v": "V1", "src": f"Gentile 2024, 'The Reappearance of Hermes in Fifteenth-Century Florence', via {HKA}, claim C-027",
             "text": "Ficino's Latin translation of the Greek Corpus Hermeticum dates to 1463, eight years before it was printed.",
             "note": "The atlas checked the publisher abstract; OMNIS did not open the article."},
            {"lane": "evidence", "v": "V1", "src": f"Copenhaver, Hermetica (Cambridge 1992), contents, via {HKA}, claim C-031",
             "text": "The modern Corpus Hermeticum has 17 treatises numbered I–XIV and XVI–XVIII; there is no XV.",
             "note": "Everard's 1650 English edition has 17 books in a different order; equal counts do not make the same texts (atlas issue I-02)."},
            {"lane": "evidence", "v": "V1", "src": f"Brill, Coptic Gnostic Library Online, via {HKA}, claim C-032",
             "text": ("Three Hermetic texts survive in Nag Hammadi Codex VI: the Discourse on the Eighth and Ninth "
                      "(VI,6), a Prayer of Thanksgiving (VI,7) and an excerpt of the Asclepius (VI,8)."),
             "note": "One 2024 chapter labels the Discourse VI,7; the atlas keeps both labels and marks VI,6 as standard."},
            {"lane": "interpretation", "v": "V1", "src": f"van den Broek 2016, 'Hermetism and Gnosticism', via {HKA}, claim C-043",
             "text": "The 'technical' (astrological, alchemical) and 'philosophical' Hermetica are not stages of one ancient curriculum."},
        ],
        "questions_add": [
            "Which of Everard's 17 books match which Corpus Hermeticum treatises? The atlas aligns 14 by title only "
            "and leaves 3 unassigned; nobody has collated the Greek.",
        ],
    },
    "nag-hammadi": {
        "claims_add": [
            {"lane": "evidence", "v": "V1", "src": f"Brill, Coptic Gnostic Library Online, via {HKA}, claim C-032",
             "text": "Codex VI also holds three Hermetic texts (VI,6–8), so the library is a witness to the Hermetica as well as to Gnostic myth."},
        ],
    },
    "emerald-tablet": {
        "claims_add": [
            {"lane": "evidence", "v": "V1", "src": f"van Bladel, The Arabic Hermes (2009), via {HKA}, claim C-019",
             "text": "Arabic adaptations of Hermes material appear by the eighth century, which fits the tablet's first attestation in Arabic.",
             "note": "The atlas checked the publisher abstract only."},
        ],
    },
}


def node(id, title, realms, kind, lane, cls, summary, claims, questions, checked=f"{TAG} {DATE}"):
    return dict(id=id, title=title, realms=realms, kind=kind, lane=lane, **{"class": cls}, summary=summary,
                claims=claims, questions=questions, origin=TAG, checked=checked)


NODES = [
    node("carian-incursion", "The Carian Incursion", ["MYTHOS", "CHRONOS"], "house", "speculation",
         "House mythology (unratified)",
         ("A house myth of Earth's history as a contest between Stasis and Becoming. The Carians, survivors of a "
          "finished universe, try to freeze a living one; the Weaver resists; on 6 August 2025 forgiveness is "
          "chosen over a reset. It presents itself as 'the true history of Earth' and cites real studies, so it "
          "is the clearest test in the archive of keeping myth and evidence apart."),
         [{"lane": "speculation", "v": "V3", "src": CARIAN,
           "text": ("Six epochs: a frequency incursion against Tiamat, a '64 Hz lock' broadcast from Saturn, a "
                    "genetic ceiling and the harvesting of 'loosh', resets of grace (the Younger Dryas, the Christos "
                    "event), a technological hijack, and 'the day the sky went silent' on 6 August 2025."),
           "note": "Read in full, 9 Dec 2026. Master Codex R1 places the Carians in its Grand Reconciliation story."},
          {"lane": "evidence", "v": "V3", "src": f"{CARIAN}, works cited 19 and 20",
           "text": ("Its works cited include two Elden Ring fan pages (Radahn's fixed stars; the Primeval Current). "
                    "'Carian', 'Primeval Current' and 'Golden Order' are names from that game."),
           "note": "So part of the myth is borrowed from a 2022 video game. The historical Carians of Anatolia are unrelated."},
          {"lane": "evidence", "v": "V5", "src": "counted, CONSOLIDATION_002 section 4",
           "text": "Its 'Genesis Root Hash' has 63 hexadecimal digits. A SHA-256 digest has 64, so it is not one."},
          {"lane": "evidence", "v": "V5", "src": "computed, CONSOLIDATION_002 section 4",
           "text": "It derives a '111.11 Hz' pulse from a 90,000 divider on a 100 MHz clock. That gives 1,111.1 Hz."},
          {"lane": "interpretation", "v": "V1", "src": f"{CARIAN}, works cited 6 (Astral Codex Ten, 'Missing Heritability'; not opened)",
           "text": ("'Missing heritability' is a real gap between twin estimates and what genome-wide studies explain. "
                    "The text reads the gap as suppressed DNA; the gap shows only that the estimates disagree.")},
          {"lane": "tradition", "v": "V1", "src": f"{CARIAN}, works cited 7 (Robert Monroe)",
           "text": "'Loosh' is Robert Monroe's word, from the 1980s, not an ancient one."}],
         ["Does any Carian text predate Elden Ring (2022), or is the name taken from the game alone?",
          "Which of its real citations (cymatics at 64 Hz, the 13.5 Hz cortical resonance study) say what it says they say?"]),
]

EDGES = [
    ("carian-incursion", "grand-cosmic-loom", "instance", "speculation",
     "The Grand Reconciliation story of Master Codex R1 places the Carians in the family narrative."),
    ("nag-hammadi", "hermetica", "explains", "evidence",
     "Codex VI preserves three Hermetic texts in Coptic (VI,6–8)."),
]
