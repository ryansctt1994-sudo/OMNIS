"""GEMATRIA_002 Option B: confirmatory test (protocol: research/gematria/GEMATRIA_002_PREREG.md).

  python3 -I tools/gematria_confirm.py prefreeze <SDBH json> <wlc dir> <HebrewStrong.xml> [out.json]
      value-blind: root corroboration, guard counts, strata sizes. No domain meets a value.
  python3 -I tools/gematria_confirm.py decoy     <SDBH json> <wlc dir> <HebrewStrong.xml> [out.json]
      calibration: the whole pipeline with Gematria values shuffled among items (seeded).
      Reveals nothing about the real values; R should sit near 1.
  python3 -I tools/gematria_confirm.py run       <SDBH json> <wlc dir> <HebrewStrong.xml> [out.json]
      the confirmatory run. Only after the protocol is frozen in a commit.
"""
import collections, json, os, random, re, sys
import xml.etree.ElementTree as ET
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gematria_feasibility import units, norm, root_of, STD, DISCOVERY, POINTS  # noqa: E402

EXT = dict(STD, ך=500, ם=600, ן=700, ף=800, ץ=900)
FINAL = str.maketrans('ךםןףץ', 'כמנפצ')
MIN_STRATUM = 5
N_PERM_PRIMARY, N_PERM_SENS, N_BOOT = 10000, 2000, 2000
SESOI = 1.10
OVERRIDES = {'6304': '6299', '2425': '2421'}   # documented analytical overrides (steward, 11 Dec)
CODEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                     'research/gematria/GEMATRIA_002/domain_lists_draft.json')


# ---------------------------------------------------------------- Strong's roots
def strongs(path):
    ns = ''
    S = {}
    for e in ET.parse(path).getroot().iter():
        if not e.tag.endswith('entry'):
            continue
        ns = e.tag[:-5]
        i = e.get('id', '')
        if not i.startswith('H'):
            continue
        w = e.find(ns + 'w')
        src = e.find(ns + 'source')
        nxt = None
        prim = False
        if src is not None:
            txt = ''.join(src.itertext())
            prim = 'primitive' in txt
            ref = src.find(ns + 'w[@src]')
            if ref is not None and not prim:
                nxt = ref.get('src')[1:]
        S[i[1:]] = dict(word=POINTS.sub('', w.text or '') if w is not None else '', nxt=nxt)
    return S


def strongs_root(S, L, overrides=None):
    seen = set()
    while True:
        if overrides and L in overrides:
            L = overrides[L]
        e = S.get(L)
        if e is None or e['nxt'] is None or L in seen or len(seen) > 12:
            return L
        seen.add(L)
        L = e['nxt']


# ---------------------------------------------------------------- items
def build_items(sd_path, wlc):
    U = units(wlc)
    D = json.load(open(sd_path, encoding='utf-8-sig'))
    occ = collections.defaultdict(list)
    for e in D:
        codes = {norm(s) for s in (e.get('StrongCodes') or []) if s.startswith('H')}
        if not codes:
            continue
        for bf in e.get('BaseForms') or []:
            root, src = root_of(e, bf)
            for m in bf.get('LEXMeanings') or []:
                dc = [d['DomainCode'] for d in (m.get('LEXDomains') or [])]
                d3 = frozenset(c[:9] for c in dc if len(c) >= 9)
                d4 = frozenset(c[:12] for c in dc if len(c) >= 9)
                for r in m.get('LEXReferences') or []:
                    u = U.get((int(r[0:3]), int(r[3:6]), int(r[6:9])))
                    w = int(r[11:14]) // 2
                    if u and 1 <= w <= len(u) and u[w - 1]['L'] in codes:
                        x = u[w - 1]
                        if x['wid'] and x['core']:
                            occ[x['wid']].append((m['LEXID'], d3, d4, root, src))
    raw = {'discovery': collections.defaultdict(list), 'replication': collections.defaultdict(list)}
    for u in U.values():
        for x in u:
            if not (x['core'] and x['L'].isdigit()) or x['aram'] or not x['stem']:
                continue
            o = occ.get(x['wid'])
            if not o:
                continue
            d3 = set().union(*(a[1] for a in o))
            d4 = set().union(*(a[2] for a in o))
            split = 'discovery' if x['book'] in DISCOVERY else 'replication'
            raw[split][(x['L'], x['stem'])].append(dict(d3=d3, d4=d4, root=o[0][3], src=o[0][4],
                                                        morph=x['morph']))
    out = {}
    for split, R in raw.items():
        items = []
        for (L, stem), lst in R.items():
            single3 = [next(iter(z['d3'])) for z in lst if len(z['d3']) == 1]
            single4 = [next(iter(z['d4'])) for z in lst if len(z['d4']) == 1]

            def maj(v):
                c = collections.Counter(v).most_common(2)
                if not c or (len(c) > 1 and c[0][1] == c[1][1]):
                    return None
                return c[0][0]
            items.append(dict(L=L, stem=stem, n=len(lst), root=lst[0]['root'], src=lst[0]['src'],
                              d3=maj(single3), d4=maj(single4),
                              unanimous=bool(single3) and len(single3) == len(lst) and len(set(single3)) == 1,
                              morph=collections.Counter(z['morph'] for z in lst).most_common(1)[0][0]))
        out[split] = items
    return out


def formative(stem):
    s = stem.translate(FINAL)
    ini = s[0] if s[0] in 'מתהא' and len(s) > 3 else '-'
    fin = next((f for f in ('ות', 'ים', 'ית', 'ה') if s.endswith(f) and len(s) > len(f) + 1), '-')
    return ini + fin


def strata(items):
    """Hierarchical strata, finest level with >= MIN_STRATUM items (pre-specified)."""
    ns = sorted(it['n'] for it in items)
    q = [ns[int(len(ns) * k / 4)] for k in (1, 2, 3)]
    keys = []
    for it in items:
        m = it['morph']
        pos = m[:1]
        sub = m[2:4] if pos in 'NA' else (m[1:2] if pos == 'V' else '')
        fq = sum(it['n'] > t for t in q)
        ln = len(it['stem'])
        keys.append([(ln, pos, sub, fq, formative(it['stem'])), (ln, pos, sub, fq), (ln, pos, sub),
                     (ln, pos), (ln,), ()])
    final = [None] * len(items)
    for lev in range(6):
        cnt = collections.Counter(k[lev] for i, k in enumerate(keys) if final[i] is None)
        for i, k in enumerate(keys):
            if final[i] is None and (cnt[k[lev]] >= MIN_STRATUM or lev == 5):
                final[i] = (lev, k[lev])
    ids = {k: n for n, k in enumerate(sorted(set(final), key=repr))}
    return np.array([ids[k] for k in final]), collections.Counter(k[0] for k in final)


# ---------------------------------------------------------------- pairs (numeric side)
def guard_hit(root, stem):
    r = root.translate(FINAL)
    s = stem.translate(FINAL)
    if len(r) < 2 or len(r) > 4:
        return False
    it = iter(s)
    return all(ch in it for ch in r)


def pairs(items, value, rootkey, anagrams=False, guard=False):
    byv = collections.defaultdict(list)
    for i, it in enumerate(items):
        byv[value(it['stem'])].append(i)
    P = []
    for lst in byv.values():
        for a in range(len(lst)):
            for b in range(a + 1, len(lst)):
                i, j = lst[a], lst[b]
                A, B = items[i], items[j]
                if A['stem'] == B['stem'] or rootkey(A) == rootkey(B):
                    continue
                if not anagrams and sorted(A['stem']) == sorted(B['stem']):
                    continue
                if guard and (guard_hit(A['root'], B['stem']) or guard_hit(B['root'], A['stem'])):
                    continue
                P.append((i, j))
    return np.array(P, dtype=np.int64).reshape(-1, 2)


# ---------------------------------------------------------------- test (semantic side meets pairs here only)
def test(items, P, dkey, n_perm, seed, subsets=None):
    keep = [i for i, it in enumerate(items) if it[dkey] is not None]
    idx = {i: k for k, i in enumerate(keep)}
    P = np.array([(idx[i], idx[j]) for i, j in P if i in idx and j in idx], dtype=np.int64).reshape(-1, 2)
    its = [items[i] for i in keep]
    codes = {d: n for n, d in enumerate(sorted({it[dkey] for it in its}))}
    dom = np.array([codes[it[dkey]] for it in its])
    st, levels = strata(its)
    # exact null expectation per pair
    nd = len(codes)
    F = np.zeros((st.max() + 1, nd))
    np.add.at(F, (st, dom), 1)
    n_s = F.sum(1)
    si, sj = st[P[:, 0]], st[P[:, 1]]
    same_st = si == sj
    p0 = np.where(same_st,
                  (F[si] * (F[si] - 1)).sum(1) / np.maximum(n_s[si] * (n_s[si] - 1), 1),
                  (F[si] * F[sj]).sum(1) / np.maximum(n_s[si] * n_s[sj], 1))
    same = (dom[P[:, 0]] == dom[P[:, 1]]).astype(float)
    T, E = same.sum(), p0.sum()
    # permutation
    rng = np.random.default_rng(seed)
    base = np.argsort(st, kind='stable')
    masks = {k: np.isin(P, v).any(1) for k, v in (subsets or {}).items()}
    sub_obs = {k: (same[m].sum(), p0[m].sum(), int(m.sum())) for k, m in masks.items()}
    ge = 0
    sub_ge = collections.Counter()
    for _ in range(n_perm):
        order = np.lexsort((rng.random(len(st)), st))
        nd_ = np.empty_like(dom)
        nd_[base] = dom[order]
        s = nd_[P[:, 0]] == nd_[P[:, 1]]
        ge += s.sum() >= T
        for k, m in masks.items():
            sub_ge[k] += s[m].sum() >= sub_obs[k][0]
    # cluster bootstrap over roots
    roots = {r: n for n, r in enumerate(sorted({it['root'] for it in its}))}
    ri = np.array([roots[it['root']] for it in its])
    Rb = []
    for _ in range(N_BOOT):
        c = rng.multinomial(len(roots), np.full(len(roots), 1 / len(roots)))
        w = c[ri[P[:, 0]]] * c[ri[P[:, 1]]]
        if (w * p0).sum() > 0:
            Rb.append((w * same).sum() / (w * p0).sum())
    Rb = np.array(Rb)
    res = dict(items=len(its), pairs=int(len(P)), observed_same_domain=int(T), expected_under_null=round(E, 1),
               R=round(T / E, 4) if E else None, p_one_sided=round((1 + ge) / (1 + n_perm), 5),
               ci90=[round(float(np.quantile(Rb, .05)), 4), round(float(np.quantile(Rb, .95)), 4)],
               ci95=[round(float(np.quantile(Rb, .025)), 4), round(float(np.quantile(Rb, .975)), 4)],
               strata=int(st.max() + 1), strata_level_use=dict(sorted(levels.items())), n_perm=n_perm)
    if masks:
        res['subsets'] = {k: dict(pairs=v[2], observed=int(v[0]), expected=round(v[1], 2),
                                  R=round(v[0] / v[1], 3) if v[1] else None,
                                  p_one_sided=round((1 + sub_ge[k]) / (1 + n_perm), 4))
                          for k, v in sub_obs.items()}
    return res


def holm(ps):
    order = sorted(ps, key=ps.get)
    out, run = {}, 0.0
    for r, k in enumerate(order):
        run = max(run, min(1.0, ps[k] * (len(order) - r)))
        out[k] = round(run, 4)
    return out


# ---------------------------------------------------------------- main
def main(argv):
    mode, sd, wlc, strong = argv[1:5]
    S = strongs(strong)
    splits = build_items(sd, wlc)
    std = lambda s: sum(STD[c] for c in s)
    ext = lambda s: sum(EXT[c] for c in s)
    rk_sdbh = lambda it: it['root']
    rk_str_raw = lambda it: strongs_root(S, it['L'])
    rk_str_ovr = lambda it: strongs_root(S, it['L'], OVERRIDES)
    rep = {'mode': mode}
    if mode == 'prefreeze':
        for split, items in splits.items():
            agree = sum(POINTS.sub('', S.get(strongs_root(S, it['L']), {}).get('word', '')) == it['root']
                        for it in items)
            explicit = [it for it in items if it['src'] == 'related-lemma']
            agree_ex = sum(S.get(strongs_root(S, it['L']), {}).get('word', '') == it['root'] for it in explicit)
            base = pairs(items, std, rk_sdbh)
            g = pairs(items, std, rk_sdbh, guard=True)
            rep[split] = dict(items=len(items),
                              items_with_d3=sum(it['d3'] is not None for it in items),
                              strongs_root_agrees_with_sdbh=f"{agree}/{len(items)}",
                              strongs_agrees_on_explicit_sdbh_roots=f"{agree_ex}/{len(explicit)}",
                              eligible_pairs=int(len(base)), pairs_after_root_guard=int(len(g)),
                              removed_by_guard=int(len(base) - len(g)))
    else:
        if mode == 'decoy':
            rnd = random.Random(20261211)
            for items in splits.values():
                vals = [std(it['stem']) for it in items]
                rnd.shuffle(vals)
                for it, v in zip(items, vals):
                    it['decoy'] = v
        codex = json.load(open(CODEX, encoding='utf-8'))
        for split, items in splits.items():
            if mode == 'decoy':
                lut = {it['stem']: it['decoy'] for it in items}   # stems shared by lemmas take one decoy
                std_v = lambda s, lut=lut: lut[s]
            else:
                std_v = std
            subsets = {d: [i for i, it in enumerate(items) if it['L'] in set(ls)] for d, ls in codex.items()}
            P = pairs(items, std_v, rk_sdbh)
            r = {'primary': test(items, P, 'd3', N_PERM_PRIMARY, 1, subsets)}
            ps = {k: v['p_one_sided'] for k, v in r['primary']['subsets'].items() if v['pairs']}
            r['primary']['codex_holm'] = holm(ps)
            sens = {
                'S1_level4': (P, 'd4', items),
                'S3_anagrams_included': (pairs(items, std_v, rk_sdbh, anagrams=True), 'd3', items),
                'S4_root_guard': (pairs(items, std_v, rk_sdbh, guard=True), 'd3', items),
                'S5a_strongs_roots_original': (pairs(items, std_v, rk_str_raw), 'd3', items),
                'S5b_strongs_roots_with_overrides': (pairs(items, std_v, rk_str_ovr), 'd3', items),
            }
            una = [dict(it, d3=it['d3'] if it['unanimous'] else None) for it in items]
            sens['S6_unanimous_only'] = (P, 'd3', una)
            sens['S7_explicit_roots_only'] = (P, 'd3', [dict(it, d3=it['d3'] if it['src'] == 'related-lemma' else None)
                                                        for it in items])
            if mode != 'decoy':
                sens['S8_extended_value'] = (pairs(items, ext, rk_sdbh), 'd3', items)
            for k, (PP, dk, its) in sens.items():
                r[k] = test(its, PP, dk, N_PERM_SENS, 2)
            rep[split] = r
    print(json.dumps(rep, indent=1, ensure_ascii=False))
    if len(argv) > 5:
        json.dump(rep, open(argv[5], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main(sys.argv)
