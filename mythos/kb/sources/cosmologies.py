"""Mythological cosmologies map (Expedition 004): which creation motifs each
tradition's own texts carry. Every cell names a passage and a level: V3 means
the passage was read this expedition in the edition named; V1 means it is
cited from general knowledge and not yet opened. Writes cosmologies.json."""
import json
from pathlib import Path

MOTIFS = [
    ("waters", "Primordial waters", "Before the world, a sea or deep."),
    ("egg", "Cosmic egg", "The world or its maker hatches from an egg."),
    ("body", "A body becomes the world", "A being is killed or given up and its parts become sky, earth and sea."),
    ("separate", "Sky parted from earth", "Sky and earth begin joined and are pushed or cut apart."),
    ("tree", "World tree or axis", "A tree or pillar joins the levels of the world."),
    ("diver", "Earth-diver", "An animal dives to fetch the mud the land is made from."),
    ("churn", "Churning", "The world's treasures are churned out of an ocean."),
    ("word", "Creation by word", "Things come to be because they are spoken."),
]

ARCH = "https://archive.org/details/"
GUT = "https://www.gutenberg.org/ebooks/"
C = [
    ("babylon", "Babylonian", "Enuma Elish", [
        ("waters", "Apsu and Tiamat, the sweet and salt waters, mingle before anything is named.", "Enuma Elish I.1-5", "V1", None),
        ("body", "Marduk splits Tiamat 'like a flat fish into two halves'; one half becomes the covering of heaven.", "Enuma Elish IV.137-138 (King 1902)", "V3", ARCH + "the-seven-tablets-of-creation.-vol.-1"),
        ("separate", "The two halves of Tiamat's body are set as heaven above and earth below.", "Enuma Elish IV.137-140 (King 1902)", "V3", ARCH + "the-seven-tablets-of-creation.-vol.-1")]),
    ("hebrew", "Hebrew", "Genesis 1", [
        ("waters", "'darkness over the surface of the deep and a wind from God sweeping over the water'", "Genesis 1:2 (JPS 2006 via Sefaria)", "V3", "https://www.sefaria.org/Genesis.1.2"),
        ("separate", "An expanse is set 'in the midst of the water, that it may separate water from water'; it is called Sky.", "Genesis 1:6-8", "V3", "https://www.sefaria.org/Genesis.1.6"),
        ("word", "'God said, “Let there be light”; and there was light.'", "Genesis 1:3", "V3", "https://www.sefaria.org/Genesis.1.3")]),
    ("greek", "Greek", "Hesiod; Aristophanes", [
        ("separate", "Kronos castrates Heaven as he lies upon Earth, ending their union.", "Hesiod, Theogony 176-182 (Evelyn-White)", "V3", GUT + "348"),
        ("egg", "'black-winged Night laid a germless egg', from which Eros hatched: a parody of Orphic cosmogony.", "Aristophanes, Birds 693-697 (Gutenberg tr.)", "V3", GUT + "3013")]),
    ("egypt", "Egyptian", "Heliopolis, Hermopolis, Memphis", [
        ("waters", "Atum rises from Nun, the inert primeval waters, on the first mound.", "Pyramid Texts; Coffin Texts", "V1", None),
        ("separate", "Shu lifts the sky goddess Nut away from the earth god Geb.", "Coffin Texts; later temple texts", "V1", None),
        ("egg", "In Hermopolitan accounts the sun emerges from a cosmic egg.", "Hermopolitan theology (later sources)", "V1", None),
        ("word", "Ptah creates by thinking in his heart and commanding with his tongue.", "Memphite Theology (Shabaka Stone)", "V1", None)]),
    ("vedic", "Vedic India", "Rigveda", [
        ("waters", "The hymn asks: 'Was water there, unfathomed depth of water?'; it does not answer.", "Rigveda 10.129.1 (Griffith)", "V3", ARCH + "india.history.resource.112166"),
        ("egg", "'In the beginning rose Hiranyagarbha', the golden germ, who fixed earth and heaven.", "Rigveda 10.121.1 (Griffith)", "V3", ARCH + "india.history.resource.112166"),
        ("body", "From the sacrificed Purusha: the Moon from his mind, the Sun from his eye, the sky from his head.", "Rigveda 10.90.13-14 (Griffith)", "V3", ARCH + "india.history.resource.112166")]),
    ("purana", "Epic and Puranic India", "Mahabharata; Bhagavata Purana", [
        ("churn", "Gods and demons churn the milk ocean with Mount Mandara, wound with the serpent Vasuki, for the nectar of immortality.", "Mahabharata 1.15-17; Bhagavata Purana 8.7", "V1", None),
        ("tree", "Mount Mandara serves as the churning pole, set on the tortoise Kurma.", "Bhagavata Purana 8.7", "V1", None)]),
    ("norse", "Norse", "Prose Edda", [
        ("body", "From Ymir's flesh the earth, from his blood the ocean, from his skull the sky.", "Gylfaginning ch. 8 (Faulkes numbering), read in Anderson tr., The Younger Edda", "V3", GUT + "18947"),
        ("tree", "'That is by the ash Ygdrasil. There the gods meet in judgment'; one of its roots is in heaven.", "Gylfaginning ch. 15 (Faulkes numbering), read in Anderson tr.", "V3", GUT + "18947")]),
    ("china", "Chinese", "Pangu accounts", [
        ("egg", "Heaven and earth were mixed like a hen's egg, and Pangu was born within it.", "Sanwu liji (3rd c. CE), quoted in Yiwen leiju", "V1", None),
        ("separate", "As Pangu grew each day, heaven rose and earth sank apart.", "Sanwu liji", "V1", None),
        ("body", "At Pangu's death his breath became wind, his eyes sun and moon, his body mountains.", "Wuyun linian ji", "V1", None)]),
    ("finnish", "Finnish", "Kalevala", [
        ("waters", "The daughter of the air floats on the open sea for ages before the world is made.", "Kalevala, Rune I (Crawford tr.)", "V3", GUT + "5186"),
        ("egg", "A duck lays golden eggs on her knee; 'all the fragments come together': the vault of heaven, sun and moon.", "Kalevala, Rune I (Crawford tr.)", "V3", GUT + "5186")]),
    ("maya", "K'iche' Maya", "Popol Vuh", [
        ("waters", "Only the sea lay still and the sky empty before creation.", "Popol Vuh, opening", "V1", None),
        ("word", "The makers say 'Earth', and the earth arises.", "Popol Vuh, opening", "V1", None)]),
    ("maori", "Māori", "Rangi and Papa", [
        ("separate", "Tāne pushes his parents, Sky and Earth, apart so their children have light.", "Grey, Polynesian Mythology (1855)", "V1", None)]),
    ("haudenosaunee", "Haudenosaunee", "Sky Woman", [
        ("waters", "Below the sky world there is only water when Sky Woman falls.", "Hewitt, Iroquoian Cosmology (1903)", "V1", None),
        ("diver", "Water animals dive; the muskrat brings up mud, spread on the turtle's back as land.", "Hewitt (1903)", "V1", None),
        ("tree", "She falls through the hole left by the uprooted tree of the sky world.", "Hewitt (1903)", "V1", None)]),
]

EXPLAIN = [
    ("interpretation", "Inheritance", "Shared motifs descend from very old story lines carried out of Africa and across Eurasia and the Americas.", "Witzel 2012, The Origins of the World's Mythologies (OUP); contested", "V2", "https://doi.org/10.1093/acprof:oso/9780195367461.001.0001"),
    ("interpretation", "Contact", "Motifs spread between neighbours and along trade routes, so they cluster in space.", "Standard diffusionist reading; mapped motif by motif in folklore indexes", "V1", None),
    ("interpretation", "Convergence", "Anyone looking up and down sees sky above earth and water around land; some motifs are invented again wherever people tell how the world began.", "OMNIS reading; the null hypothesis", "V1", None),
    ("interpretation", "The mind's own shapes", "The earth-diver has been read psychoanalytically, as a male fantasy of creation from mud.", "Dundes 1962, American Anthropologist", "V2", "https://doi.org/10.1525/aa.1962.64.5.02a00110"),
]

if __name__ == "__main__":
    out = {"motifs": [dict(id=a, name=b, gloss=c) for a, b, c in MOTIFS],
           "cultures": [dict(id=i, name=n, text=t, cells=[dict(motif=m, says=s, src=r, v=v, url=u) for m, s, r, v, u in cells])
                        for i, n, t, cells in C],
           "explanations": [dict(lane=l, name=n, says=s, src=r, v=v, url=u) for l, n, s, r, v, u in EXPLAIN]}
    p = Path(__file__).with_suffix(".json")
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    cells = [c for cu in out["cultures"] for c in cu["cells"]]
    print(len(out["cultures"]), "traditions,", len(cells), "cells,", sum(c["v"] == "V3" for c in cells), "read (V3)")
