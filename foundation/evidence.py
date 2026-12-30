"""Private, snapshot-scoped audit staging; no canonical ledger writes."""
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from typing import Literal
from strict_json import load_exact
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, str_strip_whitespace=True)


class Source(Strict):
    reference: str = Field(min_length=1)
    roots: list[str] = Field(min_length=1)

    @model_validator(mode='after')
    def roots_present(self):
        if any(not r.strip() for r in self.roots):
            raise ValueError('blank provenance root')
        return self


class Assessment(Strict):
    id: str = Field(min_length=1)
    namespace: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    snapshot: str = Field(min_length=1)
    revision: int | None = Field(ge=1)
    auditor: str = Field(min_length=1)
    report: str = Field(min_length=1)
    rubric: str = Field(min_length=1)
    reported_grade: Literal['V0','V1','V2','V3','V4','V5']
    claim_scope: str | None
    locators: list[str] | None
    limitations: str | None
    evidence: list[Source] | None
    requested_grade: Literal['V0','V1','V2','V3','V4','V5'] | None = None

    @model_validator(mode='after')
    def gate(self):
        if self.requested_grade is not None:
            if self.requested_grade != self.reported_grade or self.revision is None or not self.claim_scope or not self.locators or not self.evidence:
                raise ValueError('grade submission requires exact revision and evidence scope')
            if self.requested_grade == 'V5' and not any(a.reference != b.reference and set(a.roots).isdisjoint(b.roots) for a in self.evidence for b in self.evidence):
                raise ValueError('V5 requires distinct references and disjoint declared roots')
        return self


class Correction(Strict):
    id: str = Field(min_length=1)
    namespace: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    snapshot: str = Field(min_length=1)
    report: str = Field(min_length=1)
    target_scope: str | None
    rationale: str | None
    proposed_change: str | None
    assessment_id: str | None
    disposition: Literal['pending'] = 'pending'


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def fingerprint(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


class Stage:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('PRAGMA synchronous=EXTRA')  # see Ledger.__init__ in omnis.py
        self.db.execute('CREATE TABLE IF NOT EXISTS staged(kind TEXT, namespace TEXT, id TEXT, digest TEXT NOT NULL, body TEXT NOT NULL, recorded_at TEXT NOT NULL, PRIMARY KEY(kind,namespace,id))')

        self.db.executescript("""CREATE TRIGGER IF NOT EXISTS staged_no_update BEFORE UPDATE ON staged
            BEGIN SELECT RAISE(ABORT,'append only'); END;
            CREATE TRIGGER IF NOT EXISTS staged_no_delete BEFORE DELETE ON staged
            BEGIN SELECT RAISE(ABORT,'append only'); END;
            CREATE TRIGGER IF NOT EXISTS staged_no_replace BEFORE INSERT ON staged
            WHEN EXISTS(SELECT 1 FROM staged WHERE kind=NEW.kind AND namespace=NEW.namespace AND id=NEW.id)
            BEGIN SELECT RAISE(ABORT,'append only'); END;""")

    @staticmethod
    def checked_payload(kind, namespace, id_, stored_digest, body):
        value = load_exact(body, canonical, 'staged payload integrity failure')
        if kind not in ('assessment', 'correction') or value.get('namespace') != namespace or value.get('id') != id_ or fingerprint(value) != stored_digest:
            raise ValueError('staged payload integrity failure')
        return value

    def ingest(self, assessments, corrections):
        rows = [(kind, model.model_validate(r).model_dump()) for kind, model, items in [('assessment', Assessment, assessments), ('correction', Correction, corrections)] for r in items]
        seen = set()
        count = 0
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            for kind, r in rows:
                key = (kind, r['namespace'], r['id'])
                if key in seen:
                    raise ValueError('duplicate ID in batch')
                seen.add(key)
                digest = fingerprint(r)
                old = self.db.execute('SELECT digest,body FROM staged WHERE kind=? AND namespace=? AND id=?', key).fetchone()
                if old:
                    self.checked_payload(*key, *old)
                    if old[0] != digest:
                        raise ValueError('immutable identity collision')
                    continue
                self.db.execute('INSERT INTO staged VALUES(?,?,?,?,?,?)', (*key, digest, canonical(r), datetime.now(timezone.utc).isoformat()))
                count += 1
        return count

    def export(self):
        return [(kind, self.checked_payload(kind, namespace, id_, stored_digest, body)) for kind, namespace, id_, stored_digest, body in self.db.execute('SELECT kind,namespace,id,digest,body FROM staged ORDER BY kind,namespace,id')]

    def close(self):
        self.db.close()
