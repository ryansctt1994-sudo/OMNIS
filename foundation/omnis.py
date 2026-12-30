"""OMNIS Foundation 001: append-only local knowledge ledger (stdlib only)."""
import argparse
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
import chronicle

ID = re.compile(r"(?:[A-Za-z][A-Za-z0-9_-]*:)?[A-Za-z]+[0-9]+")
DEPENDENCIES = {"depends_on", "derived_from"}
LEGACY_TABLES = {"records": ["id", "revision", "body", "recorded_at"],
                 "reviews": ["cause", "cause_revision", "affected", "affected_revision"],
                 "imports": ["sha256", "name", "payload"],
                 "chronicle_guard": ["id", "format"]}

def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)

def validate(record):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    for key in ("id", "title"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError("missing " + key)
    if not ID.fullmatch(record["id"]):
        raise ValueError("invalid identifier")
    if not isinstance(record.get("provenance"), dict) or not record["provenance"].get("branch"):
        raise ValueError("branch provenance required")
    if not isinstance(record.get("standing", record.get("status")), str):
        raise ValueError("standing or status required")
    rev = record.get("revision", 1)
    if type(rev) is not int or rev < 1:
        raise ValueError("revision must be a positive integer")
    for edge in record.get("relations", []):
        if not isinstance(edge, dict) or not isinstance(edge.get("target"), str) or not ID.fullmatch(edge["target"]) or not isinstance(edge.get("type"), str):
            raise ValueError("invalid relation")
    return rev

class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        try:
            # The default (FULL) does not sync the directory after deleting the rollback
            # journal, so a power cut can bring it back and undo a finished commit.
            self.db.execute("PRAGMA synchronous=EXTRA")
            # Serialize schema checks, table creation and guard adoption.
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                self._check_schema_version()
                self._create_tables()
                chronicle.adopt(self.db, self.db.execute("PRAGMA user_version").fetchone()[0])
        except BaseException:
            self.db.close()
            raise

    def _check_schema_version(self):
        self._require_legacy_schema()
        self._require_known_tables()

    def _require_known_tables(self):
        # user_version 0 is also SQLite's default: only adopt an empty or Build 001 database.
        for (name,) in self.db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"):
            columns = [row[1] for row in self.db.execute("SELECT * FROM pragma_table_info(?)", (name,))]
            if LEGACY_TABLES.get(name) != columns:
                raise ValueError("unrecognized database: not an OMNIS ledger")

    def _create_tables(self):
        schema = """
        CREATE TABLE IF NOT EXISTS records(
          id TEXT, revision INTEGER, body TEXT NOT NULL, recorded_at TEXT NOT NULL,
          PRIMARY KEY(id, revision));
        CREATE TABLE IF NOT EXISTS reviews(
          cause TEXT, cause_revision INTEGER, affected TEXT, affected_revision INTEGER,
          PRIMARY KEY(cause,cause_revision,affected,affected_revision));
        CREATE TABLE IF NOT EXISTS imports(
          sha256 TEXT PRIMARY KEY, name TEXT NOT NULL, payload TEXT NOT NULL);
        """
        for statement in schema.split(";"):
            if statement.strip():
                self.db.execute(statement)
    def _require_legacy_schema(self):
        if self.db.execute("PRAGMA user_version").fetchone()[0] != 0:
            raise ValueError("legacy writer cannot open or write a migrated ledger")

    def close(self):
        self.db.close()
    def get(self, id):
        row = self.db.execute("SELECT body FROM records WHERE id=? ORDER BY revision DESC LIMIT 1", (id,)).fetchone()
        return json.loads(row["body"]) if row else None
    def history(self, id):
        return [json.loads(r["body"]) for r in self.db.execute("SELECT body FROM records WHERE id=? ORDER BY revision", (id,))]
    def current(self):
        return [json.loads(r["body"]) for r in self.db.execute("SELECT body FROM records r WHERE revision=(SELECT MAX(revision) FROM records WHERE id=r.id) ORDER BY id")]
    def affected(self, id):
        reverse = {}
        for record in self.current():
            for edge in record.get("relations", []):
                if edge["type"] in DEPENDENCIES:
                    reverse.setdefault(edge["target"], set()).add(record["id"])
        visited, todo = {id}, [id]
        while todo:
            for child in sorted(reverse.get(todo.pop(), set())):
                if child not in visited:
                    visited.add(child)
                    todo.append(child)
        return sorted(visited - {id})
    def _put(self, record):
        record = dict(record)
        rev = validate(record)
        record["revision"] = rev
        id = record["id"]
        old = self.get(id)
        existing = self.db.execute("SELECT body FROM records WHERE id=? AND revision=?", (id, rev)).fetchone()
        body = encode(record)
        if existing:
            if existing["body"] != body:
                raise ValueError("revision collision: " + id)
            return False
        if rev != (old["revision"] + 1 if old else 1):
            raise ValueError("nonconsecutive revision: " + id)
        if old and old["provenance"]["branch"] != record["provenance"]["branch"]:
            raise ValueError("branch collision: " + id)
        self.db.execute("INSERT INTO records VALUES(?,?,?,?)", (id, rev, body, datetime.now(timezone.utc).isoformat()))
        if old:
            for child in self.affected(id):
                self.db.execute("INSERT OR IGNORE INTO reviews VALUES(?,?,?,?)", (id, rev, child, self.get(child)["revision"]))
        return True
    def put(self, record):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._require_legacy_schema()
            return self._put(record)
    def ingest(self, path):
        path = Path(path)
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        data = json.loads(raw)
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict) and isinstance(data.get("new_records"), dict):
            items = [r for group in data["new_records"].values() for r in group]
            items += data.get("external_proposals", [])
            items += [{"id": k, "title": k, "status": v} for k,v in data.get("experiments", {}).items()]
        else:
            raise ValueError("expected record list or checkpoint delta")
        count = 0
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._require_legacy_schema()
            if self.db.execute("SELECT 1 FROM imports WHERE sha256=?", (digest,)).fetchone():
                return 0
            for original in items:
                r = dict(original)
                r.setdefault("provenance", {"branch": "collaboratively_informed_genesis", "source": "checkpoint_delta"})
                count += self._put(r)
            self.db.execute("INSERT INTO imports VALUES(?,?,?)", (digest, path.name, raw.decode("utf-8")))
        return count
    def review_queue(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM reviews ORDER BY cause,cause_revision,affected")]
    def unresolved(self):
        records = self.current()
        ids = {r["id"] for r in records}
        return [{"source": r["id"], "target": e["target"], "type": e["type"]} for r in records for e in r.get("relations", []) if e["target"] not in ids]
    def syllabus(self):
        return [r for r in self.current() if r["id"].startswith("LS")]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="omnis.sqlite3")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("ingest", "put", "history"):
        sub.add_parser(name).add_argument("value")
    for name in ("list", "reviews", "unresolved", "syllabus"):
        sub.add_parser(name)
    args = parser.parse_args()
    ledger = Ledger(args.db)
    try:
        actions = {"ingest": lambda: ledger.ingest(args.value), "put": lambda: ledger.put(json.loads(Path(args.value).read_text())), "history": lambda: ledger.history(args.value), "list": ledger.current, "reviews": ledger.review_queue, "unresolved": ledger.unresolved, "syllabus": ledger.syllabus}
        print(json.dumps(actions[args.command](), ensure_ascii=False, indent=2))
    finally:
        ledger.close()

if __name__ == "__main__":
    main()
