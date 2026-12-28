"""Verification pass VP-001 (9 Dec 2026): what was opened, and what it showed.

Each entry is keyed by node id. For each claim index:
  v        level reached this pass (V0 nothing located; V1 source located,
           content not seen; V2 source and its title/abstract confirm the work
           exists and is about this; V3 the claim's content was read in the
           source; V5 computed or independently cross-checked)
  url      what was opened
  note     what it showed, briefly
  verdict  "disputed" or "unsupported" when the source contests the claim
  replace  {text, src, lane}: corrected claim; the old one is kept as superseded
'add' lists new claims found during the pass; 'house' marks house works,
whose check is only that the archive record exists.
`python3 mythos/tools/apply_verification.py` turns this into
verification_001.json and merges it into the knowledge base.
"""

PASS = "VP-001"
DATE = "2026-12-09"

OA = "https://api.openalex.org/works?search="  # bibliographic lookups
ETCSL_INANNA = "https://etcsl.orinst.ox.ac.uk/section1/tr141.htm"
KING = "https://archive.org/details/the-seven-tablets-of-creation.-vol.-1"
GRIFFITH = "https://archive.org/details/in.ernet.dli.2015.104118"
BELLOWS = "https://www.gutenberg.org/ebooks/73533"
ANDERSON = "https://www.gutenberg.org/ebooks/18947"
EVELYN_WHITE = "https://www.gutenberg.org/ebooks/348"
UPANISHADS = "https://www.gutenberg.org/ebooks/3283"
REP_X = "https://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.01.0168:book=10:section=617c"
TIMAEUS = "https://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.01.0180:text=Tim.:section=39d"
APJOHN = "http://www.gnosis.org/naghamm/apocjn-long.html"
HAGIGAH = "https://www.sefaria.org/Chagigah.15a"
NEWTON_SALE = "https://www.newtonproject.ox.ac.uk/history-of-newtons-papers/sotheby-sale"
BIGEAR = "http://www.bigear.org/wow.htm"
BEINECKE = "https://beinecke.library.yale.edu/collections/highlights/voynich-manuscript"
LUX = "LUX ORDO OS repository (branch claude/lux-ordo-os-v1.0.0 of this repo)"


def doi(d):
    return "https://doi.org/" + d


V = {
    "chaoskampf": {"claims": {
        0: dict(v="V3", url=KING, note="Tablet IV 137-138 (King 1902): 'He split her up like a flat fish into two halves; one half of her he stablished as a covering for heaven.'"),
        1: dict(v="V1", note="KTU 1.2 and 1.5 not opened this pass."),
        2: dict(v="V3", url=GRIFFITH, note="Griffith RV 1.32.1-2: 'He slew the Dragon, then disclosed the waters'."),
        3: dict(v="V2", url=doi("10.1515/znth-2015-0005"), note="Gunkel's Schöpfung und Chaos (1895) confirmed by Morrow 2014; the book itself not opened."),
        4: dict(v="V2", url=doi("10.1093/oso/9780195085952.001.0001"), note="Book confirmed (OUP 1995): reconstructs Indo-European poetic formulae; the serpent formula itself not read this pass."),
    }},
    "tiamat": {"claims": {
        0: dict(v="V3", url=KING, note="Tablet IV 137-138 gives the heaven half; the earth half is in Tablet V, recovered after King's edition.",
                replace=dict(text="Slain by Marduk, who splits her 'like a flat fish into two halves'; one half becomes the covering of heaven (Tablet IV). The making of earth from her body follows in Tablet V.",
                             src="Enuma Elish IV 137-138 (King 1902); Tablet V")),
    }},
    "vritra": {"claims": {0: dict(v="V3", url=GRIFFITH, note="Griffith RV 1.32: Indra slays the Dragon (Ahi/Vritra) and frees the waters.")}},
    "cosmic-hunt": {"claims": {
        0: dict(v="V1", note="Berezkin's catalogue not reached this pass."),
        1: dict(v="V2", url=OA + "cosmic+hunt+berber+sky", note="d'Huy 2013 abstract: phylogenetic trees support Palaeolithic diffusion; the 'before the Americas' dating is in the paper, not the abstract."),
    }},
    "flood-tablets": {"claims": {0: dict(v="V1", note="Tigay 1982 not reached."), 1: dict(v="V1")}},
    "weavers-of-fate": {"claims": {
        0: dict(v="V3", url=REP_X, note="Hesiod names the three (Theogony 218, 905) without roles. Plato gives them past, present and future and the spindle. 'Spinner' and 'Allotter' are their names' meanings; the shears are a later image, which Evelyn-White's note gives in Milton's words.",
                replace=dict(text="Hesiod names Clotho, Lachesis and Atropos. In Plato's Myth of Er they sing what was, is and will be, and turn the spindle of Necessity. Their names mean Spinner, Allotter and Unturnable; Atropos's shears are a later image.",
                             src="Hesiod, Theogony 218, 905 (Evelyn-White); Plato, Republic X 617c")),
        1: dict(v="V3", url=BELLOWS, note="Bellows: 'Mightily wove they the web of fate… And there the golden threads they wove'."),
        2: dict(v="V0", note="Not opened; needs a Diné-authorised source."),
    }},
    "world-tree": {"claims": {
        0: dict(v="V3", url=ANDERSON, note="Gylfaginning 15-16: three roots with Urd's well, Mimer's well and Hvergelmer; Ratatosk 'carries words of envy between the eagle and Nidhug'."),
        1: dict(v="V3", url=UPANISHADS, note="Katha VI.1: 'This ancient Aswattha tree has its root above and branches below.'"),
    }},
    "descent-return": {"claims": {
        0: dict(v="V3", url=ETCSL_INANNA, note="ETCSL 1.4.1: seven gates bolted, a garment removed at each, turned into a corpse on a hook, revived with the plant and water of life."),
        1: dict(v="V3", url=EVELYN_WHITE, note="Hymn to Demeter: Persephone spends a third of the year below and 'the two parts' above."),
    }},
    "empty-throne-precedent": {"claims": {
        0: dict(v="V2", url=doi("10.17751/dhr.152.203"), note="Cho 2023 studies the Byzantine hetoimasia and questions whether 'the icon depicting an empty throne' is an adequate definition."),
        1: dict(v="V3", url=doi("10.1080/00043249.1990.10792724"), note="Huntington 1990 abstract: challenges the theory that early reliefs avoided Buddha images."),
    }},
    "ouroboros": {"claims": {
        0: dict(v="V1", url=doi("10.1086/589262"), note="Darnell 2004 (the cryptographic netherworld books of Tutankhamun's shrine) located via a review; plates not seen."),
        1: dict(v="V1", note="Codex Marcianus gr. 299 not opened."),
    }},
    "labyrinth-symbol": {"claims": {0: dict(v="V0", note="Pylos Cn 1287 not located this pass.")}},
    "nag-hammadi": {"claims": {0: dict(v="V2", url=APJOHN, note="Apocryphon of John (NHC II,1) read in translation; codex dating not checked.")}},
    "sophia-gnostic": {"claims": {
        0: dict(v="V3", url=APJOHN, note="'without her partner… She named him Yaltabaoth.'"),
        1: dict(v="V1"),
    }},
    "hermetica": {"claims": {0: dict(v="V1"), 1: dict(v="V1", note="Casaubon 1614 not opened.")}},
    "emerald-tablet": {"claims": {
        0: dict(v="V2", url=doi("10.1163/9789004441774_028"), note="Weisser's 1980 edition of the Kitab sirr al-khaliqa (Pseudo-Apollonius) confirmed."),
        1: dict(v="V1"),
    }},
    "metatron": {"claims": {
        0: dict(v="V3", url=HAGIGAH, note="Hagigah 15a: Elisha ben Abuya sees Metatron 'granted permission to sit and write the merits of Israel'. 3 Enoch not opened."),
    }},
    "neuropsych-rock-art": {"claims": {
        0: dict(v="V2", url=doi("10.1086/203629"), note="'The Signs of All Times: Entoptic Phenomena in Upper Palaeolithic Art', CA 1988."),
        1: dict(v="V3", url=doi("10.1017/s0959774303000131"), note="CAJ 2003 summary of their 2002 critique of the three-stage model, with comments."),
    }},
    "dream-dialogue": {"claims": {
        0: dict(v="V3", url=doi("10.1016/j.cub.2021.01.026"), note="36 people tested in REM; 29 correct answers from 6 of them; 'documented by four independent laboratory groups'."),
    }},
    "consciousness-adversarial": {"claims": {
        0: dict(v="V3", url=doi("10.1038/s41586-025-08888-1"), note="Preregistered, n = 256, fMRI, MEG and iEEG; results 'substantially challenging key tenets of both theories'."),
    }},
    "feeling-the-future": {"claims": {
        0: dict(v="V3", url=doi("10.1037/a0021524")),
        1: dict(v="V3", url=doi("10.1371/journal.pone.0033423"), note="Three preregistered replications, combined n = 150, p = .83."),
    }},
    "aware-study": {"claims": {
        0: dict(v="V2", url=doi("10.1016/j.resuscitation.2014.09.004"), note="Both papers confirmed (also 10.1016/j.resuscitation.2023.109903); abstracts not available, so the image result was not read."),
    }},
    "precession": {"claims": {0: dict(v="V1", note="Almagest VII not opened.")}},
    "hamlets-mill": {"claims": {0: dict(v="V1"), 1: dict(v="V1", note="Reviews not located this pass.")}},
    "nebra-disc": {"claims": {
        0: dict(v="V3", url=doi("10.1553/archaeologia104s89"), note="Pernicka et al. 2020 set out why the disc is Early Bronze Age."),
        1: dict(v="V3", verdict="disputed", url=doi("10.1553/archaeologia104s89"), note="Pernicka et al. 2020 reply that Gebhard and Krause cite early material selectively."),
    }, "add": [
        dict(lane="interpretation", text="The excavators' team answered the Iron Age redating at once: the find circumstances and metal analyses still place the disc in the Early Bronze Age.",
             src="Pernicka et al. 2020, Archaeologia Austriaca 104", v="V3", url=doi("10.1553/archaeologia104s89")),
    ]},
    "wow-signal": {"claims": {
        0: dict(v="V3", url=BIGEAR, note="Kawa 1994 (reprinted by Big Ear): Ehman saw it on the printouts on 15 Aug 1977."),
        1: dict(v="V3", url="https://arxiv.org/abs/2408.08513", note="Méndez, Ortiz Ceballos, Zuluaga: cold HI clouds brightened by a transient such as a magnetar flare; a maser-like flare.",
                replace=dict(text="A 2024 proposal explains it as a sudden maser-like brightening of a cold hydrogen cloud, set off by a transient such as a magnetar flare.",
                             src="Méndez, Ortiz Ceballos, Zuluaga 2024, arXiv:2408.08513", lane="interpretation")),
    }, "add": [
        dict(lane="interpretation", text="An earlier proposal blamed the hydrogen clouds of two passing comets.", src="Paris and Davies 2017, arXiv:1706.04642", v="V2",
             url="https://arxiv.org/abs/1706.04642"),
    ]},
    "boyajian-star": {"claims": {
        0: dict(v="V3", url=doi("10.3847/2041-8213/aaa405"), note="Dips redden ('non-gray extinction'): inconsistent with optically thick material; in line with ordinary dust much smaller than 1 µm."),
    }},
    "oumuamua": {"claims": {
        0: dict(v="V2", verdict="disputed", url=doi("10.1038/s41586-022-05687-w"), note="Paper confirmed; a published Matters Arising argues H2 acceleration is 'challenging', and the authors replied (10.1038/s41586-023-06698-x)."),
    }},
    "dogon-sirius": {"claims": {
        0: dict(v="V2", url=doi("10.3406/jafr.1950.2611"), note="'Un système soudanais de Sirius', JSA 20 (1950) 273-294."),
        1: dict(v="V2", url=doi("10.1086/203932"), note="'Dogon Restudied', CA 1991, with comments and replies (including Calame-Griaule)."),
    }},
    "tunguska": {"claims": {0: dict(v="V1")}},
    "ball-lightning": {"claims": {
        0: dict(v="V3", url=doi("10.1103/physrevlett.112.035001"), note="Abstract: 'radiation from soil elements is present for the entire lifetime'; the named elements are in the paper body."),
        1: dict(v="V2", url=doi("10.1038/35000525")),
    }},
    "newton-alchemy": {"claims": {
        0: dict(v="V1", note="The million-word figure was not found on the pages opened."),
        1: dict(v="V3", url=NEWTON_SALE, note="Sotheby's, 13-14 July 1936; Keynes 'immediately set about buying up Newton manuscripts'.",
                replace=dict(text="Keynes bought many of the papers after the 1936 Sotheby's sale.", src="Newton Project, 'The Sotheby Sale'; Keynes, Newton, the Man (1946)", lane="evidence")),
    }},
    "chymistry": {"claims": {0: dict(v="V2", url=doi("10.1016/j.shpsc.2013.08.001"), note="Book confirmed through Roos's 2013 review.")}},
    "great-work": {"claims": {0: dict(v="V1"), 1: dict(v="V1")}},
    "gobekli-tepe": {"claims": {
        0: dict(v="V3", url=doi("10.1371/journal.pone.0215214"), note="Early Neolithic, 10th/9th millennium BC, monumental round-oval enclosures (Dietrich et al. 2019)."),
        1: dict(v="V2", url=doi("10.5281/zenodo.599855")),
        2: dict(v="V3", url=doi("10.5281/zenodo.599855"), note="'More Than A Vulture', the excavators' response."),
    }},
    "golden-ratio-myths": {"claims": {0: dict(v="V2", url=doi("10.1080/07468342.1992.11973428"), note="CMJ 23(1) 2-19.")}},
    "girih": {"claims": {
        0: dict(v="V3", verdict="disputed", url=doi("10.1126/science.1135491"), note="Lu and Steinhardt 2007 confirmed; Makovicky's comment argues the Darb-i Imam pattern is periodic, with quasicrystalline discs on a lattice."),
    }, "add": [
        dict(lane="interpretation", text="A published comment argues the Darb-i Imam pattern is periodic, and that its quasicrystalline discs derive from the older Maragha pattern.",
             src="Makovicky 2007, Science (comment)", v="V3", url=doi("10.1126/science.1146262")),
    ]},
    "quasicrystals": {"claims": {0: dict(v="V3", url=doi("10.1103/physrevlett.53.1951"), note="Al-Mn with icosahedral symmetry; the Nobel was not checked this pass.")}},
    "hat-monotile": {"claims": {
        0: dict(v="V3", url=doi("10.5070/c64163843"), note="Published in Combinatorial Theory 2024 (preprint 2023); the Spectre paper is 10.5070/c64264241.",
                replace=dict(text="Proved aperiodic; a strictly chiral variant, the Spectre, followed.",
                             src="Smith, Myers, Kaplan, Goodman-Strauss, 'An aperiodic monotile' and 'A chiral aperiodic monotile', Combinatorial Theory 2024 (preprints 2023)", lane="evidence")),
    }},
    "chladni": {"claims": {0: dict(v="V2", url="https://archive.org/details/10908815bsb", note="1787 Leipzig edition located (BSB scan).")}},
    "harmony-of-spheres": {"claims": {
        0: dict(v="V3", url=REP_X, note="Republic X 617b-c: a Siren on each whorl sings one note, making one harmony."),
        1: dict(v="V2", url="https://archive.org/details/ioanniskepplerih00kepl", note="1619 edition located; Book V not read."),
    }},
    "hal-saflieni": {"claims": {0: dict(v="V1")}, "add": [
        dict(lane="interpretation", text="A peer-reviewed study argues the Hypogeum's builders shaped several chambers' walls together to produce its strongly defined frequency spectrum.",
             src="Wolfe, Swanson, Till 2020, Journal of Archaeological Science: Reports", v="V3", url=doi("10.1016/j.jasrep.2020.102623")),
    ]},
    "physarum": {"claims": {
        0: dict(v="V2", url=doi("10.1038/35035159")),
        1: dict(v="V2", url=doi("10.1126/science.1177894"), note="The Tokyo comparison is in the paper; the abstract opened stops before it."),
    }},
    "turritopsis": {"claims": {0: dict(v="V3", url=doi("10.2307/1543022"), note="Studied as T. nutricula; medusae revert to polyps through transdifferentiation.")}},
    "tardigrades": {"claims": {0: dict(v="V3", url=doi("10.1038/ncomms12808"), note="About 40% less X-ray DNA damage in human cultured cells.")}},
    "octopus-mind": {"claims": {0: dict(v="V1", url=doi("10.1016/j.cub.2012.09.001"), note="Hochner 2012 located; the neuron count was not read.")}},
    "wood-wide-web": {"claims": {
        0: dict(v="V2", url=doi("10.1038/41557")),
        1: dict(v="V3", url=doi("10.1038/s41559-023-01986-1")),
    }},
    "maya-calendar-round": {"claims": {
        0: dict(v="V5", note="Computed: 52 x 365 = 73 x 260 = 18,980."),
        1: dict(v="V2", verdict="disputed", url=doi("10.2307/971837"), note="Love 1995 rejects the Mars table and reads the pages as Chac rain almanacs."),
    }, "add": [
        dict(lane="interpretation", text="Love argues the 'Mars table' is a variant of the Chac rain almanacs, siding with Thompson.", src="Love 1995, Latin American Antiquity", v="V3",
             url=doi("10.2307/971837")),
    ]},
    "chinese-zhang": {"claims": {0: dict(v="V1", note="Cullen 2017 (the Han systems) located through a review; not opened.")}},
    "great-year": {"claims": {
        0: dict(v="V3", url=TIMAEUS, note="'the Complete Year, when all the eight circuits… finish together and come to a head'."),
        1: dict(v="V1"),
    }},
    "voynich": {"claims": {
        0: dict(v="V2", url=BEINECKE, note="Beinecke: 'scientific testing suggests material consistency with manuscripts produced in the fifteenth century'; the 2009 Arizona release was not reachable."),
        1: dict(v="V3", url=doi("10.1371/journal.pone.0066344")),
    }, "add": [
        dict(lane="interpretation", text="Its holder catalogues it as produced at the end of the 15th or during the 16th century; old vellum dates the skin, not the writing.",
             src="Beinecke Library, MS 408 description", v="V3", url=BEINECKE),
    ]},
    "rongorongo": {"claims": {
        0: dict(v="V3", url=doi("10.1038/s41598-024-53063-7"), note="Four Rome tablets dated: one securely mid-15th century, three 19th century."),
    }},
    "linear-a": {"claims": {0: dict(v="V3", url=doi("10.1017/9781009562331"), note="Davis 2026: one of five undeciphered Aegean scripts.")}},
    "rites-of-passage": {"claims": {
        0: dict(v="V1"),
        1: dict(v="V1", note="Only a citation was seen: Turner's essay dates from 1964 and was reprinted in The Forest of Symbols (1967)."),
    }},
    "fate-as-textile": {"claims": {
        0: dict(v="V3", url=doi("10.1038/s41598-020-61839-w"), note="3-ply inner-bark cord on a stone tool, in situ, Abri du Maras.",
                replace=dict(text="Twisted cord is known from the Middle Palaeolithic, made by Neanderthals.", src="Hardy et al. 2020, Scientific Reports (Abri du Maras cord)", lane="evidence")),
    }},
    "geometry-in-the-eye": {"claims": {0: dict(v="V3", url=doi("10.1098/rstb.2000.0769"), note="Klüver's four form constants derived from the retinocortical map and V1 circuitry.")}},
    "pythagoras-hammers": {"claims": {
        0: dict(v="V1"), 1: dict(v="V1"),
        2: dict(v="V2", url=doi("10.2307/1003202"), note="Palisca 1994 confirmed through a review."),
    }},
    "watching-the-ethers": {"claims": {
        0: dict(v="V1", note="Hou Hanshu treatise located (ctext, Wikisource) but both refused this session."),
        1: dict(v="V1", note="Bodde 1959 not located."),
        2: dict(v="V1"),
    }},
    # house works: the check is that the archive record exists
    "lux-ordo": {"house": True, "claims": {
        0: dict(v="V2", url=LUX, note="Infinite Table, Empty Throne and Another Chair appear in the LUX ORDO OS corpus; 'Empty Loom' does not, and v1.7.1-P is not in that repository."),
    }},
    "house-empty-throne": {"house": True, "claims": {0: dict(v="V2", url=LUX, note="Named in the LUX ORDO OS README and HERMETIC sources.")}},
    "grand-cosmic-loom": {"house": True, "claims": {0: dict(v="V0", note="Chat-only, as recorded; nothing new found.")}},
    "loom-and-forge": {"house": True, "claims": {0: dict(v="V1", note="Registry not re-opened.")}},
    "drp": {"house": True, "claims": {0: dict(v="V0", note="Chat-only, as recorded.")}},
}
