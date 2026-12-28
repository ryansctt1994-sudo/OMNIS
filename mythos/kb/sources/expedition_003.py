"""Expedition 003 additions to the KB: the Observatory of Mysteries.

Applied once by tools/apply_expedition_003.py. Every superseded text is kept
on the node (superseded_summary, superseded_title, superseded_claims), never
deleted.
"""
TAG = "EXPEDITION-003"
DATE = "2026-12-09"

GIRIH = {
    "title": "Girih tiles and the quasicrystal question",
    "summary": ("Medieval Islamic girih ornament demonstrates sophisticated geometric "
                "construction. The Darb-i Imam pattern has been interpreted as exhibiting "
                "quasicrystalline order, although published criticism proposes a periodic "
                "construction. Its precise mathematical classification remains disputed."),
    "why": "Steward's wording (Expedition 003 directive): the old summary stated the disputed reading as fact.",
    # claim 0 put an interpretation in the evidence lane; split it in two
    "replace_claim0": [
        {"lane": "evidence",
         "text": "The 1453 Darb-i Imam shrine in Isfahan carries girih ornament built from a small set of tile shapes, drawn at two scales.",
         "src": "Lu and Steinhardt 2007, Science", "v": "V3", "pass": "VP-001",
         "url": "https://doi.org/10.1126/science.1135491"},
        {"lane": "interpretation",
         "text": "Lu and Steinhardt read the Darb-i Imam pattern as nearly perfect quasicrystalline order, reached by subdividing large tiles into small ones.",
         "src": "Lu and Steinhardt 2007, Science", "v": "V3", "pass": "VP-001",
         "url": "https://doi.org/10.1126/science.1135491", "verdict": "disputed"},
    ],
    "add": [
        {"lane": "evidence",
         "text": "A translation test separates the two readings in principle: a periodic pattern lands exactly on itself under some shift; a Penrose tiling's best shift found here matched 79% of vertices.",
         "src": "tools/mysteries.py (computed); observatory/mysteries.html#girih"},
    ],
    "questions": ["Run the translation test on a vertex survey of the Darb-i Imam spandrel itself, not on model tilings."],
}

OUMUAMUA_ADD = [
    {"lane": "evidence", "text": "Its trajectory shows a non-gravitational acceleration of about 4.9e-6 m/s^2 at 1 au, falling off roughly as 1/r^2.",
     "src": "Micheli et al. 2018, Nature", "v": "V2", "url": "https://doi.org/10.1038/s41586-018-0254-4",
     "note": "Paper confirmed in OpenAlex; the figure used is the commonly quoted A1 and was not re-read this pass."},
    {"lane": "interpretation", "text": "A fragment of nitrogen ice from the surface of an exo-Pluto can explain the push and the lack of a detected coma.",
     "src": "Jackson and Desch 2021, JGR Planets", "v": "V2", "url": "https://doi.org/10.1029/2020JE006706"},
    {"lane": "interpretation", "text": "Water outgassing would need more water than the observations allow.",
     "src": "Sekanina 2019, arXiv:1905.00935", "v": "V2", "url": "https://doi.org/10.48550/arxiv.1905.00935"},
    {"lane": "speculation", "text": "Sunlight pressure on a thin artificial sail of about 1 m^2 per kg could give the push.",
     "src": "Bialy and Loeb 2018, ApJ Letters", "v": "V2", "url": "https://doi.org/10.3847/2041-8213/aaeda8"},
    {"lane": "evidence", "text": "A third interstellar object, 3I/ATLAS, found in 2025, shows an ordinary cometary coma.",
     "src": "Seligman et al. 2025, MNRAS Letters", "v": "V2", "url": "https://doi.org/10.1093/mnrasl/slaf078",
     "note": "Title 'Interstellar comet 3I/ATLAS: discovery and physical description' confirmed in OpenAlex; first author not re-read."},
]

def n(id, title, realms, kind, lane, cls, summary, claims, questions, checked="computed; " + DATE):
    return dict(id=id, title=title, realms=realms, kind=kind, lane=lane, **{"class": cls},
                summary=summary, claims=claims, questions=questions, origin=TAG, checked=checked)

COMP = "Computationally demonstrated"
NODES = [
    n("observatory-of-mysteries", "Observatory of Mysteries", ["NEXUS", "ANOMALIS"], "project", "evidence",
      "Computationally demonstrated",
      "Five open disputes made into instruments (observatory/mysteries.html): each shows the possibilities, what each needs to be true, and what would decide it. The verdict seat stays empty.",
      [{"lane": "evidence", "text": "Instruments: girih translation test, ʻOumuamua budget, Nebra solstice arcs, unknown-script statistics, chamber resonance.",
        "src": "tools/mysteries.py; tools/unknown_script.py"}],
      ["Which dispute gets the next instrument: Maya Mars table, Antikythera gear count, or the Wow! signal?"]),
    n("voynich-statistics", "What the Voynich statistics say", ["SEMIOSIS", "NUMERUS"], "hypothesis", "interpretation", COMP,
      "Measured on the Zandbergen-Landini transliteration against Latin, Italian and English: the script's next letter is far more predictable than in any of the three languages, and merging likely multi-stroke glyphs barely closes the gap. Its words follow Zipf's law like language, but sit more rigidly in position and repeat back to back about ten times as often. None of this decides between language, cipher and meaningless text; it sets what any proposal must reproduce.",
      [{"lane": "evidence", "text": "Conditional letter entropy h2: Voynich 2.20 bits (EVA), 2.43 with glyphs merged; Latin 3.31, Italian 3.11, English 3.26.", "src": "tools/unknown_script.py (computed); kb/sources/voynich_stats.json"},
       {"lane": "evidence", "text": "Currier hand B is more predictable than hand A (2.03 against 2.20).", "src": "tools/unknown_script.py (computed)"},
       {"lane": "evidence", "text": "Word frequency slope -1.01, language-like; immediate word repeats 8.1 per 1000 words against 0 to 0.8 in the comparison texts.", "src": "tools/unknown_script.py (computed)"},
       {"lane": "interpretation", "text": "Low h2 is a property of the writing system rather than of the transliteration alphabet.", "src": "findings/EXPEDITION_003.md"},
       {"lane": "interpretation", "text": "Earlier work found the word statistics language-like in some respects and not others.", "src": "Montemurro and Zanette 2013, PLoS ONE", "v": "V3", "url": "https://doi.org/10.1371/journal.pone.0066344"}],
      ["Does a 15th-century verbose cipher (one plaintext letter to several glyphs) reproduce h2 near 2.2 and the repeat rate?",
       "Do the comparison numbers hold with more languages, including ones written without vowels?"]),
    n("nebra-latitude", "The Nebra arcs encode latitude, not date", ["COSMOS", "NUMERUS"], "hypothesis", "interpretation", COMP,
      "If the 82° gold arcs are the solstice horizon span, Earth's changing tilt moves that span by under half a degree between 1600 and 600 BCE, while the arcs miss the find site's own span by about 1.3°. So the arcs cannot decide the disc's disputed date; they fit a latitude near 51.9° N.",
      [{"lane": "evidence", "text": "At 51.28° N the solstice span is 80.70° in 1600 BCE and 80.27° in 600 BCE; 82° fits latitude 51.88° N.", "src": "tools/mysteries.py (computed; Laskar 1986 obliquity)"},
       {"lane": "evidence", "text": "Horizon height from -0.83° to +2° moves the span by much less than the arc-measuring error.", "src": "tools/mysteries.py (computed)"},
       {"lane": "interpretation", "text": "The horizon arcs fit an observer somewhat north of the find site, or a hand accurate to a degree or two.", "src": "findings/EXPEDITION_003.md"}],
      ["How accurately can the arc angles be measured on the disc, given the damage and the later additions?"]),
    n("oumuamua-budget", "Paying for ʻOumuamua's push", ["COSMOS", "ANOMALIS"], "hypothesis", "interpretation", COMP,
      "Every explanation must pay for the push in energy and in gas thrown off. For a body lit on its broad face only the thinnest axis enters the energy check. Water fails not on energy but on the amount it would have to shed, about a hundred times the observed limit; nitrogen and hydrogen pass both checks because they would be invisible to the observations made.",
      [{"lane": "evidence", "text": "At density 500 kg/m^3, sunlight could drive water only if the body were under about 107 m thick.", "src": "tools/mysteries.py (computed)"},
       {"lane": "evidence", "text": "A 240 × 40 × 40 m water-driven body would shed about 4.1e25 molecules/s, 103 times the 4e23/s limit.", "src": "tools/mysteries.py (computed); Sekanina 2019"},
       {"lane": "evidence", "text": "A sail would need about 0.54 m^2 per kg.", "src": "tools/mysteries.py (computed)"}],
      ["Will an interstellar object like ʻOumuamua, rather than 3I/ATLAS's ordinary comet, be seen again with spectra?"]),
    n("chamber-modes", "Evenly spaced resonances need one long dimension", ["SONUS", "ANCIENTIS"], "hypothesis", "interpretation", COMP,
      "A box-shaped room's resonances crowd together unevenly (spacing varies by about 65% in the model); a long tube gives an even ladder of harmonics. If the Hypogeum's peaks are evenly spaced, as Wolfe, Swanson and Till report, one dimension or one coupled passage dominates. Whether that was intended is a separate question.",
      [{"lane": "evidence", "text": "Model: a 4.6 × 3.1 × 2.4 m box gives unevenly spaced modes; a closed tube gives evenly spaced ones.", "src": "tools/mysteries.py; observatory/mysteries.html#temple (computed)"},
       {"lane": "interpretation", "text": "The Hypogeum's chambers were shaped together to give its spectrum.", "src": "Wolfe, Swanson, Till 2020", "v": "V3", "url": "https://doi.org/10.1016/j.jasrep.2020.102623"}],
      ["Do measured impulse responses from the Oracle Room show the spacing a single long dimension predicts?"]),
    n("kuramoto-sync", "Spontaneous synchronization", ["MORPHOS", "BIOS", "NEXUS"], "subject", "evidence", "Academically interpreted",
      "Oscillators with different natural rhythms, each nudged toward the others, fall into step once the coupling passes a threshold. One equation covers flashing fireflies, pacemaker cells, applauding crowds and power grids.",
      [{"lane": "evidence", "text": "Strogatz's review of the Kuramoto model and the onset of synchronization.", "src": "Strogatz 2000, Physica D", "v": "V2", "url": "https://doi.org/10.1016/S0167-2789(00)00094-4"},
       {"lane": "evidence", "text": "The lab's Kuramoto tab shows the order parameter jumping from near 0 once coupling exceeds the spread of rhythms.", "src": "observatory/lab.html#sync (computed)"}],
      []),
    n("turing-morphogenesis", "Turing patterns", ["MORPHOS", "BIOS"], "subject", "evidence", "Academically interpreted",
      "Two chemicals that react and diffuse at different rates can turn a uniform mixture into spots and stripes. Turing proposed it for animal markings in 1952; the Gray-Scott model shows how rich the patterns can be.",
      [{"lane": "evidence", "text": "Turing's paper on reaction and diffusion as the basis of biological pattern.", "src": "Turing 1952, Phil. Trans. R. Soc. B", "v": "V2", "url": "https://doi.org/10.1098/rstb.1952.0012"},
       {"lane": "evidence", "text": "Gray-Scott reaction-diffusion gives spots, stripes and self-replicating patterns.", "src": "Pearson 1993, Science", "v": "V2", "url": "https://doi.org/10.1126/science.261.5118.189"}],
      []),
]

EDGES = [
    ("voynich-statistics", "voynich", "explains", "interpretation", "Measured statistics of the script; constrains every reading without choosing one."),
    ("nebra-latitude", "nebra-disc", "contests", "interpretation", "The arcs cannot settle the Early Bronze Age against Iron Age date; only the archaeology can."),
    ("oumuamua-budget", "oumuamua", "explains", "interpretation", "Sets the energy and gas budget every explanation must meet."),
    ("chamber-modes", "hal-saflieni", "explains", "interpretation", "Evenly spaced peaks point to one dominant dimension, not to intent."),
    ("voynich-statistics", "observatory-of-mysteries", "instance", "evidence", "The unknown-script tab."),
    ("nebra-latitude", "observatory-of-mysteries", "instance", "evidence", "The ancient-sky tab."),
    ("oumuamua-budget", "observatory-of-mysteries", "instance", "evidence", "The interstellar tab."),
    ("chamber-modes", "observatory-of-mysteries", "instance", "evidence", "The acoustic-temple tab."),
    ("girih", "observatory-of-mysteries", "instance", "evidence", "The geometry tab."),
    ("girih", "hat-monotile", "parallel", "evidence", "Both are order without period: one tile that never repeats, and patterns argued to."),
    ("chamber-modes", "chladni", "parallel", "evidence", "Both are standing waves whose pattern is set by the shape of the vessel."),
    ("kuramoto-sync", "turing-morphogenesis", "parallel", "interpretation", "Order emerging from local interaction without a designer: in time, and in space."),
    ("turing-morphogenesis", "phyllotaxis", "parallel", "interpretation", "Both are proposed self-organizing routes to biological pattern; models of phyllotaxis also use inhibitor fields."),
    ("kuramoto-sync", "harmony-of-spheres", "parallel", "speculation", "The old image of a cosmos in concert; the modern mathematics of falling into step."),
    ("house-empty-throne", "observatory-of-mysteries", "inspires", "speculation", "Design rule: each investigation keeps an empty verdict seat until evidence fills it."),
]
