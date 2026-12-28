#!/usr/bin/env python3
"""Cipher laboratory: can a known kind of cipher, or a meaningless generator,
reproduce the Voynich statistics measured by unknown_script.py?

    python3 mythos/tools/cipher_lab.py latin.txt italian.txt english.txt          # table
    python3 mythos/tools/cipher_lab.py latin.txt italian.txt english.txt --json   # Observatory data

The schemes run on the first text; the word-length trade-off runs on all.

Takes a plain text (Caesar's Latin from Project Gutenberg in the expedition
run), turns it into cipher text several ways, and measures each with the same
function as the Voynich text. Every scheme with random choices is run with many
seeds and reported as a range, so no single lucky mapping is reported alone.

Schemes:
  substitution   each letter to another letter (control: h2 cannot change)
  verbose        each letter to a fixed string of 1-3 glyphs from a 15-glyph set
  verbose-pos    as verbose, but a letter's string depends on whether it starts,
                 continues or ends the word
  lossy          verbose-pos, after merging letters (vowels to one, similar
                 consonants to one), so different words can fall together
  abjad          Latin with its vowels removed: a natural-language control
  table          meaningless words from prefix, middle and suffix tables
                 picked at random (the kind of generator Rugg 2004 proposed)
  table-sticky   as table, but the next word repeats the last with some chance
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from unknown_script import measure, read_plain  # noqa: E402

GLYPHS = list("oaeydklrschtinq")  # 15 glyphs, chosen to look like EVA; their identity does not affect any measure
TARGET = {"h2": 2.198, "rigidity": 0.791, "repeats": 8.1, "mean_word": 5.04, "zipf": -1.013, "hapax": 0.721}
LETTERS = "abcdefghijklmnopqrstuvwxyz"
MERGE = {"e": "a", "i": "a", "o": "a", "u": "a", "y": "a", "b": "p", "d": "t", "g": "c", "k": "c",
         "q": "c", "v": "f", "w": "f", "z": "s", "x": "s", "j": "a", "h": "a"}


def _code(rng):
    n = rng.choice((1, 2, 2, 3))
    return "".join(rng.choice(GLYPHS) for _ in range(n))


def substitution(words, rng):
    perm = list(LETTERS)
    rng.shuffle(perm)
    m = dict(zip(LETTERS, perm))
    return ["".join(m.get(c, c) for c in w) for w in words]


def verbose(words, rng):
    m = {c: _code(rng) for c in LETTERS}
    return ["".join(m.get(c, c) for c in w) for w in words]


def verbose_pos(words, rng, merge=False):
    m = {(c, p): _code(rng) for c in LETTERS for p in "imf"}
    out = []
    for w in words:
        if merge:
            w = "".join(MERGE.get(c, c) for c in w)
        out.append("".join(m[(c, "i" if i == 0 else "f" if i == len(w) - 1 else "m")]
                           for i, c in enumerate(w) if c in LETTERS))
    return [w for w in out if w]


def lossy(words, rng):
    return verbose_pos(words, rng, merge=True)


def abjad(words, rng):
    out = ["".join(c for c in w if c not in "aeiouy") for w in words]
    return [w for w in out if w]


def _tables(rng):
    return [[_code(rng) for _ in range(k)] for k in (12, 18, 10)]


def table(words, rng, sticky=0.0):
    pre, mid, suf = _tables(rng)
    out = []
    for _ in range(len(words)):
        if out and rng.random() < sticky:
            out.append(out[-1])
            continue
        w = rng.choice(pre) + (rng.choice(mid) if rng.random() < 0.6 else "") + rng.choice(suf)
        out.append(w)
    return out


def table_sticky(words, rng):
    return table(words, rng, sticky=0.008)


SCHEMES = [("substitution", substitution), ("verbose", verbose), ("verbose-pos", verbose_pos),
           ("lossy", lossy), ("abjad", abjad), ("table", table), ("table-sticky", table_sticky)]
KEYS = ("h2", "rigidity", "repeats", "mean_word", "zipf", "hapax")


def mixed(words, rng, p1):
    """Each letter to one glyph with chance p1, else to two: a shorter verbose cipher."""
    m = {c: "".join(rng.choice(GLYPHS) for _ in range(1 if rng.random() < p1 else 2)) for c in LETTERS}
    return ["".join(m.get(c, c) for c in w) for w in words]


def tradeoff(paths, seeds=15, h2_max=2.3, len_max=6.5):
    """How many mixed verbose mappings reach Voynich-like h2 while keeping
    Voynich-like word length? Returns per text: tried, hits, and the hits."""
    out = []
    for path in paths:
        words = read_plain(path)
        res = [measure(mixed(words, random.Random(s), p1)) for p1 in (0.8, 0.6, 0.4) for s in range(seeds)]
        hits = [{k: r[k] for k in KEYS} for r in res if r["h2"] <= h2_max and r["mean_word"] <= len_max]
        out.append({"source": Path(path).name, "plain_mean_word": measure(words)["mean_word"],
                    "tried": len(res), "hits": hits})
    return {"h2_max": h2_max, "len_max": len_max, "texts": out}


def run(path, seeds=20):
    words = read_plain(path)
    base = measure(words)
    rows = [{"scheme": "plain", "runs": 1, **{k: [base[k], base[k]] for k in KEYS}}]
    for name, fn in SCHEMES:
        n = 1 if name == "abjad" else seeds
        ms = [measure(fn(words, random.Random(s))) for s in range(n)]
        rows.append({"scheme": name, "runs": n, **{k: [min(m[k] for m in ms), max(m[k] for m in ms)] for k in KEYS}})
    return {"source": Path(path).name, "target": TARGET, "rows": rows}


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    files = [a for a in argv if not a.startswith("-")]
    r = run(files[0])
    r["tradeoff"] = tradeoff(files)
    if "--json" in argv:
        print(json.dumps(r, indent=1))
        return 0
    print(f"{'scheme':14}" + "".join(f"{k:>16}" for k in KEYS))
    print(f"{'VOYNICH':14}" + "".join(f"{TARGET[k]:>16}" for k in KEYS))
    for row in r["rows"]:
        print(f"{row['scheme']:14}" + "".join(f"{row[k][0]:>7.3g}-{row[k][1]:<8.3g}" for k in KEYS))
    t = r["tradeoff"]
    print(f"\nShorter verbose ciphers reaching h2 <= {t['h2_max']} with mean word <= {t['len_max']}:")
    for x in t["texts"]:
        print(f"  {x['source']} (plain mean word {x['plain_mean_word']}): {len(x['hits'])} of {x['tried']}", x["hits"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
