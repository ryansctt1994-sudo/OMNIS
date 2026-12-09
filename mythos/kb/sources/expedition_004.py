"""Expedition 004 additions to the KB. Applied by tools/apply_expedition_004.py.
Superseded titles, summaries and claims stay on their nodes, marked with TAG."""
TAG = "EXPEDITION-004"
DATE = "2026-12-09"
WOLFE_URL = "https://arxiv.org/abs/2010.13697"

# node id -> changes. "title"/"summary" supersede (old text kept); "why" says why.
# "claims_add" appends; "claims_replace" maps old claim text -> new claim (old kept).
CHANGES = {
    "chamber-modes": {
        "title": "The Hypogeum's peaks step by whole tones",
        "summary": ("The nine prominent peaks Wolfe, Swanson and Till measured (37 to 93 Hz) are evenly spaced in "
                    "ratio, each step close to a whole tone, not evenly spaced in Hz: an equal-ratio ladder fits "
                    "them about four times better. No single simple shape gives that, since a box is uneven and a "
                    "long passage's harmonics are even in Hz. Random peaks rarely line up so evenly, but if the full "
                    "spectrum holds some 40 candidate peaks, an analyst could pick an even set about one time in five. "
                    "Counting the peaks would decide between design and selection."),
        "why": ("Expedition 003 read 'evenly spaced' as equal steps in Hz and inferred one long dimension. Reading "
                "the paper (arXiv 2010.13697) showed the steps are equal in ratio, a whole-tone-like scale."),
        "claims_replace": {
            "Model: a 4.6 × 3.1 × 2.4 m box gives unevenly spaced modes; a closed tube gives evenly spaced ones.": {
                "lane": "evidence",
                "text": "Model: a 4.6 × 3.1 × 2.4 m box gives unevenly spaced modes; a closed tube gives modes evenly spaced in Hz, whose ratios shrink (2:1, 3:2, 4:3...).",
                "src": "tools/mysteries.py; observatory/mysteries.html#temple (computed)"},
        },
        "claims_add": [
            {"lane": "evidence", "text": "Prominent measured peaks of the middle level: 37.2, 41.0, 46.1, 50.4, 57.1, 64.3, 72.7, 81.8 and 92.5 Hz.",
             "src": "Wolfe, Swanson, Till 2020 (read in arXiv 2010.13697, section 3)", "v": "V3", "url": WOLFE_URL},
            {"lane": "evidence", "text": "Consecutive ratios run 1.09 to 1.13 (a whole tone is 1.12); steps in Hz grow from 3.8 to 10.7. Best equal-ratio ladder misses by 0.66 Hz RMS, best equal-step ladder by 2.86 Hz.",
             "src": "tools/mysteries.py (computed)"},
            {"lane": "evidence", "text": "Chance that the seven interior peaks nearest an even ratio ladder are as even as measured, among k random peaks in the band: 0.2% (k=15), 0.9% (20), 7% (30), 18% (40).",
             "src": "tools/mysteries.py pick_chance (computed)"},
            {"lane": "interpretation", "text": "The whole-tone spacing is unlikely to be coincidental and suggests the spectrum held cultural significance.",
             "src": "Wolfe, Swanson, Till 2020", "v": "V3", "url": WOLFE_URL},
        ],
        "questions_add": ["How many local peaks does the full measured spectrum hold between 37 and 93 Hz?"],
    },
    "hal-saflieni": {
        "claims_add": [
            {"lane": "evidence", "text": "Wolfe et al. cite earlier measurements of resonances at 70 and 82 Hz; their own prominent peaks run from 37.2 to 92.5 Hz. The paper reports no peak at 110 Hz.",
             "src": "Wolfe, Swanson, Till 2020, citing Debertolis et al. 2015 and Reznikoff 2014", "v": "V3", "url": WOLFE_URL},
            {"lane": "evidence", "text": "A peer-reviewed archaeoacoustic study of the Hypogeum preceded the 2020 paper.",
             "src": "Till 2017, Antiquity 91: 74-89", "v": "V2", "url": "https://doi.org/10.15184/aqy.2016.258"},
        ],
    },
    "oumuamua": {
        "claims_add": [
            {"lane": "evidence", "text": "Non-gravitational acceleration detected at 30 sigma; a radial term falling as r^-2 or r^-1 fits all the astrometry. The authors rule out radiation pressure, drag and several geometric effects, and find comet-like outgassing physically viable.",
             "src": "Micheli et al. 2018, Nature (abstract)", "v": "V3", "url": "https://doi.org/10.1038/s41586-018-0254-4"},
        ],
    },
    "voynich-statistics": {
        "claims_add": [
            {"lane": "evidence", "text": "Verbose ciphers of Caesar's Latin (1-3 glyphs per letter, 20 keys) reach h2 2.25-2.56 and rigidity 0.81-0.87, Voynich-like, but words of 10.6-14.9 glyphs against 5.0, and almost no doubled words (0-0.07 per 1000).",
             "src": "tools/cipher_lab.py (computed); kb/sources/cipher_lab.json"},
            {"lane": "evidence", "text": "Of 135 shorter verbose ciphers of Latin, Italian and English, 1 reached h2 at most 2.3 with mean word at most 6.5 glyphs, and it missed the rigidity (0.69) and the doubled words (1.0 per 1000).",
             "src": "tools/cipher_lab.py tradeoff (computed)"},
            {"lane": "evidence", "text": "Table-and-grille gibberish gets the word length but almost no word occurs once (hapax share 0-0.004 against 0.72), and it doubles words only when built to.",
             "src": "tools/cipher_lab.py (computed)"},
            {"lane": "interpretation", "text": "Doubled words together with a rich vocabulary are the hardest pair for any tested procedure: a cipher of real text keeps the vocabulary but never doubles; a table doubles only if told to, with a tiny vocabulary.",
             "src": "EXPEDITION_004.md"},
        ],
    },
}

def node(id, title, realms, kind, lane, cls, summary, claims, questions, checked=f"{TAG} {DATE}"):
    return dict(id=id, title=title, realms=realms, kind=kind, lane=lane, **{"class": cls}, summary=summary,
                claims=claims, questions=questions, origin=TAG, checked=checked)

NODES = [
    node("cosmologies-map", "Map of Cosmologies", ["MYTHOS", "NEXUS"], "project", "tradition", "Academically interpreted",
         "Twelve traditions against eight creation motifs, each mark resting on a named passage (observatory/cosmologies.html). 14 of 30 passages read in the edition named; the rest cited and queued.",
         [{"lane": "tradition", "text": "Ymir's flesh becomes the earth, his blood the ocean, his skull the sky.", "src": "Gylfaginning ch. 8, Anderson tr.", "v": "V3", "url": "https://www.gutenberg.org/ebooks/18947"},
          {"lane": "tradition", "text": "From Purusha the Moon was born of his mind, the Sun of his eye, the sky of his head.", "src": "Rigveda 10.90.13-14, Griffith", "v": "V3", "url": "https://archive.org/details/india.history.resource.112166"},
          {"lane": "tradition", "text": "A duck's golden eggs break and their fragments become the vault of heaven, the sun and the moon.", "src": "Kalevala, Rune I, Crawford tr.", "v": "V3", "url": "https://www.gutenberg.org/ebooks/5186"},
          {"lane": "interpretation", "text": "Shared motifs across Eurasia and the Americas descend from very old story lines.", "src": "Witzel 2012, The Origins of the World's Mythologies", "v": "V2", "url": "https://doi.org/10.1093/acprof:oso/9780195367461.001.0001", "verdict": "disputed"}],
         ["Which arbitrary motifs (the diving animal, the churning rod) map as continuous regions in a systematic motif index?"]),
    node("fractal-coastline", "Fractal coastlines", ["MORPHOS", "NUMERUS"], "subject", "evidence", "Academically interpreted",
         "A coast measured with a shorter ruler comes out longer, as a power of the ruler. Mandelbrot read the power as a dimension between 1 and 2. The lab measures it live and recovers the Koch curve's exact log 4 / log 3 to about 0.02.",
         [{"lane": "evidence", "text": "Statistical self-similarity and fractional dimension of coastlines, from Richardson's data.", "src": "Mandelbrot 1967, Science", "v": "V2", "url": "https://doi.org/10.1126/science.156.3775.636"},
          {"lane": "evidence", "text": "The ruler method in the lab measures the Koch curve at 1.241 against the exact 1.262, and random coasts built to 1.05, 1.25 and 1.45 at 1.06, 1.28 and 1.44.", "src": "observatory/lab.html#fractal (computed)"},
          {"lane": "interpretation", "text": "Some African village layouts and textiles were designed with self-similar scaling.", "src": "Eglash 1999, African Fractals", "v": "V1"},
          {"lane": "speculation", "text": "Self-similarity is the 'as above, so below' of the hermetic tradition.", "src": "OMNIS speculation"}],
         []),
]

EDGES = [
    ("chamber-modes", "convergent-scales", "parallel", "interpretation", "Both concern whole-number ratios heard as scales; a whole-tone ladder is one more way of dividing the octave."),
    ("world-tree", "cosmologies-map", "instance", "tradition", "The world-tree column of the map."),
    ("tiamat", "cosmologies-map", "instance", "tradition", "The Babylonian row: a body becomes the world."),
    ("chaoskampf", "cosmologies-map", "parallel", "interpretation", "The combat myth often opens a cosmogony; the map records the cosmogony motifs, the combat node the fight."),
    ("fractal-coastline", "phyllotaxis", "parallel", "evidence", "Two kinds of natural order computed in the lab: self-similar roughness, and the golden-angle spiral."),
    ("fractal-coastline", "emerald-tablet", "parallel", "speculation", "'As above, so below' read as self-similarity across scales; a modern reading, not the text's meaning."),
    ("house-empty-throne", "cosmologies-map", "inspires", "speculation", "Design rule: no explanation of the shared motifs is enthroned."),
]
