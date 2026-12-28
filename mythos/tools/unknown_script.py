#!/usr/bin/env python3
"""The Unknown Language Laboratory: statistics that compare a mystery text with known languages.

  python3 mythos/tools/unknown_script.py ZL3b-n.txt latin.txt italian.txt english.txt
  python3 mythos/tools/unknown_script.py ... --json   # what the Observatory embeds

The first file is a Voynich transliteration in IVTFF format (the ZL file from
voynich.nu); the rest are plain texts (Project Gutenberg). Every text is cut to
the same number of words so the numbers are comparable.

Measures, per text:
  h1  entropy of single characters, spaces included (bits)
  h2  conditional entropy of a character given the one before (bits): how
      predictable the next letter is. Bennett (1976) noted the Voynich value
      is unusually low.
  mean word length; share of word types used once (hapax);
  Zipf slope of the rank-frequency curve (natural language is near -1);
  positional rigidity: how strictly each character keeps to the start,
      middle or end of a word (1.0 = every character always in one position);
  repeats: identical consecutive words per 1000 words.

Voynich is measured twice: in the EVA alphabet as transliterated, and with
EVA's multi-letter glyphs (ch, sh, cth, ckh, cph, cfh, iin, in...) merged into
single symbols. EVA spells many single glyphs with two or three letters, which
makes letter-to-letter transitions predictable by construction; the merged
alphabet shows how much of the low h2 that explains.
"""
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

WORDS = 30000
GLYPHS = ["cth", "ckh", "cph", "cfh", "iiin", "iin", "ch", "sh", "in", "ii"]


def read_ivtff(path):
    """Voynich words by Currier language: {'A': [...], 'B': [...], 'all': [...]}."""
    out = {"A": [], "B": [], "all": []}
    lang = None
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if not line or line.startswith("#"):
            continue
        m = re.match(r"<(f\w+)>\s*<!(.*)>", line)
        if m:
            lm = re.search(r"\$L=(\w)", m.group(2))
            lang = lm.group(1) if lm else None
            continue
        m = re.match(r"<f[^>]*>\s*(.*)", line)
        if not m:
            continue
        t = m.group(1)
        t = re.sub(r"<[^>]*>", "", t)              # inline comments, line markers
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)  # [a:b] alternatives: first reading
        t = re.sub(r"@\d+;", "", t)                 # rare glyph codes
        t = re.sub(r"[{}'!*?%$]", "", t)
        words = [w for w in re.split(r"[.,\-=\s]+", t) if re.fullmatch(r"[a-z]+", w)]
        out["all"] += words
        if lang in ("A", "B"):
            out[lang] += words
    return out


def read_plain(path):
    raw = Path(path).read_text(encoding="utf-8", errors="replace")
    s, e = raw.find("*** START OF"), raw.find("*** END OF")
    body = raw[raw.find("\n", s) + 1:e] if s >= 0 and e > s else raw
    body = body.lower().replace("æ", "ae").replace("œ", "oe")
    body = re.sub(r"[àáâä]", "a", body)
    body = re.sub(r"[èéêë]", "e", body)
    body = re.sub(r"[ìíîï]", "i", body)
    body = re.sub(r"[òóôö]", "o", body)
    body = re.sub(r"[ùúûü]", "u", body)
    return re.findall(r"[a-z]+", body)


def merge_glyphs(words):
    """Replace EVA multi-letter glyphs by single private symbols (longest first)."""
    table = {g: chr(0x2460 + i) for i, g in enumerate(GLYPHS)}
    pat = re.compile("|".join(sorted(GLYPHS, key=len, reverse=True)))
    return [pat.sub(lambda m: table[m.group(0)], w) for w in words]


def entropy(counter):
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values())


def measure(words):
    words = words[:WORDS]
    text = " ".join(words)
    singles = Counter(text)
    pairs = Counter(text[i:i + 2] for i in range(len(text) - 1))
    h1, h2 = entropy(singles), entropy(pairs) - entropy(singles)
    freq = Counter(words)
    ranked = [c for _, c in freq.most_common(1000)]
    xs = [math.log(r) for r in range(1, len(ranked) + 1)]
    ys = [math.log(c) for c in ranked]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    pos = {}
    for w in words:
        for i, ch in enumerate(w):
            k = "i" if i == 0 and len(w) > 1 else "f" if i == len(w) - 1 and len(w) > 1 else "m" if len(w) > 1 else "s"
            pos.setdefault(ch, Counter())[k] += 1
    total = sum(sum(c.values()) for c in pos.values())
    rigidity = sum(max(c.values()) for c in pos.values()) / total
    repeats = sum(1 for a, b in zip(words, words[1:]) if a == b) / len(words) * 1000
    return {"words": len(words), "alphabet": len(singles) - 1, "h1": round(h1, 3), "h2": round(h2, 3),
            "mean_word": round(sum(map(len, words)) / len(words), 2),
            "types": len(freq), "hapax": round(sum(1 for c in freq.values() if c == 1) / len(freq), 3),
            "zipf": round(slope, 3), "rigidity": round(rigidity, 3), "repeats": round(repeats, 2),
            "top": [w for w, _ in freq.most_common(12)]}


def run(voy_path, others):
    v = read_ivtff(voy_path)
    rows = [("Voynich (EVA letters)", "voynich-eva", measure(v["all"])),
            ("Voynich (glyphs merged)", "voynich-glyphs", measure(merge_glyphs(v["all"]))),
            ("Voynich, Currier A", "voynich-a", measure(v["A"])),
            ("Voynich, Currier B", "voynich-b", measure(v["B"]))]
    for label, key, path in others:
        rows.append((label, key, measure(read_plain(path))))
    data = Path(voy_path).read_bytes()
    return {"rows": [dict(label=l, key=k, **m) for l, k, m in rows],
            "source": {"voynich": Path(voy_path).name, "voynich_sha256": hashlib.sha256(data).hexdigest(),
                       "voynich_words_total": len(v["all"]), "words_per_text": WORDS,
                       "merged_glyphs": GLYPHS},
            "excerpt_f1r": " ".join(v["all"][:40])}


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) < 2:
        print(__doc__)
        return 2
    labels = [("Latin (Caesar, Gallic War V-VIII)", "latin"), ("Italian (Dante, Commedia)", "italian"),
              ("English (Upanishads, tr. Paramananda)", "english")]
    others = [(l, k, p) for (l, k), p in zip(labels, args[1:])]
    res = run(args[0], others)
    if "--json" in argv:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    print(f"{'text':38} {'alph':>4} {'h1':>6} {'h2':>6} {'word':>5} {'hapax':>6} {'zipf':>6} {'rigid':>6} {'rep':>5}")
    for r in res["rows"]:
        print(f"{r['label']:38} {r['alphabet']:>4} {r['h1']:>6} {r['h2']:>6} {r['mean_word']:>5} {r['hapax']:>6} {r['zipf']:>6} {r['rigidity']:>6} {r['repeats']:>5}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
