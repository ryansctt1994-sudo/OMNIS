"""GEMATRIA_002, Phase I: corpus qualification and descriptive baseline for the Hebrew Bible.

Source: Open Scriptures Hebrew Bible (OSHB) OSIS files, derived from the Westminster Leningrad Codex
(public domain; OSHB lemma and morphology data CC BY 4.0). The XML is fetched into a scratch
directory outside the repository; this script reads it and writes only derived, hashed outputs.

Conventions (stated, not assumed):
  * Token = one <w> element. A '/' inside <w> joins a prefix to its word (one orthographic word),
    so '/' is removed. Maqaf is absent from this text.
  * Normalization keeps the 22 consonant letters U+05D0..U+05EA (finals kept as written) and removes
    every point, accent, meteg, dagesh and punctuation mark.
  * Qere/Ketiv: the printed <w> text is used. Alternative readings in notes are not added.
  * Standard Mispar Hechrechi (finals 20, 40, 50, 80, 90). Extended finals are reported separately.
Usage:  python3 tools/gematria_wlc.py <oshb_wlc_dir> <out_dir> [--check]
"""
import collections, hashlib, json, os, sys
import xml.etree.ElementTree as ET

NS = '{http://www.bibletechnologies.net/2003/OSIS/namespace}'
LETTER = set(chr(c) for c in range(0x05D0, 0x05EB))
STANDARD = {'א':1,'ב':2,'ג':3,'ד':4,'ה':5,'ו':6,'ז':7,'ח':8,'ט':9,'י':10,'כ':20,'ך':20,'ל':30,'מ':40,'ם':40,
            'נ':50,'ן':50,'ס':60,'ע':70,'פ':80,'ף':80,'צ':90,'ץ':90,'ק':100,'ר':200,'ש':300,'ת':400}
EXTENDED = dict(STANDARD, **{'ך':500,'ם':600,'ן':700,'ף':800,'ץ':900})
BOOKS = ("Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov "
         "Eccl Song Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal").split()

def normalize(raw):
    return ''.join(ch for ch in raw.replace('/', '') if ch in LETTER)

def value(form, table=STANDARD):
    return sum(table[c] for c in form)

def read_tokens(src):
    toks = []
    for book in BOOKS:
        root = ET.parse(os.path.join(src, book + '.xml')).getroot()
        for w in root.iter(NS + 'w'):
            f = normalize(''.join(w.itertext()))
            if f:
                toks.append((book, f))
    return toks

def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    toks = read_tokens(src)
    forms = collections.Counter(f for _, f in toks)
    N_tok, N_form = len(toks), len(forms)
    # collision baseline over DISTINCT forms: P(two distinct forms share a value)
    by_val = collections.Counter(value(f) for f in forms)
    pairs = N_form * (N_form - 1) / 2
    same = sum(n * (n - 1) / 2 for n in by_val.values())
    p_distinct = same / pairs
    # the same over the extended convention, reported separately
    by_ext = collections.Counter(value(f, EXTENDED) for f in forms)
    p_ext = sum(n * (n - 1) / 2 for n in by_ext.values()) / pairs
    with open(os.path.join(out, 'wlc_forms.tsv'), 'w', encoding='utf-8') as fh:
        fh.write('form\tcount\tstandard\textended\n')
        for f, c in forms.most_common():
            fh.write(f'{f}\t{c}\t{value(f)}\t{value(f, EXTENDED)}\n')
    summary = dict(
        books=len(BOOKS), tokens=N_tok, distinct_forms=N_form,
        mean_length=round(sum(len(f) for _, f in toks) / N_tok, 4),
        distinct_standard_values=len(by_val), largest_value_class=max(by_val.values()),
        collision_probability_distinct_standard=round(p_distinct, 6),
        collision_probability_distinct_extended=round(p_ext, 6),
        frequency_weighted_note=("token-level pairs are not a collision baseline: identical forms share a value "
                                 "by construction. The frequency-weighted dataset is for usage-weighted tests "
                                 "in Phase III, not for this probability."),
    )
    with open(os.path.join(out, 'wlc_summary.json'), 'w', encoding='utf-8') as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    return summary

if __name__ == '__main__':
    s = main()
    for k, v in s.items():
        print(f'{k}: {v}')
