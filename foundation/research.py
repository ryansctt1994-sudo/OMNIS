"""Bounded research handoff, not an agent runtime or evidence adjudicator."""
from dataclasses import dataclass
from urllib.parse import urlsplit


def require_text(value, limit):
    if type(value) is not str or not value.strip() or len(value) > limit:
        raise ValueError('invalid text')


@dataclass(frozen=True)
class Track:
    id: str
    question: str
    scope: str
    budget: int = 8

    def __post_init__(self):
        require_text(self.id, 64)
        require_text(self.question, 500)
        require_text(self.scope, 500)
        if type(self.budget) is not int or not 1 <= self.budget <= 12:
            raise ValueError('invalid track budget')


@dataclass(frozen=True)
class Lead:
    claim: str
    source: str
    locator: str
    access: str
    excerpt: str = ''

    def __post_init__(self):
        require_text(self.claim, 2000)
        require_text(self.source, 2000)
        require_text(self.locator, 500)
        u = urlsplit(self.source)
        if u.scheme not in ('http', 'https') or not u.hostname or u.username or u.password:
            raise ValueError('public source URL required')
        if self.access not in ('located', 'reported_inspected'):
            raise ValueError('invalid access state')
        if type(self.excerpt) is not str or len(self.excerpt) > 2000:
            raise ValueError('invalid excerpt')
        if self.access == 'reported_inspected':
            require_text(self.excerpt, 2000)
        elif self.excerpt:
            raise ValueError('located leads cannot claim excerpts')


class Session:
    """Trusted host owns the instance and charges before each external operation."""
    def __init__(self, tracks, total_budget=40):
        tracks = tuple(tracks)
        if not 1 <= len(tracks) <= 5 or any(type(t) is not Track for t in tracks):
            raise ValueError('one to five tracks required')
        if len({t.id for t in tracks}) != len(tracks) or len({t.question.strip().casefold() for t in tracks}) != len(tracks):
            raise ValueError('duplicate track')
        if type(total_budget) is not int or not 1 <= total_budget <= 60:
            raise ValueError('invalid total budget')
        self._tracks = {t.id: t for t in tracks}
        self._budget = total_budget
        self._used = {t.id: 0 for t in tracks}
        self._results = {}

    def charge(self, track_id):
        if track_id not in self._tracks or track_id in self._results:
            raise ValueError('unknown or closed track')
        if self._used[track_id] >= self._tracks[track_id].budget or sum(self._used.values()) >= self._budget:
            raise ValueError('operation budget exhausted')
        self._used[track_id] += 1

    def close(self, track_id, status, leads=(), gaps=()):
        if track_id not in self._tracks or track_id in self._results:
            raise ValueError('unknown or closed track')
        if status not in ('complete', 'partial', 'cancelled'):
            raise ValueError('invalid status')
        leads, gaps = tuple(leads), tuple(gaps)
        if len(leads) > 20 or len(gaps) > 20 or any(type(x) is not Lead for x in leads):
            raise ValueError('invalid result limits')
        if leads and not self._used[track_id]:
            raise ValueError('no charged research operation')
        for gap in gaps:
            require_text(gap, 1000)
        if (status != 'complete' or not leads) and not gaps:
            raise ValueError('unresolved scope required')
        self._results[track_id] = (status, leads, gaps)

    def report(self):
        """All worker claims remain leads, including reported primary-source reads."""
        rows = []
        for t in self._tracks.values():
            status, leads, gaps = self._results.get(t.id, ('open', (), ('track not closed',)))
            rows.append({'id': t.id, 'question': t.question, 'scope': t.scope,
                         'operations': self._used[t.id], 'status': status,
                         'leads': [dict(claim=x.claim, source=x.source, locator=x.locator,
                                        access=x.access, excerpt=x.excerpt,
                                        standing='unverified_lead') for x in leads],
                         'gaps': list(gaps)})
        return {'operations': sum(self._used.values()), 'budget': self._budget,
                'tracks': rows, 'authority': 'research_handoff_only'}
