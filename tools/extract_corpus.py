#!/usr/bin/env python3
"""Inert, deterministic extraction of the CATHEDRAL corpus into data/extracts/.

Rules this tool enforces:
  * Source files are never modified. Every source hash is checked against the
    handoff MANIFEST before anything is read.
  * HTML is parsed as text. <script> bodies are never executed: the data tables
    inside them are read with a small literal parser that understands only
    strings, numbers, arrays, objects, true/false/null. Template interpolation
    (${...}), function calls and regex literals are refused.
  * Computational-governance material is excluded from the sacred library.
    Whole sections and individual sentences that match the exclusion rules are
    dropped and written to data/extracts/_exclusions.json, so every omission is
    visible and reviewable.
  * Missing manuscripts are not reconstructed.

Usage:  python3 -I tools/extract_corpus.py          (writes data/extracts)
        python3 -I tools/extract_corpus.py --check  (fails if output would change)
Stdlib only.
"""
import hashlib, html, json, re, sys, zipfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HANDOFF = ROOT / "corpus" / "handoff"
SRC = HANDOFF / "sources"
OUT = ROOT / "data" / "extracts"
SUPP = ROOT / "corpus" / "supplement"

# ---------------------------------------------------------------- exclusion rules
# Sentences mentioning these belong to the engineering / AI-governance layer of the
# portfolio, not to the sacred library. Matching is case-insensitive.
GOVERNANCE = re.compile(
    r"\b(software|kernel|runtime|engineering|enforcement|subsystem|permissions?|capability flags?|"
    r"quorum|provider|multi-agent|agent loops?|AI[- ]governance|governance (?:grammar|translation|tension|abstraction|architecture)|"
    r"adversarial-governance|fail-closed|Lucifer Latch|hardware|threat-model|prompt injection|credentials?|"
    r"incident response|operational (?:permission|authority|role)|O0 authority|machine capability|"
    r"execution credential|Phase 1\.\d+|V0 permits|FOUR_WINGED|wing enum|unittest|regression|benchmark|"
    r"DKS|DCL-\d+|manifest|hash(?:es)?|sha256|github|AI moral-status|namespace firewall)\b", re.I)

# Sentences that use governance words figuratively or as disclaimers; kept on review.
ALLOW = re.compile(r"MYTHIC RECOMPOSITION|creative reframing treats Archons|do not attribute these engineering formulations|"
                   r"not offices, not credentials|Project kernel of story", re.I)

EXCLUDED_SECTIONS = {
    # canon
    "glc:5.7": "AI failure as moral analogy: maps myth to software incidents",
    "glc:5.5": "Tikkun as governance grammar: governance translation",
    "glc:7.1": "Theology–AI Governance Bridge", "glc:7.2": "Theology–AI Governance Bridge",
    "glc:7.3": "Theology–AI Governance Bridge", "glc:Theology–AI Governance Bridge": "Theology–AI Governance Bridge",
    "glc:Document Control and Reader Contract": "document control and authority grades",
    "glc:Evidence and Authority": "evidence/authority ladders (governance)",
    "glc:Appendix B — Internal Source Ledger": "internal file ledger; cited by id only",
    # symbolica readme
    "sym:readme:3": "wing/actor permissions of the CHOIR kernel (computational)",
    "sym:readme:8": "build and test reproduction notes",
    "sym:readme:9": "review gates",
}
GLC_GOVERNANCE_CLAIMS = {"GLC-003", "GLC-020", "GLC-036", "GLC-037", "GLC-039"}
GLC_GOVERNANCE_Q = {"Q-13", "Q-14"}
HERMETIC_EXCLUDED_CONSTS = {
    "TRIZ40": "inventive-method engineering table", "OVERREACH": "regex claim checker (code)",
    "LENSES": "lens catalogue mixes engineering/TRIZ; only hermetic and neoplatonic lenses kept",
    "FAMILIES": "method families include engineering", "GRID": "UI layout", "ROOMS": "UI layout",
}
CODEX_KEEP_SECTIONS = {"II · The Twin Disciplines": "loom_only", "VI · The Guardian": "rabbit",
                       "IX · The Apocrypha": "all"}

exclusions = []


def log_excl(source, locator, reason, text=""):
    exclusions.append({"source": source, "locator": locator, "reason": reason,
                       "excerpt": text[:160]})


def scrub(source, locator, text):
    """Drop governance sentences. Returns the kept text."""
    kept = []
    for para in text.split("\n"):
        sents = re.split(r"(?<=[.;!?])\s+(?=[A-Z“\"(])", para)
        keep = []
        for s in sents:
            if GOVERNANCE.search(s) and not ALLOW.search(s):
                log_excl(source, locator, "governance sentence: " + GOVERNANCE.search(s).group(0), s)
            else:
                keep.append(s)
        if keep and not re.fullmatch(r"\d+\.", " ".join(keep).strip()):
            kept.append(" ".join(keep))
    return "\n".join(kept).strip()


# ---------------------------------------------------------------- integrity
def verify_manifest():
    bad = []
    for line in (HANDOFF / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        got = hashlib.sha256((HANDOFF / name).read_bytes()).hexdigest()
        if got != digest:
            bad.append(name)
    if bad:
        sys.exit("hash mismatch, refusing to extract: " + ", ".join(bad))


def verify_supplement():
    """The Golden Thread source supplement (v0.2.1) carries its own manifest."""
    bad = []
    for line in (SUPP / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256((SUPP / name).read_bytes()).hexdigest() != digest:
            bad.append(name)
    if bad:
        sys.exit("supplement hash mismatch, refusing to extract: " + ", ".join(bad))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- inert HTML
class TextOnly(HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}
    BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "li", "tr", "br", "section", "article",
             "header", "footer", "blockquote", "dt", "dd", "td", "th", "pre"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, t, a):
        if t in self.SKIP: self.skip += 1
        if t in self.BLOCK: self.out.append("\n")
        if t in ("h1", "h2", "h3", "h4") and not self.skip: self.out.append("#" * int(t[1]) + " ")

    def handle_endtag(self, t):
        if t in self.SKIP and self.skip: self.skip -= 1
        if t in self.BLOCK: self.out.append("\n")

    def handle_data(self, d):
        if not self.skip: self.out.append(d)


def html_text(path):
    p = TextOnly(); p.feed(path.read_text(encoding="utf-8"))
    t = re.sub(r"[ \t ]+", " ", "".join(p.out))
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def script_body(path):
    s = path.read_text(encoding="utf-8")
    m = re.search(r"<script[^>]*>(.*?)</script>", s, re.S)
    return m.group(1) if m else ""


# ---------------------------------------------------------------- safe literal parser
class Lit:
    """Parses a JS literal (no code). Raises on anything that is not plain data."""

    def __init__(self, s): self.s, self.i = s, 0

    def ws(self):
        while True:
            while self.i < len(self.s) and self.s[self.i] in " \t\r\n": self.i += 1
            if self.s.startswith("//", self.i):
                self.i = self.s.index("\n", self.i)
            elif self.s.startswith("/*", self.i):
                self.i = self.s.index("*/", self.i) + 2
            else:
                return

    def value(self):
        self.ws(); c = self.s[self.i]
        if c == "{": return self.obj()
        if c == "[": return self.arr()
        if c in "'\"`": return self.string()
        m = re.compile(r"-?(?:\d+\.?\d*|\.\d+)").match(self.s, self.i)
        if m:
            self.i = m.end(); v = float(m.group(0)); return int(v) if v.is_integer() else v
        m = re.compile(r"(true|false|null)\b").match(self.s, self.i)
        if m:
            self.i = m.end(); return {"true": True, "false": False, "null": None}[m.group(1)]
        raise ValueError(f"non-literal at {self.i}: {self.s[self.i:self.i+40]!r}")

    def string(self):
        q = self.s[self.i]; self.i += 1; out = []
        while self.s[self.i] != q:
            ch = self.s[self.i]
            if ch == "\\":
                nxt = self.s[self.i + 1]
                out.append({"n": "\n", "t": "\t"}.get(nxt, nxt)); self.i += 2; continue
            if q == "`" and self.s.startswith("${", self.i):
                raise ValueError("template interpolation refused")
            out.append(ch); self.i += 1
        self.i += 1; return "".join(out)

    def key(self):
        self.ws()
        if self.s[self.i] in "'\"": return self.string()
        m = re.compile(r"[A-Za-z_$][\w$]*|\d+").match(self.s, self.i)
        if not m: raise ValueError("bad key")
        self.i = m.end(); return m.group(0)

    def obj(self):
        self.i += 1; o = {}
        while True:
            self.ws()
            if self.s[self.i] == "}": self.i += 1; return o
            k = self.key(); self.ws()
            if self.s[self.i] != ":": raise ValueError("expected :")
            self.i += 1; o[k] = self.value(); self.ws()
            if self.s[self.i] == ",": self.i += 1

    def arr(self):
        self.i += 1; a = []
        while True:
            self.ws()
            if self.s[self.i] == "]": self.i += 1; return a
            a.append(self.value()); self.ws()
            if self.s[self.i] == ",": self.i += 1


def js_const(js, name):
    m = re.search(r"^\s*const " + re.escape(name) + r"\s*=", js, re.M)
    if not m: return None
    return Lit(js[m.end():]).value()


# ---------------------------------------------------------------- docx
def _ptext(px):
    return "".join(html.unescape(t) for t in re.findall(r"<w:t[^>]*>(.*?)</w:t>", px, re.S)).strip()


def docx_paras(path):
    """Body blocks in order: (style, text) for paragraphs, ("Row", [cells]) for table rows."""
    xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
    out = []
    for m in re.finditer(r"<w:tbl>.*?</w:tbl>|<w:p[ >].*?</w:p>", xml, re.S):
        blk = m.group(0)
        if blk.startswith("<w:tbl>"):
            for tr in re.findall(r"<w:tr[ >].*?</w:tr>", blk, re.S):
                cells = [" ".join(_ptext(p) for p in re.findall(r"<w:p[ >].*?</w:p>", tc, re.S)).strip()
                         for tc in re.findall(r"<w:tc>.*?</w:tc>", tr, re.S)]
                out.append(("Row", cells))
            continue
        st = re.search(r'<w:pStyle w:val="([^"]+)"', blk)
        txt = _ptext(blk)
        if txt: out.append((st.group(1) if st else "", txt))
    return out


# ================================================================ sources
def extract_glc():
    path = SRC / "GOD_LOGOS_CANON_v1.0_2026-08-30.docx"
    paras = docx_paras(path); recs = []
    sections, cur, book = [], None, ""
    for style, txt in paras:
        if style in ("Heading1", "Heading2"):
            if style == "Heading1": book = txt
            num = re.match(r"(\d+\.\d+)\s", txt)
            cur = {"key": num.group(1) if num else txt, "title": txt, "book": book, "lines": []}
            sections.append(cur)
        elif cur is not None:
            cur["lines"].append((style, txt))
    claims, qs, gloss = [], [], []
    for sec in sections:
        sid = "glc:" + sec["key"]
        lines = sec["lines"]
        if sec["title"].startswith("Appendix A"):
            for st, row in lines:
                if st != "Row" or not row[0].startswith("GLC-"): continue
                cid, prop, typ, ev, auth, status = row[:6]
                if cid in GLC_GOVERNANCE_CLAIMS:
                    log_excl("SRC-GLC", "Appendix A " + cid, "governance claim", prop); continue
                claims.append({"id": "glc:" + cid, "source": "SRC-GLC", "locator": "Appendix A, " + cid,
                               "text": prop, "fields": {"type": typ, "evidence": ev, "authority": auth, "status": status}})
            continue
        if sec["title"].startswith("Appendix C") or sec["title"] == "Priority Order":
            for st, row in lines:
                if st != "Row" or not re.fullmatch(r"Q-\d\d", row[0]): continue
                c = row[0]
                if c in GLC_GOVERNANCE_Q:
                    log_excl("SRC-GLC", "Appendix C " + c, "AI/technical namespace workstream", row[1]); continue
                qs.append({"id": "glc:" + c, "source": "SRC-GLC", "locator": "Appendix C, " + c,
                           "text": row[2], "fields": {"workstream": row[1]}})
            prio = [t for st, t in lines if st.startswith("List")]
            if prio:
                qs.append({"id": "glc:priority", "source": "SRC-GLC", "locator": "Appendix C, Priority Order",
                           "title": "Priority order",
                           "text": scrub("SRC-GLC", "Appendix C, Priority Order", "\n".join(f"{i+1}. {t}" for i, t in enumerate(prio)))})
            continue
        if sec["title"].startswith("Appendix D"):
            for st, row in lines[1:]:
                if st != "Row": continue
                term, meaning = row[0], row[1]
                if term in ("Authority", "O0", "Forge", "Witness", "Evidence"):
                    log_excl("SRC-GLC", "Appendix D " + term, "governance glossary term", meaning); continue
                if term == "Logos" and "; in project architecture" in meaning:
                    meaning, cut = meaning.split("; in project architecture", 1)
                    log_excl("SRC-GLC", "Appendix D Logos", "architecture sense of the term", "in project architecture" + cut)
                    meaning += "."
                gloss.append({"id": "glc:gloss:" + term.lower(), "source": "SRC-GLC",
                              "locator": "Appendix D, “" + term + "”", "text": scrub("SRC-GLC", "Appendix D " + term, meaning),
                              "fields": {"term": term}})
            continue
        if sid in EXCLUDED_SECTIONS or sec["book"].startswith("Theology–AI"):
            log_excl("SRC-GLC", sec["title"], EXCLUDED_SECTIONS.get(sid, "Theology–AI Governance Bridge"),
                     " ".join(t if isinstance(t, str) else " | ".join(t) for st, t in lines)); continue
        def fmt(st, t):
            if st == "Row": return " | ".join(t)
            return ("• " if st.startswith("List") else "") + t
        body = "\n".join(fmt(st, t) for st, t in lines if st != "CanonSource")
        cites = [t.replace("Sources: ", "") for st, t in lines if st == "CanonSource"]
        text = scrub("SRC-GLC", sec["title"], body)
        if not text: continue
        loc = (sec["book"].split(" — ")[0] + ", §" + sec["key"]) if re.match(r"\d", sec["key"]) else sec["title"]
        recs.append({"id": sid, "source": "SRC-GLC", "locator": loc, "title": sec["title"], "text": text,
                     "fields": {"internal_sources": cites}})
    head = [t for st, t in paras if st == "CanonAxiom"]
    recs.append({"id": "glc:axioms", "source": "SRC-GLC", "locator": "Title page, canon axioms",
                 "title": "Canon axioms", "text": "\n".join(head)})
    return recs + claims + qs + gloss


def extract_divine_atlas():
    recs = []
    for num, sid, pre in (("XIV", "SRC-DA14", "da14"), ("XV", "SRC-DA15", "da15"), ("XVI", "SRC-DA16", "da16")):
        text = (SRC / f"Divine_Atlas_{num}" / "RESEARCH.md").read_text(encoding="utf-8")
        title = text.splitlines()[0].lstrip("# ").strip()
        for part in re.split(r"^## ", text, flags=re.M)[1:]:
            head, _, body = part.partition("\n")
            rows = [l for l in body.splitlines() if l.startswith("|")]
            if rows and len(rows) > 2:
                cols = [c.strip() for c in rows[0].strip("|").split("|")]
                for r in rows[2:]:
                    cells = [c.strip() for c in r.strip("|").split("|")]
                    key = cells[0] if re.fullmatch(r"X[IV]+-\d\d", cells[0]) else cells[1]
                    rid = f"{pre}:{key}"
                    recs.append({"id": rid, "source": sid, "locator": f"{title} · “{head.strip()}” · row {key}",
                                 "title": key, "text": scrub(sid, key, "; ".join(f"{c}: {v}" for c, v in zip(cols, cells))),
                                 "fields": dict(zip(cols, cells))})
                body = "\n".join(l for l in body.splitlines() if not l.startswith("|"))
            if head.lower().startswith(("source registry", "sources consulted")):
                urls = re.findall(r"https?://\S+", body)
                recs.append({"id": f"{pre}:sources", "source": sid, "locator": f"{title} · “{head.strip()}”",
                             "title": "Sources consulted", "text": f"{len(urls)} online text witnesses listed.",
                             "fields": {"urls": urls}})
                continue
            clean = scrub(sid, head.strip(), body.strip())
            if clean:
                slug = re.sub(r"[^a-z0-9]+", "-", head.lower()).strip("-")[:40]
                recs.append({"id": f"{pre}:{slug}", "source": sid, "locator": f"{title} · “{head.strip()}”",
                             "title": head.strip(), "text": clean})
    return recs


def extract_symbolica():
    atlas = json.loads((SRC / "SYMBOLICA_1_0" / "atlas.json").read_text(encoding="utf-8"))
    recs = []
    for i, o in enumerate(atlas["orders"]):
        if "engineering_reference" in o:
            log_excl("SRC-SYM-ATLAS", f"orders[{i}].engineering_reference", "computational mapping", o["engineering_reference"])
        f = {k: v for k, v in o.items() if k != "engineering_reference"}
        recs.append({"id": f"sym:orders[{i}]", "source": "SRC-SYM-ATLAS", "locator": f"atlas.json orders[{i}]",
                     "title": o["order"], "text": "; ".join(f"{k}: {v}" for k, v in f.items()), "fields": f})
    for k in ("four_winged", "acting_orders"):
        log_excl("SRC-SYM-ATLAS", k, "kernel permission set", json.dumps(atlas[k]))
    for i, w in enumerate(atlas["wing_pairs"]):
        recs.append({"id": f"sym:wing_pairs[{i}]", "source": "SRC-SYM-ATLAS", "locator": f"atlas.json wing_pairs[{i}]",
                     "title": w["kernel"], "text": f"{w['kernel']}: {' / '.join(w['symbolic'])}",
                     "fields": {"wing": w["kernel"], "symbolic": w["symbolic"]}})
    for s in atlas["sources"]:
        recs.append({"id": f"sym:{s['id']}", "source": "SRC-SYM-ATLAS", "locator": f"atlas.json sources {s['id']}",
                     "title": s["locator"], "text": scrub("SRC-SYM-ATLAS", s["id"], f"{s['finding']} Limit: {s['limit']}"),
                     "fields": {"cites": s["locator"], "url": s["url"]}})
    readme = (SRC / "SYMBOLICA_1_0" / "README.md").read_text(encoding="utf-8")
    for part in re.split(r"^## ", readme, flags=re.M)[1:]:
        head, _, body = part.partition("\n")
        m = re.match(r"(\d+)\. ", head)
        key = m.group(1) if m else "purpose"
        rid = f"sym:readme:{key}"
        if rid in EXCLUDED_SECTIONS:
            log_excl("SRC-SYM-README", head, EXCLUDED_SECTIONS[rid], body); continue
        body = "\n".join(l for l in body.splitlines() if not l.startswith("|"))
        recs.append({"id": rid, "source": "SRC-SYM-README", "locator": f"README.md § “{head.strip()}”",
                     "title": head.strip(), "text": scrub("SRC-SYM-README", head, body.strip())})
    return recs


HERMETIC_FILES = {1: "HERMETIC (1) (1).html", 2: "HERMETIC (2) (1).html", 3: "HERMETIC (3) (1).html",
                  4: "HERMETIC (4) (1).html", 5: "HERMETIC (5).html"}


def extract_hermetic():
    js = {n: script_body(SRC / f) for n, f in HERMETIC_FILES.items()}
    for n in js:
        for c in HERMETIC_EXCLUDED_CONSTS:
            if re.search(r"^\s*const " + c + r"\b", js[n], re.M):
                log_excl(f"SRC-HERM{n}", f"script const {c}", HERMETIC_EXCLUDED_CONSTS[c])

    def editions(name):
        vals = {}
        for n in sorted(js):
            v = js_const(js[n], name)
            if v is not None: vals[n] = json.dumps(v, ensure_ascii=False, sort_keys=True)
        return vals

    recs = []

    def add(name, prefer, make):
        vals = editions(name)
        if not vals: return
        groups = {}
        for n, v in vals.items(): groups.setdefault(v, []).append(n)
        for v, eds in groups.items():
            data = json.loads(v); ed = prefer if prefer in eds else max(eds)
            make(data, ed, sorted(eds))

    # Scenes are compared one by one across editions, so a scene that is identical in
    # editions 3 and 4 becomes one record carrying both edition numbers.
    seen = {}
    for n in sorted(js):
        data = js_const(js[n], "SCENES_CANON")
        for i, sc in enumerate(data or []):
            key = (sc["id"], sc["text"])
            if key in seen:
                seen[key]["fields"]["editions"].append(n)
                seen[key]["source"], seen[key]["locator"] = f"SRC-HERM{n}", f"{HERMETIC_FILES[n]} · script const SCENES_CANON[{i}]"
                continue
            rid = f"herm:scene:{sc['id']}"
            if any(r["id"] == rid for r in seen.values()): rid += f":ed{n}"
            seen[key] = {"id": rid, "source": f"SRC-HERM{n}", "locator": f"{HERMETIC_FILES[n]} · script const SCENES_CANON[{i}]",
                         "title": f"{sc['act']} · {sc['title']}", "text": sc["text"],
                         "fields": {"act": sc["act"], "editions": [n]}}
    recs.extend(seen.values())

    def acts(data, ed, eds):
        for i, a in enumerate(data):
            recs.append({"id": f"herm:act:{a['n']}", "source": f"SRC-HERM{ed}",
                         "locator": f"{HERMETIC_FILES[ed]} · script const ACTS[{i}]", "title": f"Act {a['n']} · {a['title']}",
                         "text": a["beat"], "fields": {"factions": a["factions"], "editions": eds}})
    add("ACTS", 4, acts)

    def factions(data, ed, eds):
        for i, f in enumerate(data):
            recs.append({"id": f"herm:faction:{f['id']}", "source": f"SRC-HERM{ed}",
                         "locator": f"{HERMETIC_FILES[ed]} · script const FACTIONS[{i}]", "title": f["name"],
                         "text": f"Virtue: {f['virtue']}. {f['flaw']} Overreach: {f['overreach']} Becomes: {f['becomes']}",
                         "fields": {**f, "editions": eds}})
    add("FACTIONS", 4, factions)

    def rules(data, ed, eds):
        recs.append({"id": "herm:table_rules", "source": f"SRC-HERM{ed}", "locator": f"{HERMETIC_FILES[ed]} · script const TABLE_RULES",
                     "title": "Rules of the Table", "text": "\n".join(f"{a}. {b}" for a, b in data),
                     "fields": {"rules": data, "editions": eds}})
    add("TABLE_RULES", 4, rules)

    def seph(data, ed, eds):
        for i, s in enumerate(data):
            recs.append({"id": f"herm:seph:{s['id'].lower()}", "source": f"SRC-HERM{ed}",
                         "locator": f"{HERMETIC_FILES[ed]} · script const SEPH[{i}]", "title": s["id"],
                         "text": f"{s['n']}. {s['id']} — {s['title']}; sphere {s['sphere']}",
                         "fields": {"n": s["n"], "title": s["title"], "sphere": s["sphere"], "editions": eds}})
    add("SEPH", 5, seph)

    trumps = js_const(js[4], "TRUMPS")

    def paths(data, ed, eds, const):
        for i, p in enumerate(data):
            recs.append({"id": f"herm:path:{p[0]}", "source": f"SRC-HERM{ed}",
                         "locator": f"{HERMETIC_FILES[ed]} · script const {const}[{i}]", "title": f"Path {p[0]}",
                         "text": f"Path {p[0]}: {p[1]}–{p[2]}, letter {p[3]}, trump {trumps[p[4]]}, attribution {p[5]}",
                         "fields": {"n": p[0], "from": p[1], "to": p[2], "letter": p[3], "trump": trumps[p[4]],
                                    "attribution": p[5], "editions": eds}})
    base = editions("BASE_PATHS"); early = editions("PATHS")
    same = early.get(5) == base.get(4)
    data = json.loads(base[4]); paths(data, 4, sorted(set(base) | ({5} if same else set())), "BASE_PATHS")

    trad = json.loads(editions("TRADITIONS")[4])
    for k, t in trad.items():
        recs.append({"id": f"herm:tradition:{k}", "source": "SRC-HERM4", "locator": f"{HERMETIC_FILES[4]} · script const TRADITIONS.{k}",
                     "title": t["name"], "text": t["source"],
                     "fields": {"names": {trumps[int(i)]: n for i, n in t["names"].items()},
                                "paths": {p: {"trump": trumps[v["ti"]], "attribution": v["attr"]} for p, v in t["paths"].items()},
                                "editions": sorted(editions("TRADITIONS"))}})
    neo = json.loads(editions("NEOPLATONIC")[4])
    recs.append({"id": "herm:neoplatonic", "source": "SRC-HERM4", "locator": f"{HERMETIC_FILES[4]} · script const NEOPLATONIC",
                 "title": "Neoplatonic reading of the sefirot", "text": "; ".join(f"{k} → {v}" for k, v in neo.items()),
                 "fields": {"map": neo, "editions": sorted(editions("NEOPLATONIC"))}})
    lenses = js_const(js[4], "LENSES")
    for i, l in enumerate(lenses):
        if l["id"] in ("hermetic", "neoplatonic"):
            recs.append({"id": f"herm:lens:{l['id']}", "source": "SRC-HERM4", "locator": f"{HERMETIC_FILES[4]} · script const LENSES[{i}]",
                         "title": l["name"], "text": f"Lineage: {l['lineage']}. Prompts: " + " ".join(l["prompts"]),
                         "fields": {"lineage": l["lineage"], "prompts": l["prompts"]}})
    w = js_const(js[4], "WARRANTS")
    for k, v in w.items():
        recs.append({"id": f"herm:warrant:{k}", "source": "SRC-HERM4", "locator": f"{HERMETIC_FILES[4]} · script const WARRANTS.{k}",
                     "title": v["name"], "text": f"Certifies {v['certifies']}; cannot certify {v['cannot']}.", "fields": v})
    return recs


def extract_codex_mythos():
    text = html_text(SRC / "codex-mythos.html")
    recs = []
    parts = re.split(r"\n(?=[IVX]+ · )", text)
    for p in parts:
        head = p.split("\n", 1)[0].strip()
        mode = CODEX_KEEP_SECTIONS.get(head)
        if not mode:
            log_excl("SRC-CODEX-MYTHOS", head, "engineering lineage, works, instruments, gates or litany", p[:200]); continue
        lines = [l.strip() for l in p.split("\n")[1:] if l.strip()]
        dropped = [l for l in lines if l.startswith("//")]
        for d in dropped: log_excl("SRC-CODEX-MYTHOS", head, "ledger/witness-roster note", d)
        lines = [l for l in lines if not l.startswith("//")]
        if mode == "loom_only":
            keep = [l for l in lines if l.startswith(("The Loom weaves", "Everything it says is narrative",
                                                      "Beautiful names are permitted", "Forge and Loom must never merge"))]
            recs.append({"id": "codex:loom", "source": "SRC-CODEX-MYTHOS", "locator": f"Codex Mythos · {head} · “The Loom”",
                         "title": "The Loom", "text": scrub("SRC-CODEX-MYTHOS", head, "\n".join(keep))})
        elif mode == "rabbit":
            keep = [l for l in lines if not l.startswith("##") and l != "•ㅅ•"]
            recs.append({"id": "codex:rabbit", "source": "SRC-CODEX-MYTHOS", "locator": f"Codex Mythos · {head}",
                         "title": "The Rabbit", "text": scrub("SRC-CODEX-MYTHOS", head, "\n".join(keep))})
        else:
            body = "\n".join(lines)
            for sub in re.split(r"\n(?=(?:Dramatis Personae|Iconography|The Mirror|Standing of the Apocrypha)\n)", body):
                name = sub.split("\n", 1)[0]
                if name.startswith("##"): continue
                slug = re.sub(r"[^a-z]+", "-", name.lower()).strip("-")
                recs.append({"id": f"codex:apocrypha:{slug}", "source": "SRC-CODEX-MYTHOS",
                             "locator": f"Codex Mythos · {head} · “{name}”", "title": name,
                             "text": scrub("SRC-CODEX-MYTHOS", name, "\n".join(sub.split("\n")[1:]))})
    return recs


def extract_proposal():
    text = (ROOT / "corpus" / "conversation" / "lux-ordo-os-proposal.md").read_text(encoding="utf-8")
    recs = []
    for part in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = part.partition("\n")
        key = head.split(" ", 1)[0].strip("§")
        if head.startswith("§II "):
            for n, name, desc in re.findall(r"^([IVX]+) — (.+)\n(.+)$", body, re.M):
                recs.append({"id": f"os:sphere:{n}", "source": "SRC-OS-PROPOSAL", "locator": f"Proposal §II, Sphere {n}",
                             "title": name, "text": desc})
        elif head.startswith("§III"):
            for name, fn in re.findall(r"^\| ([A-Z][^|]+?) \| ([^|]+?) \|$", body, re.M):
                if name == "Application": continue
                recs.append({"id": "os:thread:" + re.sub(r"[^a-z]+", "-", name.lower()).strip("-"), "source": "SRC-OS-PROPOSAL",
                             "locator": f"Proposal §III, “{name}”", "title": name, "text": fn})
        elif head.startswith("§V "):
            for name, v in re.findall(r"^(\w+) — (\w+)$", body, re.M):
                recs.append({"id": f"os:choir:{name.lower()}", "source": "SRC-OS-PROPOSAL", "locator": f"Proposal §V, {name}",
                             "title": name, "text": f"{name} — {v}", "fields": {"virtue": v}})
        elif head.startswith("§VII"):
            for name, v in re.findall(r"^(\w+) — (\w+)$", body, re.M):
                recs.append({"id": f"os:greatwork:{name.lower()}", "source": "SRC-OS-PROPOSAL",
                             "locator": f"Proposal §VII, {name}", "title": name, "text": f"{name} — {v}"})
        elif head.startswith("The complete vision"):
            for work, verb, role in re.findall(r"^\* (?:The )?(.+?) (provides|preserves) (.+)\.$", body, re.M):
                recs.append({"id": "os:vision:" + re.sub(r"[^a-z]+", "-", work.lower()).strip("-"), "source": "SRC-OS-PROPOSAL",
                             "locator": f"Proposal, “The complete vision”, {work}", "title": work,
                             "text": f"{work} {verb} {role}.", "fields": {"role": role}})
        elif head.startswith("Handoff"):
            recs.append({"id": "os:handoff-note", "source": "SRC-HANDOFF-NOTE", "locator": "Handoff message, 2026-12-03",
                         "title": "Handoff note", "text": body.strip()})
        elif head.startswith("§I "):
            recs.append({"id": "os:geometry", "source": "SRC-OS-PROPOSAL", "locator": "Proposal §I", "title": "Inherited geometry",
                         "text": body.strip()})
    return recs


def extract_links():
    d = json.loads((HANDOFF / "import" / "source-links.json").read_text(encoding="utf-8"))
    recs = [{"id": "links:" + re.sub(r"[^a-z0-9]+", "-", s["title"].lower()).strip("-"), "source": "SRC-LINKS",
             "locator": f"import/source-links.json · {s['title']}", "title": s["title"],
             "text": f"Reference only; document bytes not included. Locator: {s['locator']}.", "fields": s}
            for s in d["sources"]]
    for m in d["missing"]:
        recs.append({"id": "links:missing:" + re.sub(r"[^a-z0-9]+", "-", m.lower()).strip("-"), "source": "SRC-LINKS",
                     "locator": "import/source-links.json · missing", "title": m, "text": f"Listed as missing: {m}."})
    return recs



# ---------------------------------------------------------------- v0.2.1 supplement
def _slug(t):
    import unicodedata
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", t.lower().replace("ḥ", "h")).strip("-")


CS_LABELS = {"CORE CANON": "codex_core", "CORE CANON — MYTHIC EVENT": "codex_core_mythic",
             "INTERPRETIVE CANON": "codex_interpretive", "SYNTHESIS": "codex_synthesis"}
CS_EXCLUDE_PROVENANCE = ("Architecture alignment:", "MYTHOS imagines.")


def extract_codex_sophia():
    """CODEX SOPHIA — Canon of the Weaver, Edition 1.0. Read as XML text; nothing in the file is run.
    Each passage records the canon label the document itself places over it (`canon_label`) and whether
    that label sits on the section (`label_placement: section`) or is carried from an earlier section of
    the same book (`carried`). Sections under no label are `unlabelled`; Appendix C rows are kept as rows."""
    path = SUPP / "sources" / "Codex_Sophia_Canon_of_the_Weaver.docx"
    paras = docx_paras(path)
    S = "SRC-CODEX-SOPHIA"
    recs, book, label, label_from, sec = [], "", None, None, None

    def rec(id_, title, text, **f):
        recs.append({"id": id_, "source": S, "locator": f["loc"], "title": title, "text": text,
                     "fields": {k: v for k, v in f.items() if k != "loc" and v is not None}})

    def flush():
        if sec and sec["lines"]:
            lab = sec["label"]
            place = None
            if lab:
                place = sec["label_here"] or ("carried from " + sec["label_from"])
            rec(sec["id"], sec["title"], "\n".join(sec["lines"]), loc=sec["loc"], book=sec["book"],
                canon_label=lab or "unlabelled", label_placement=place)

    front = []
    for i, (style, txt) in enumerate(paras):
        if style == "Heading1":
            flush(); sec = None
            book, label, label_from = txt, None, None
            if txt.startswith("Book V"):
                pass
            continue
        if style == "CanonLabel":
            label = txt
            if sec is not None and not sec["lines"]:
                sec["label"], sec["label_here"], label_from = txt, "section", sec["loc"]
            else:
                label_from = "book"   # placed under the book heading, before any section
            continue
        if style == "Heading2":
            flush()
            m = re.match(r"(\d+)\.\s+(.*)", txt)
            lm = re.match(r"([IVX]+)\.\s+(.*)", txt)
            if book.startswith("Book V"):
                key, loc = "law:" + lm.group(1), f"Book V, Law {lm.group(1)}"
            elif book.startswith("Appendix D"):
                key, loc = "appendix-d:" + m.group(1), f"Appendix D, step {m.group(1)}"
            elif m:
                key, loc = m.group(1), f"{book.split(' — ')[0]}, §{m.group(1)}"
            else:
                key, loc = _slug(book.split(" — ")[0] + " " + txt), f"{book}, {txt}"
            if txt == "Canon Status Key":
                key, loc = "status-key", "Preface, Canon Status Key"
            if txt == "Representative Lines":
                key, loc = "appendix-b:lines", "Appendix B, Representative Lines"
            here = "under the book heading" if label_from == "book" else False
            sec = {"id": "cs:" + key, "title": txt, "book": book, "loc": loc, "lines": [],
                   "label": label, "label_here": here, "label_from": label_from}
            continue
        if style == "Row":
            cells = [c for c in txt]
            if len(cells) == 1:  # call-out box: first words are its caption
                m = re.match(r"(Canonical Function|Prime Boundary|Canonical Equation|Continuity Rule|Heart of the Reconciliation)(.*)", cells[0], re.S)
                cap, body = (m.group(1), m.group(2).strip()) if m else ("Note", cells[0])
                if sec is not None:
                    sec["lines"].append(f"[{cap}] {body}")
                else:
                    rec("cs:" + _slug(cap), cap, body, loc=f"{book or 'Front matter'}, {cap} box", book=book or "Front matter",
                        canon_label="unlabelled")
            elif book.startswith("Appendix C"):
                if cells[0] == "Dimension": continue
                rec("cs:matrix:" + _slug(cells[0]), cells[0], f"{cells[0]}: {cells[1]}", loc=f"Appendix C, row “{cells[0]}”",
                    book=book, dimension=cells[0], statement=cells[1], matrix_status=cells[2])
            elif book.startswith("Appendix A"):
                if cells[0].startswith("Sense"): continue
                sec_a = {"id": "cs:appendix-a", "title": "Sensory Lexicon"}
                if not recs or recs[-1]["id"] != "cs:appendix-a":
                    rec("cs:appendix-a", "Appendix A — Sensory Lexicon", "", loc="Appendix A", book=book, canon_label="unlabelled")
                recs[-1]["text"] = (recs[-1]["text"] + "\n" if recs[-1]["text"] else "") + f"{cells[0]}: {cells[1]}"
            elif sec is not None and sec["title"] == "Canon Status Key":
                if cells[0] == "Status": continue
                sec["lines"].append(f"{cells[0]}: {cells[1]}")
            continue
        # body text
        if book.startswith("Provenance"):
            if txt.startswith(CS_EXCLUDE_PROVENANCE):
                log_excl(S, "Provenance Note", "Symmind architecture and governance alignment (computational layer)", txt)
                continue
            if not recs or recs[-1]["id"] != "cs:provenance":
                rec("cs:provenance", "Provenance Note", txt, loc="Provenance Note", book=book, canon_label="unlabelled")
            else:
                recs[-1]["text"] += "\n" + txt
            continue
        if sec is None:
            if book.startswith("Preface"):
                sec = {"id": "cs:preface", "title": "Preface: How to Read This Codex", "book": book, "loc": "Preface",
                       "lines": [], "label": label, "label_here": "under the book heading", "label_from": "book"}
            elif book.startswith("Appendix B"):
                sec = {"id": "cs:appendix-b", "title": "Voice & Dialogue Guide", "book": book, "loc": "Appendix B",
                       "lines": [], "label": None, "label_here": False, "label_from": None}
            elif not book:
                front.append((style, txt)); continue
            else:
                continue
        prefix = "• " if style == "ListBullet" else ""
        sec["lines"].append(prefix + txt)
    flush()
    title = " · ".join(t for _, t in front)
    recs.insert(0, {"id": "cs:title", "source": S, "locator": "Title page", "title": "Title page", "text": title,
                    "fields": {"edition": "1.0", "date": "September 2026"}})
    return recs


def _latex_plain(t):
    """A readable rendering of the Registry's display maths. The original text is kept alongside."""
    r = t.replace("$$", "")
    for a, b in ((r"\rightarrow", "→"), (r"\leftrightarrow", "↔"), (r"\neq", "≠")):
        r = r.replace(a, b)
    for _ in range(4):
        r = re.sub(r"\\(?:boxed|text|textbf)\{([^{}]*)\}", r"\1", r)
    r = re.sub(r"_\{([^{}]*)\}", r"\1", r).replace("_", "")
    return re.sub(r"[ \t]+", " ", r).strip()


def extract_loom_registry():
    """Loom Registry — Divine Feminine, internal version v0.1 (file name v0-1-1). Markdown, read as text."""
    path = SUPP / "sources" / "loom-registry-divine-feminine-v0-1-1.md"
    S = "SRC-LOOM-REGISTRY"
    lines = path.read_text(encoding="utf-8").splitlines()
    recs = []

    def rec(id_, title, loc, text, **f):
        text = text.strip()
        r = {"id": id_, "source": S, "locator": loc, "title": title, "text": text, "fields": {k: v for k, v in f.items() if v is not None}}
        if "$$" in text: r["display"] = _latex_plain(text)
        recs.append(r)

    # split into ## sections and ### families
    secs, cur = [], {"h": "front", "lines": []}
    for ln in lines:
        if ln.startswith("## ") or ln.startswith("### Family"):
            secs.append(cur); cur = {"h": ln.lstrip("# ").strip(), "lines": [], "lvl": ln.count("#", 0, 3)}
        else:
            cur["lines"].append(ln)
    secs.append(cur)
    body = lambda s: "\n".join(l for l in s["lines"] if l.strip() not in ("---",)).strip()

    for s in secs:
        h = s["h"]
        if h == "front":
            rec("lr:pattern", "Master Pattern and Governing Thesis", "Opening (before §I)",
                "\n".join(l for l in s["lines"] if l.strip() and not l.startswith("# ") and l.strip() != "---"))
            continue
        m = re.match(r"([IVX]+)\. (.*)", h)
        if m and m.group(1) != "III":
            num = m.group(1)
            rec("lr:" + num, h, f"§{num}", body(s))
            if num == "II":
                for row in re.findall(r"^\| \*\*([A-Z ]+)\*\* \| (.*?) \| (.*?) \|$", body(s), re.M):
                    rec("lr:II:" + _slug(row[0]).replace("-", "_"), row[0].title(), f"§II, row {row[0]}",
                        f"{row[0]}: {row[1]} Example: {row[2]}", level=row[0], definition=row[1], example=row[2])
            if num == "IV":
                for sub in re.split(r"\n(?=\*\*Sub-hypothesis )", body(s))[1:]:
                    k = re.match(r"\*\*Sub-hypothesis (L₁[a-d])", sub).group(1)
                    rec("lr:IV:" + k.replace("L₁", "L1"), "Sub-hypothesis " + k, f"§IV, {k}", sub)
            continue
        fm = re.match(r"Family (\d): (.*)", h)
        if fm:
            n = fm.group(1); b = body(s)
            rec(f"lr:family:{n}", h, f"§III, Family {n}", b, family=fm.group(2))
            pat = re.search(r"\*\*Pattern:\*\* (.*)", b)
            # entries: a line that is only **Name** followed by bullets
            for em in re.finditer(r"^\*\*([^*\n]+)\*\*\n((?:- .*\n?)+)", b + "\n", re.M):
                name = em.group(1).strip()
                if name.endswith(":"): continue
                bullets = em.group(2).strip()
                lab = re.search(r"\*\*Label:\*\* (.*)", bullets)
                conn = re.search(r"\*\*Connection to ([^:]*):\*\* (.*)", bullets)
                rec(f"lr:f{n}:{_slug(name)}", name, f"§III, Family {n}, “{name}”", f"{name}\n{bullets}",
                    family=f"Family {n}: {fm.group(2)}", label=lab.group(1) if lab else None,
                    connection=(conn.group(1) + ": " + conn.group(2)) if conn else None)
            if n == "8":
                for row in re.findall(r"^\| (?!Masculine|-)(.*?) \| (.*?) \| (.*?) \| (.*?) \|$", b, re.M):
                    rec(f"lr:f8:{_slug(row[0])}-{_slug(row[1])}", f"{row[0]} / {row[1]}", f"§III, Family 8, pairing row “{row[0]} | {row[1]}”",
                        f"{row[0]} | {row[1]} | {row[2]} | {row[3]}", masculine=row[0], feminine=row[1], tradition=row[2], function=row[3])
    return recs


def build():
    verify_manifest()
    verify_supplement()
    out = {
        "glc.json": extract_glc(), "divine-atlas.json": extract_divine_atlas(),
        "symbolica.json": extract_symbolica(), "hermetic.json": extract_hermetic(),
        "codex-mythos.json": extract_codex_mythos(), "proposal.json": extract_proposal(),
        "links.json": extract_links(),
        "codex-sophia.json": extract_codex_sophia(), "loom-registry.json": extract_loom_registry(),
    }
    out["_exclusions.json"] = exclusions
    return {k: json.dumps(v, ensure_ascii=False, indent=1) + "\n" for k, v in out.items()}


if __name__ == "__main__":
    files = build()
    if "--check" in sys.argv:
        stale = [k for k, v in files.items() if not (OUT / k).exists() or (OUT / k).read_text(encoding="utf-8") != v]
        if stale: sys.exit("extracts out of date: " + ", ".join(stale))
        print("extracts up to date"); sys.exit(0)
    OUT.mkdir(parents=True, exist_ok=True)
    for k, v in files.items(): (OUT / k).write_text(v, encoding="utf-8")
    n = {k: len(json.loads(v)) for k, v in files.items()}
    print(json.dumps(n))
