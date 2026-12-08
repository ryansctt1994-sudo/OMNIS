"""OMNIS Foundation 002: deterministic local ledger, standard library only."""
import argparse
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import chronicle
from omnis import Ledger, validate, encode, DEPENDENCIES

POLICY = "final-graph-v2"
EDGE_TYPES = DEPENDENCIES | {"related", "extends", "symbolic", "analogy", "compares", "proposed_application", "proposed_test_of", "proposed_application_of", "proposed_method_for"}


def instant(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO-8601 string with offset")
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("timestamp requires timezone")
    return dt.astimezone(timezone.utc)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def checked(record):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    if not isinstance(record.get("relations", []), list):
        raise ValueError("relations must be a list")
    rev = validate(record)
    branch = record["provenance"]["branch"]
    if not isinstance(branch, str) or not branch.strip():
        raise ValueError("branch must be a nonempty string")
    if any(e["type"] not in EDGE_TYPES for e in record.get("relations", [])):
        raise ValueError("unrecognized relation type")
    scope = record.get("valid_time")
    if scope is not None:
        if not isinstance(scope, dict):
            raise ValueError("valid_time must be an object")
        start = instant(scope["from"]) if scope.get("from") is not None else None
        end = instant(scope["to"]) if scope.get("to") is not None else None
        if start is not None and end is not None and start >= end:
            raise ValueError("invalid valid_time interval")
    normalized = dict(record, revision=rev)
    encode(normalized)
    return normalized


def reverse_index(records):
    reverse = defaultdict(set)
    for record in records:
        for edge in record.get("relations", []):
            if edge["type"] in DEPENDENCIES:
                reverse[edge["target"]].add(record["id"])
    return reverse


def reachable(reverse, source):
    visited, todo = {source}, [source]
    while todo:
        for child in reverse.get(todo.pop(), ()):
            if child not in visited:
                visited.add(child)
                todo.append(child)
    return sorted(visited - {source})


class LedgerV2(Ledger):
    def _check_schema_version(self):
        # Rechecked under BEGIN IMMEDIATE below; this read only prevents writes to foreign files.
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 2):
            raise ValueError("unsupported ledger schema version")
        if version == 0:
            self._require_known_tables()

    def __init__(self, path):
        super().__init__(path)
        try:
            with self.transaction():
                version = self.db.execute("PRAGMA user_version").fetchone()[0]
                if version not in (0, 2):
                    raise ValueError("unsupported ledger schema version")
                if version == 0:
                    self.db.execute("""CREATE TABLE review_events(
                      event_id INTEGER PRIMARY KEY, cause TEXT NOT NULL, cause_revision INTEGER NOT NULL,
                      affected TEXT NOT NULL, affected_revision INTEGER NOT NULL,
                      disposition TEXT NOT NULL CHECK(disposition IN ('pending','resolved','dismissed')),
                      reviewer TEXT NOT NULL, rationale TEXT NOT NULL, recorded_at TEXT, policy TEXT NOT NULL,
                      UNIQUE(cause,cause_revision,affected,affected_revision,disposition))""")
                    self.db.execute("""INSERT INTO review_events(cause,cause_revision,affected,affected_revision,disposition,reviewer,rationale,recorded_at,policy)
                      SELECT cause,cause_revision,affected,affected_revision,'pending','legacy','Migrated obligation; original flag time unavailable',NULL,'per-record-v1' FROM reviews ORDER BY cause,cause_revision,affected,affected_revision""")
                    chronicle.install_table(self.db, "review_events")
                    self.db.execute("PRAGMA user_version=2")
                chronicle.check(self.db, 2)
        except BaseException:
            self.close()
            raise

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def _require_monotonic(self, timestamp):
        stamp = instant(timestamp)
        for (previous,) in self.db.execute("SELECT recorded_at FROM records"):
            if instant(previous) > stamp:
                raise ValueError("record time regression: clock is earlier than an existing record")

    def _batch(self, items, timestamp):
        normalized = [checked(r) for r in items]
        changed = {}
        count = 0
        for r in normalized:
            id, rev = r["id"], r["revision"]
            body = encode(r)
            existing = self.db.execute("SELECT body FROM records WHERE id=? AND revision=?", (id, rev)).fetchone()
            if existing:
                if existing["body"] != body:
                    raise ValueError("revision collision: " + id)
                continue
            old = self.get(id)
            if rev != (old["revision"] + 1 if old else 1):
                raise ValueError("nonconsecutive revision: " + id)
            if old and old["provenance"]["branch"] != r["provenance"]["branch"]:
                raise ValueError("branch collision: " + id)
            if not changed:
                self._require_monotonic(timestamp)
            self.db.execute("INSERT INTO records VALUES(?,?,?,?)", (id, rev, body, timestamp))
            changed[id] = rev
            count += 1
        if changed:
            current = {r["id"]: r for r in self.current()}
            reverse = reverse_index(current.values())
            for source, revision in sorted(changed.items()):
                for dependent in reachable(reverse, source):
                    key = (source, revision, dependent, current[dependent]["revision"])
                    self.db.execute("""INSERT OR IGNORE INTO review_events(cause,cause_revision,affected,affected_revision,disposition,reviewer,rationale,recorded_at,policy)
                      VALUES(?,?,?,?,'pending','ledger','Final-state dependency review',?,?)""", (*key, timestamp, POLICY))
        return count

    def put(self, record):
        return bool(self.put_batch([record]))

    def put_batch(self, items):
        with self.transaction():
            return self._batch(items, now())

    def ingest(self, path, branch=None):
        path = Path(path)
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        data = json.loads(raw.decode("utf-8"))
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict) and isinstance(data.get("new_records"), dict):
            items = []
            for group in data["new_records"].values():
                if not isinstance(group, list):
                    raise ValueError("record group must be a list")
                for original in group:
                    if not isinstance(original, dict):
                        raise ValueError("record must be an object")
                    r = dict(original)
                    if "provenance" not in r and branch:
                        r["provenance"] = {"branch": branch, "source": "explicit_import_mapping"}
                    items.append(r)
            external = data.get("external_proposals", [])
            if not isinstance(external, list):
                raise ValueError("external_proposals must be a list")
            items.extend(external)
            for id, status in data.get("experiments", {}).items():
                items.append({"id": id, "title": id, "status": status, "provenance": {"branch": branch, "source": "explicit_import_mapping"}})
        else:
            raise ValueError("expected record list or checkpoint delta")
        with self.transaction():
            if self.db.execute("SELECT 1 FROM imports WHERE sha256=?", (digest,)).fetchone():
                return 0
            count = self._batch(items, now())
            self.db.execute("INSERT INTO imports VALUES(?,?,?)", (digest, path.name, raw))
            return count

    def review_events(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM review_events ORDER BY event_id")]

    def review_queue(self):
        return [dict(r) for r in self.db.execute("""SELECT p.* FROM review_events p WHERE p.disposition='pending' AND NOT EXISTS(
          SELECT 1 FROM review_events d WHERE d.cause=p.cause AND d.cause_revision=p.cause_revision AND d.affected=p.affected AND d.affected_revision=p.affected_revision AND d.disposition IN ('resolved','dismissed')) ORDER BY p.cause,p.cause_revision,p.affected,p.affected_revision""")]

    def decide(self, event_id, disposition, reviewer, rationale):
        if disposition not in ("resolved", "dismissed") or not all(isinstance(s, str) and s.strip() for s in (reviewer, rationale)):
            raise ValueError("decision requires resolved/dismissed, reviewer and rationale")
        with self.transaction():
            pending = next((r for r in self.review_queue() if r["event_id"] == event_id), None)
            if pending is None:
                raise ValueError("no open obligation for event")
            key = tuple(pending[k] for k in ("cause", "cause_revision", "affected", "affected_revision"))
            self.db.execute("""INSERT INTO review_events(cause,cause_revision,affected,affected_revision,disposition,reviewer,rationale,recorded_at,policy)
              VALUES(?,?,?,?,?,?,?,?,?)""", (*key, disposition, reviewer, rationale, now(), pending["policy"]))

    def as_of(self, recorded_at, valid_at=None):
        cutoff = instant(recorded_at)
        valid = instant(valid_at) if valid_at is not None else None
        selected, later = {}, set()
        for row in self.db.execute("SELECT * FROM records ORDER BY id,revision"):
            # A revision is known only if every earlier revision was also known.
            if row["id"] in later:
                continue
            if instant(row["recorded_at"]) <= cutoff:
                selected[row["id"]] = json.loads(row["body"])
            else:
                later.add(row["id"])
        if valid is None:
            return list(selected.values())
        result = []
        for r in selected.values():
            scope = r.get("valid_time") or {}
            start = instant(scope["from"]) if scope.get("from") is not None else None
            end = instant(scope["to"]) if scope.get("to") is not None else None
            if start is None and end is None:
                continue
            if (start is None or start <= valid) and (end is None or valid < end):
                result.append(r)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="omnis.sqlite3")
    sub = parser.add_subparsers(dest="command", required=True)
    ingest = sub.add_parser("ingest")
    ingest.add_argument("path")
    ingest.add_argument("--branch")
    sub.add_parser("history").add_argument("id")
    sub.add_parser("put").add_argument("path")
    for cmd in ("list", "reviews", "events", "unresolved", "syllabus"):
        sub.add_parser(cmd)
    temporal = sub.add_parser("as-of")
    temporal.add_argument("recorded_at")
    temporal.add_argument("--valid-at")
    decision = sub.add_parser("decide")
    decision.add_argument("event_id", type=int)
    decision.add_argument("disposition", choices=["resolved", "dismissed"])
    decision.add_argument("reviewer")
    decision.add_argument("rationale")
    args = parser.parse_args()
    ledger = LedgerV2(args.db)
    try:
        actions = {"ingest": lambda: ledger.ingest(args.path, args.branch), "history": lambda: ledger.history(args.id), "put": lambda: ledger.put(json.loads(Path(args.path).read_text())), "list": ledger.current, "reviews": ledger.review_queue, "events": ledger.review_events, "unresolved": ledger.unresolved, "syllabus": ledger.syllabus, "as-of": lambda: ledger.as_of(args.recorded_at, args.valid_at), "decide": lambda: ledger.decide(args.event_id,args.disposition,args.reviewer,args.rationale)}
        print(json.dumps(actions[args.command](), ensure_ascii=False, indent=2))
    finally:
        ledger.close()


if __name__ == "__main__":
    main()
