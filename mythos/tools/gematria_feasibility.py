"""GEMATRIA_002 Option B: corpus qualification and value-blind feasibility.

Usage: python3 -I tools/gematria_feasibility.py <SDBH UBSHebrewDic JSON> <OSHB wlc dir> [out.json]

Feasibility only. It does NOT run the confirmatory test. Two functions are kept
apart on purpose:
  numeric_side()  reads spellings and roots, never semantic domains -> M
  semantic_side() reads domains and roots, never Gematria values     -> q
The number of same-domain pairs AMONG equal-value pairs is never computed here.
"""
import collections, json, math, os, random, re, sys
import xml.etree.ElementTree as ET

NS = '{http://www.bibletechnologies.net/2003/OSIS/namespace}'
BOOKS = ("Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh "
         "Esth Job Ps Prov Eccl Song Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah "
         "Hab Zeph Hag Zech Mal").split()          # Protestant order = SDBH book numbers 1..39
DISCOVERY = set("Gen Exod Lev Num Deut Josh Judg 1Sam 2Sam 1Kgs 2Kgs Isa Jer Ezek Hos Joel "
                "Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal".split())   # Torah + Prophets
LETTERS = set(chr(c) for c in range(0x05D0, 0x05EB))
POINTS = re.compile('[֑-ׇ]')
PREFIX = {'1119': 'b', '3644': 'k', '3588': 'k?'}  # SDBH code of an inseparable prefix -> OSHB code
STD = dict(zip('אבגדהוזחטיכךלמםנןסעפףצץקרשת',
               [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 20, 30, 40, 40, 50, 50, 60, 70, 80, 80, 90, 90,
                100, 200, 300, 400]))


def core(p):
    m = re.match(r'\d+', p.strip())
    return m.group(0) if m else p.strip()


def norm(code):
    c = re.sub(r'^H0*', '', code)
    c = re.sub(r'[a-z]$', '', c)
    return PREFIX.get(c, c)


def units(wlc):
    """Per-verse OSHB unit lists aligned with SDBH word numbering (w // 2):
    pronominal-suffix parts skipped; one extra unit after an 'Rd' part (hidden article)."""
    U = {}
    for bi, b in enumerate(BOOKS, 1):
        for v in ET.parse(os.path.join(wlc, b + '.xml')).getroot().iter(NS + 'verse'):
            _, c, vs = v.get('osisID').split('.')
            u = []
            for w in v.iter(NS + 'w'):
                morph = w.get('morph', '')
                mp = morph[1:].split('/') if morph else []
                lp = [core(p) for p in w.get('lemma', '').split('/')]
                segs = ''.join(w.itertext()).split('/')
                li = 0
                for part in mp:
                    if part.startswith('S'):
                        continue
                    is_core = li == len(lp) - 1
                    stem = ''.join(ch for ch in segs[li] if ch in LETTERS) if is_core and li < len(segs) else ''
                    u.append(dict(L=lp[li] if li < len(lp) else '', aram=morph[:1] == 'A',
                                  core=is_core, stem=stem, book=b, wid=w.get('id'), morph=part))
                    li += 1
                    if part.startswith('Rd'):
                        u.append(dict(L='ART', aram=False, core=False, stem='', book=b, wid=None, morph=''))
            U[(bi, int(c), int(vs))] = u
    return U


def root_of(entry, base_form):
    """SDBH root: an unpointed RelatedLemma on a derived word names its root; a root-level
    entry (whose RelatedLemmas are pointed derivatives, or absent) is its own root."""
    rel = [r['Word'] for r in (base_form.get('RelatedLemmas') or [])]
    unpointed = [r for r in rel if not POINTS.search(r)]
    if unpointed:
        return unpointed[0], 'related-lemma'
    return POINTS.sub('', entry['Lemma']).replace('־', ''), 'own-lemma'


def qualify(sd_path, wlc):
    U = units(wlc)
    D = json.load(open(sd_path, encoding='utf-8-sig'))
    stats = collections.Counter()
    off = collections.Counter()
    occ = collections.defaultdict(list)     # OSHB word id -> [(LEXID, level-3 domains, root, root source)]
    for e in D:
        codes = {norm(s) for s in (e.get('StrongCodes') or []) if s.startswith('H')}
        if not codes:
            continue
        for bf in e.get('BaseForms') or []:
            root, src = root_of(e, bf)
            for m in bf.get('LEXMeanings') or []:
                d3 = frozenset(d['DomainCode'][:9] for d in (m.get('LEXDomains') or [])
                               if len(d['DomainCode']) >= 9)
                for r in m.get('LEXReferences') or []:
                    u = U.get((int(r[0:3]), int(r[3:6]), int(r[6:9])))
                    w = int(r[11:14]) // 2
                    if u is None:
                        continue
                    if 1 <= w <= len(u) and u[w - 1]['L'] in codes:
                        stats['agree'] += 1
                        x = u[w - 1]
                        if x['wid'] and x['core']:
                            occ[x['wid']].append((m['LEXID'], d3, root, src))
                    else:
                        stats['disagree'] += 1
                        ps = [i + 1 for i, x in enumerate(u) if x['L'] in codes]
                        off[(min(ps, key=lambda p: abs(p - w)) - w) if ps else 'absent'] += 1
    # occurrence level
    items = {'discovery': collections.defaultdict(list), 'replication': collections.defaultdict(list)}
    for u in U.values():
        for x in u:
            if not (x['core'] and x['L'].isdigit()):
                continue
            if x['aram']:
                stats['aramaic_stems_excluded'] += 1
                continue
            stats['hebrew_stems'] += 1
            o = occ.get(x['wid'])
            if not o:
                stats['stem_unmapped'] += 1
                continue
            stats['stem_mapped'] += 1
            if len({lx for lx, *_ in o}) > 1:
                stats['stem_polysemous_meanings'] += 1
            doms = set().union(*(d for _, d, *_ in o))
            if len(doms) != 1:
                stats['stem_excluded_domain_not_single'] += 1
                continue
            if not x['stem']:
                stats['stem_excluded_no_letters'] += 1
                continue
            _, _, root, src = o[0]
            split = 'discovery' if x['book'] in DISCOVERY else 'replication'
            items[split][(x['L'], x['stem'])].append((next(iter(doms)), root, src))
    out = {}
    for split, occs in items.items():
        it = {}
        ties = 0
        for k, lst in occs.items():
            c = collections.Counter(d for d, *_ in lst).most_common(2)
            if len(c) > 1 and c[0][1] == c[1][1]:
                ties += 1
                continue
            it[k] = dict(domain=c[0][0], root=lst[0][1], root_src=lst[0][2])
        out[split] = (it, ties)
    return stats, off, out


def numeric_side(it):
    """Equal-standard-value pairs: different spelling, different root, not anagrams.
    Reads spellings and roots only."""
    byv = collections.defaultdict(list)
    for (_, stem), x in it.items():
        byv[sum(STD[c] for c in stem)].append((stem, x['root'], ''.join(sorted(stem))))
    M = anagram = 0
    for lst in byv.values():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                a, b = lst[i], lst[j]
                if a[0] == b[0] or a[1] == b[1]:
                    continue
                if a[2] == b[2]:
                    anagram += 1
                    continue
                M += 1
    return M, anagram


def semantic_side(it, n=300000, seed=7, length_matched=False):
    """Same level-3 domain rate among eligible cross-root pairs. Reads domains and roots only."""
    keys = list(it)
    byl = collections.defaultdict(list)
    for k in keys:
        byl[len(k[1])].append(k)
    pool = [k for k in keys if len(byl[len(k[1])]) > 1]
    rnd = random.Random(seed)
    same = tot = 0
    while tot < n:
        a = rnd.choice(pool)
        b = rnd.choice(byl[len(a[1])]) if length_matched else rnd.choice(keys)
        if a == b or a[1] == b[1] or it[a]['root'] == it[b]['root'] \
                or sorted(a[1]) == sorted(b[1]):
            continue
        tot += 1
        same += it[a]['domain'] == it[b]['domain']
    return same / tot


def mdr(M, q, deff, z=1.645 + 0.842):
    """Minimum detectable enrichment ratio, one-sided alpha 0.05, power 0.80."""
    return 1 + z * math.sqrt(deff * (1 - q) / (M * q))


def main(argv):
    stats, off, splits = qualify(argv[1], argv[2])
    rep = {'mapping': dict(stats), 'residual_offsets': {str(k): v for k, v in off.most_common(8)},
           'splits': {}}
    for split, (it, ties) in splits.items():
        M, anagram = numeric_side(it)
        q = semantic_side(it)
        ql = semantic_side(it, length_matched=True, seed=11)
        src = collections.Counter(x['root_src'] for x in it.values())
        rep['splits'][split] = dict(
            items=len(it), majority_ties_excluded=ties, root_source=dict(src),
            M_equal_value_pairs=M, anagram_pairs_excluded=anagram,
            q_all_pairs=round(q, 4), q_length_matched=round(ql, 4),
            expected_same_domain_under_null=round(M * ql),
            min_detectable_ratio={str(d): round(mdr(M, ql, d), 3) for d in (1, 4, 16, 64)})
    print(json.dumps(rep, indent=1, ensure_ascii=False))
    if len(argv) > 3:
        json.dump(rep, open(argv[3], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main(sys.argv)
