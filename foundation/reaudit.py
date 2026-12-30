"""Local review-proposal journal; no adjudication or publication authority."""
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from strict_json import load_exact

ZERO = '0' * 64


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def stored_body(value):
    """Exact text propose() stores; verification requires the same text."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def parse_body(body):
    value = load_exact(body, stored_body, 'journal integrity failure')
    if type(value.get('id')) is not str:
        raise ValueError('journal integrity failure')
    return value


class Journal:
    def __init__(self, stage_path, journal_path):
        source, dest = Path(stage_path).resolve(), Path(journal_path).resolve()
        if source == dest or (dest.exists() and source.samefile(dest)):
            raise ValueError('separate journal required')
        self.stage = sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)
        self.db = sqlite3.connect(dest)
        self.db.execute('PRAGMA synchronous=EXTRA')  # see Ledger.__init__ in omnis.py
        self.db.executescript('''CREATE TABLE IF NOT EXISTS proposals(
            seq INTEGER PRIMARY KEY, id TEXT UNIQUE NOT NULL, body TEXT NOT NULL,
            recorded_at TEXT NOT NULL, previous TEXT NOT NULL, hash TEXT NOT NULL);
            CREATE TRIGGER IF NOT EXISTS no_update BEFORE UPDATE ON proposals
            BEGIN SELECT RAISE(ABORT,'append only'); END;
            CREATE TRIGGER IF NOT EXISTS no_delete BEFORE DELETE ON proposals
            BEGIN SELECT RAISE(ABORT,'append only'); END;
            CREATE TRIGGER IF NOT EXISTS no_replace BEFORE INSERT ON proposals
            WHEN EXISTS(SELECT 1 FROM proposals WHERE seq=NEW.seq OR id=NEW.id)
            BEGIN SELECT RAISE(ABORT,'append only'); END;''')

    def verify(self, expected_head=None):
        previous = ZERO
        for expected_seq, row in enumerate(self.db.execute('SELECT * FROM proposals ORDER BY seq'), 1):
            seq, id, body, stamp, parent, hash_ = row
            value = parse_body(body)
            if seq != expected_seq or id != value['id'] or parent != previous or hash_ != digest([seq, value, stamp, parent]):
                raise ValueError('journal integrity failure')
            previous = hash_
        if expected_head is not None and previous != expected_head:
            raise ValueError('checkpoint mismatch')
        return previous

    def propose(self, value):
        required = {'id','namespace','correction_id','staged_digest','subject','historical_revision',
                    'candidate_snapshot','source','locator','observation','recommendation','actor','source_access'}
        if not isinstance(value, dict) or set(value) != required:
            raise ValueError('invalid proposal fields')
        if any(not isinstance(value[k], str) or not value[k].strip() for k in required - {'historical_revision'}):
            raise ValueError('nonempty strings required')
        # This recovery-only journal deliberately cannot assert an exact revision.
        if value['historical_revision'] is not None:
            raise ValueError('exact revision binding not implemented')
        if value['recommendation'] not in ('reconsider','retain_pending','narrow_scope'):
            raise ValueError('recommendation only; no final disposition')
        target = self.stage.execute('SELECT digest,body FROM staged WHERE kind=? AND namespace=? AND id=?',
                                    ('correction', value['namespace'], value['correction_id'])).fetchone()
        if not target or target[0] != value['staged_digest'] or digest(json.loads(target[1])) != target[0] or json.loads(target[1])['subject'] != value['subject']:
            raise ValueError('staged target mismatch')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            parent = self.verify()
            old = self.db.execute('SELECT body FROM proposals WHERE id=?',(value['id'],)).fetchone()
            if old:
                if json.loads(old[0]) != value:
                    raise ValueError('immutable proposal collision')
                self.db.commit()
                return False
            seq = self.db.execute('SELECT COUNT(*) FROM proposals').fetchone()[0] + 1
            stamp = datetime.now(timezone.utc).isoformat()
            self.db.execute('INSERT INTO proposals VALUES(?,?,?,?,?,?)',
                            (seq,value['id'],stored_body(value),stamp,parent,digest([seq,value,stamp,parent])))
            self.db.commit()
            return True
        except BaseException:
            self.db.rollback()
            raise

    def close(self):
        self.stage.close()
        self.db.close()
