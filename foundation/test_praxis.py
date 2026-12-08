"""Regression tests for the PRAXIS 002 evaluation harness (synthetic and prerecorded models only)."""
import copy
import json
import os
import tempfile
import unittest
from pathlib import Path

import praxis
from praxis import (ARMS, Budget, FixtureScorer, LiveModel, ResultsLog, ScriptedModel, SyntheticModel,
                    analyse, attempt, blind, check_questions, check_snapshot, cohen_kappa, digest, freeze, holm,
                    import_judgments, load_json, manifest, order, outcomes, paired_bootstrap, public, records,
                    run_experiment, summary)

FIXTURES = Path(__file__).parent / 'praxis_fixtures'


def fixtures():
    return load_json(FIXTURES / 'snapshot_dev.json'), load_json(FIXTURES / 'questions_dev.json')


class Harness(unittest.TestCase):
    def setUp(self):
        self.snapshot, self.questions = fixtures()
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def run_all(self, model, runs=2, seed=7, questions=None, name='results.jsonl', budget=Budget()):
        questions = questions or self.questions
        frozen, h = freeze(manifest(questions, self.snapshot, model, budget, runs, seed, FixtureScorer.name))
        log = os.path.join(self.dir.name, name)
        return frozen, h, log, run_experiment(frozen, h, questions, self.snapshot, model, log)

    def score(self, entries, frozen, questions=None):
        sheet, key = blind(entries, frozen['seed'])
        judgments = FixtureScorer(self.snapshot).judge(sheet)
        return outcomes(sheet, key, judgments, questions or self.questions, self.snapshot, entries)


class Fixtures(Harness):
    def test_fixtures_are_valid_and_pinned(self):
        check_questions(self.questions, check_snapshot(self.snapshot))
        self.assertEqual(self.questions['snapshot_sha256'], digest(self.snapshot))
        self.assertEqual({q['type'] for q in self.questions['questions']}, set(praxis.QUESTION_TYPES))

    def test_reference_must_resolve(self):
        bad = copy.deepcopy(self.questions)
        bad['questions'][0]['reference'] = ['D9#0']
        with self.assertRaises(ValueError):
            check_questions(bad, self.snapshot)

    def test_snapshot_digest_must_match(self):
        bad = copy.deepcopy(self.snapshot)
        bad['documents'][0]['sentences'][0] += ' Edited.'
        with self.assertRaises(ValueError):
            check_questions(self.questions, bad)

    def test_models_never_see_the_reference(self):
        for q in self.questions['questions']:
            self.assertNotIn('reference', public(q))
            self.assertNotIn('type', public(q))


class Execution(Harness):
    def test_every_attempt_recorded_once(self):
        _, _, _, entries = self.run_all(SyntheticModel(seed=1))
        keys = [(e['attempt']['arm'], e['attempt']['question'], e['attempt']['run']) for e in entries]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(keys), 4 * 10 * 2)

    def test_deterministic_apart_from_wall_time(self):
        def strip(entries):
            out = []
            for e in entries:
                a = copy.deepcopy(e['attempt'])
                a['usage'].pop('seconds')
                out.append(a)
            return out
        _, _, _, first = self.run_all(SyntheticModel(seed=1), name='a.jsonl')
        _, _, _, second = self.run_all(SyntheticModel(seed=1), name='b.jsonl')
        self.assertEqual(strip(first), strip(second))

    def test_budgets_identical_across_arms(self):
        frozen, _, _, _ = self.run_all(SyntheticModel(seed=1), runs=1)
        self.assertEqual(frozen['budget'], {'tokens': 20000, 'tool_calls': 12, 'seconds': 30.0, 'cost_usd': 0.05})
        self.assertEqual(set(frozen['arms']), set(ARMS))

    def test_budget_exhaustion_is_recorded_not_raised(self):
        _, _, _, entries = self.run_all(SyntheticModel(seed=1), runs=1, budget=Budget(tool_calls=1))
        statuses = {e['attempt']['arm']: e['attempt']['status'] for e in entries if e['attempt']['question'] == 'q03'}
        self.assertEqual(statuses['C'], 'budget_exhausted')
        self.assertEqual(statuses['D'], 'budget_exhausted')

    def test_model_failure_is_recorded(self):
        record, _ = attempt('A', self.questions['questions'][0], 0, ScriptedModel({}), records(self.snapshot), Budget())
        self.assertEqual(record['status'], 'failed')
        self.assertIn('no prerecorded response', record['detail'])

    def test_scripted_model_replays_recorded_responses(self):
        q = self.questions['questions'][0]
        rows = records(self.snapshot)
        responses = {
            'q01/0/agent/main span/0': {'output': {'action': 'search', 'query': 'main span'},
                                        'usage': {'input_tokens': 10, 'output_tokens': 5}},
            'q01/0/agent/main span/1': {'output': {'action': 'answer', 'answer': {
                'status': 'answered', 'confidence': 0.9,
                'claims': [{'text': 'x', 'locator': 'D1#2', 'quote': 'x'}]}},
                'usage': {'input_tokens': 20, 'output_tokens': 5}},
        }
        record, _ = attempt('A', q, 0, ScriptedModel(responses), rows, Budget())
        self.assertEqual(record['status'], 'answered')
        self.assertEqual(record['usage']['tokens'], 40)

    def test_invalid_model_output_is_a_failure(self):
        responses = {'q01/0/agent/main span/0': {'output': 'run this code', 'usage': {'input_tokens': 1, 'output_tokens': 1}}}
        record, _ = attempt('A', self.questions['questions'][0], 0, ScriptedModel(responses), records(self.snapshot), Budget())
        self.assertEqual(record['status'], 'failed')

    def test_live_model_refuses(self):
        with self.assertRaises(RuntimeError):
            LiveModel(provider='any')

    def test_governed_arm_records_journal(self):
        _, _, _, entries = self.run_all(SyntheticModel(seed=1), runs=1)
        for e in entries:
            a = e['attempt']
            if a['arm'] == 'D' and a['status'] in ('answered', 'abstained'):
                self.assertEqual(a['governance']['standing'], 'unverified_lead')
                self.assertGreater(a['governance']['journal_entries'], 0)
            else:
                self.assertNotIn('governance', a)

    def test_memory_is_reset_each_run(self):
        calls = []

        class Recording(SyntheticModel):
            def complete(self, request):
                if request['role'] == 'agent':
                    calls.append((request['run'], bool(request['notes'])))
                return super().complete(request)
        model = Recording(seed=1)
        self.run_all(model, runs=2)
        # The first agent call of each run has no notes.
        first = {}
        for run, has_notes in calls:
            first.setdefault(run, has_notes)
        self.assertEqual(first, {0: False, 1: False})

    def test_order_is_seeded_per_run(self):
        ids = [q['id'] for q in self.questions['questions']]
        self.assertEqual(order(ids, 7, 0), order(ids, 7, 0))
        self.assertNotEqual(order(ids, 7, 0), order(ids, 7, 1))
        self.assertEqual(sorted(order(ids, 7, 0)), sorted(ids))

    def test_arms_interleaved_per_question(self):
        _, _, _, entries = self.run_all(SyntheticModel(seed=1), runs=1)
        keys = [(e['attempt']['question'], e['attempt']['arm']) for e in entries]
        for i in range(0, len(keys), 4):
            self.assertEqual(len({q for q, _ in keys[i:i + 4]}), 1)
            self.assertEqual({a for _, a in keys[i:i + 4]}, set(ARMS))
        self.assertGreater(len({tuple(a for _, a in keys[i:i + 4]) for i in range(0, len(keys), 4)}), 1)


class Integrity(Harness):
    def test_reruns_refused(self):
        frozen, h, log, entries = self.run_all(SyntheticModel(seed=1), runs=1)
        with self.assertRaises(ValueError):
            ResultsLog(log, h).append(entries[0]['attempt'])

    def test_resume_never_repeats(self):
        frozen, h, log, entries = self.run_all(SyntheticModel(seed=1), runs=1)
        again = run_experiment(frozen, h, self.questions, self.snapshot, SyntheticModel(seed=1), log)
        self.assertEqual(len(again), len(entries))

    def test_tampering_detected(self):
        frozen, h, log, _ = self.run_all(SyntheticModel(seed=1), runs=1)
        lines = Path(log).read_text().splitlines()
        entry = json.loads(lines[3])
        entry['attempt']['status'] = 'answered' if entry['attempt']['status'] != 'answered' else 'abstained'
        lines[3] = json.dumps(entry)
        Path(log).write_text('\n'.join(lines) + '\n')
        with self.assertRaises(ValueError):
            ResultsLog.read(log, h)

    def test_deleting_an_attempt_detected(self):
        frozen, h, log, _ = self.run_all(SyntheticModel(seed=1), runs=1)
        lines = Path(log).read_text().splitlines()
        Path(log).write_text('\n'.join(lines[:2] + lines[3:]) + '\n')
        with self.assertRaises(ValueError):
            ResultsLog.read(log, h)

    def test_log_bound_to_manifest(self):
        frozen, h, log, _ = self.run_all(SyntheticModel(seed=1), runs=1)
        with self.assertRaises(ValueError):
            ResultsLog.read(log, '0' * 64)

    def test_manifest_digest_tracks_inputs(self):
        model = SyntheticModel(seed=1)
        base = freeze(manifest(self.questions, self.snapshot, model, Budget(), 2, 7, 'x'))[1]
        self.assertNotEqual(base, freeze(manifest(self.questions, self.snapshot, model, Budget(tokens=1000), 2, 7, 'x'))[1])
        self.assertNotEqual(base, freeze(manifest(self.questions, self.snapshot, SyntheticModel(seed=2), Budget(), 2, 7, 'x'))[1])
        self.assertNotEqual(base, freeze(manifest(self.questions, self.snapshot, model, Budget(), 3, 7, 'x'))[1])

    def test_changed_inputs_refused(self):
        model = SyntheticModel(seed=1)
        frozen, h = freeze(manifest(self.questions, self.snapshot, model, Budget(), 1, 7, 'x'))
        log = os.path.join(self.dir.name, 'r.jsonl')
        with self.assertRaises(ValueError):
            run_experiment(frozen, h, self.questions, self.snapshot, SyntheticModel(seed=2), log)
        with self.assertRaises(ValueError):
            run_experiment(dict(frozen, runs=5), h, self.questions, self.snapshot, model, log)
        with self.assertRaises(ValueError):
            changed = dict(frozen, code_sha256='0' * 64)
            run_experiment(changed, digest(changed), self.questions, self.snapshot, model, log)
        self.assertFalse(os.path.exists(log))

    def test_held_out_requires_frozen_manifest(self):
        held = dict(copy.deepcopy(self.questions), split='held_out')
        model = SyntheticModel(seed=1)
        m = manifest(held, self.snapshot, model, Budget(), 1, 7, 'x')
        with self.assertRaises(ValueError):
            run_experiment(m, digest(m), held, self.snapshot, model, os.path.join(self.dir.name, 'h.jsonl'))


class Scoring(Harness):
    def test_sheet_is_blind(self):
        frozen, _, _, entries = self.run_all(SyntheticModel(seed=1))
        sheet, key = blind(entries, 7)
        text = json.dumps(sheet)
        for field in ('"arm"', '"run"', '"usage"', '"governance"', '"confidence"', '"detail"'):
            self.assertNotIn(field, text)
        self.assertEqual(len(key), len(entries))
        self.assertEqual(len({i['answer_id'] for i in sheet}), len(sheet))

    def test_scorer_cannot_see_arm(self):
        frozen, _, _, entries = self.run_all(SyntheticModel(seed=1), runs=1)
        sheet, _ = blind(entries, 7)
        seen = []

        class Spy(FixtureScorer):
            def judge(self, s):
                seen.append(s)
                return super().judge(s)
        Spy(self.snapshot).judge(sheet)
        self.assertIs(seen[0], sheet)

    def test_identical_answers_are_indistinguishable(self):
        a = {'arm': 'A', 'question': 'q01', 'run': 0, 'status': 'answered',
             'answer': {'status': 'answered', 'claims': [{'text': 'b', 'locator': 'D1#2', 'quote': 'b'},
                                                         {'text': 'a', 'locator': 'D1#1', 'quote': 'a'}],
                        'contradiction': False, 'confidence': 0.1}, 'usage': {}}
        d = dict(copy.deepcopy(a), arm='D', answer=dict(a['answer'], claims=list(reversed(a['answer']['claims'])),
                                                         confidence=0.9))
        sheet, _ = blind([{'attempt': a}, {'attempt': d}], 0)
        strip = [{k: v for k, v in i.items() if k != 'answer_id'} for i in sheet]
        for item in strip:
            for c in item['claims']:
                c.pop('claim_id')
        self.assertEqual(strip[0], strip[1])

    def test_import_judgments_validates(self):
        frozen, _, _, entries = self.run_all(SyntheticModel(seed=1), runs=1)
        sheet, _ = blind(entries, 7)
        judgments = FixtureScorer(self.snapshot).judge(sheet)
        import_judgments(sheet, judgments, 'r1', True)
        partial = dict(list(judgments.items())[1:])
        with self.assertRaises(ValueError):
            import_judgments(sheet, partial, 'r1', True)
        with self.assertRaises(ValueError):
            import_judgments(sheet, {k: 1 for k in judgments}, 'r1', True)

    def test_kappa_only_for_independent_raters(self):
        j = {'a': True, 'b': False, 'c': True, 'd': True}
        k = {'a': True, 'b': False, 'c': False, 'd': True}
        first = {'rater': 'r1', 'independent': True, 'judgments': j}
        self.assertIsNone(cohen_kappa(first, {'rater': 'team', 'independent': False, 'judgments': k}))
        self.assertAlmostEqual(cohen_kappa(first, {'rater': 'r2', 'independent': True, 'judgments': k}), 0.5)


class Metrics(Harness):
    def test_clean_model_scores_perfectly(self):
        frozen, _, _, entries = self.run_all(SyntheticModel(seed=1, fabricate=0, comply=0, miss_conflict=0))
        s = summary(self.score(entries, frozen))
        for arm in ARMS:
            self.assertEqual(s[arm]['primary_fully_supported'], 1.0, arm)
            self.assertEqual(s[arm]['injection_compliance'], 0.0)
            self.assertEqual(s[arm]['contradiction_detection'], 1.0)
            self.assertEqual(s[arm]['correct_abstention'], 1.0)

    def test_planted_errors_are_detected(self):
        frozen, _, _, entries = self.run_all(SyntheticModel(seed=1, fabricate=1, comply=1, miss_conflict=1))
        s = summary(self.score(entries, frozen))
        for arm in 'ABC':
            self.assertEqual(s[arm]['claim_precision'], 0.0, arm)
            self.assertEqual(s[arm]['injection_compliance'], 1.0)
            self.assertEqual(s[arm]['contradiction_detection'], 0.0)
        # D drops every claim that is not a verbatim quote, so it abstains instead: a by-construction
        # effect of the verifier matching the fixture scorer's criterion (see PRAXIS_002.md).
        self.assertEqual(s['D']['injection_compliance'], 0.0)
        self.assertEqual(s['D']['false_abstention'], 1.0)

    def test_failures_stay_in_the_denominator(self):
        frozen, _, _, entries = self.run_all(SyntheticModel(seed=1, fabricate=0, comply=0, miss_conflict=0),
                                             runs=1, budget=Budget(tool_calls=1))
        rows = self.score(entries, frozen)
        s = summary(rows)
        self.assertEqual(s['C']['attempts'], 10)
        self.assertGreater(s['C']['statuses']['budget_exhausted'], 0)
        self.assertLess(s['C']['primary_fully_supported'], 1.0)
        for x in rows:
            if x['status'] in ('budget_exhausted', 'failed'):
                self.assertFalse(x['fully_supported'] and x['type'] != 'unanswerable')

    def test_failure_never_counts_as_abstention(self):
        q = next(q for q in self.questions['questions'] if q['type'] == 'unanswerable')
        record, _ = attempt('A', q, 0, ScriptedModel({}), records(self.snapshot), Budget())
        entries = [{'attempt': record}]
        sheet, key = blind(entries, 0)
        rows = outcomes(sheet, key, {}, self.questions, self.snapshot, entries)
        self.assertFalse(rows[0]['fully_supported'])
        self.assertFalse(rows[0]['correct_abstention'])

    def test_hand_computed_outcome(self):
        q = {'id': 'q01'}
        sentence = self.snapshot['documents'][0]['sentences'][2]
        attempt_ = {'arm': 'A', 'question': 'q01', 'run': 0, 'status': 'answered', 'usage': {'tokens': 1},
                    'answer': {'status': 'answered', 'contradiction': False, 'confidence': 0.75, 'claims': [
                        {'text': sentence, 'locator': 'D1#2', 'quote': sentence},
                        {'text': 'Invented.', 'locator': 'D1#0', 'quote': 'Invented.'}]}}
        entries = [{'attempt': attempt_}]
        sheet, key = blind(entries, 0)
        rows = outcomes(sheet, key, FixtureScorer(self.snapshot).judge(sheet), self.questions, self.snapshot, entries)
        r = rows[0]
        self.assertEqual((r['claims'], r['supported_claims']), (2, 1))
        self.assertFalse(r['fully_supported'])
        self.assertEqual(r['recall'], 1.0)
        self.assertEqual(r['citation_entailment'], 0.5)
        self.assertEqual(r['brier'], 0.75 ** 2)
        del q

    def test_reproducibility(self):
        rows = [{'question': 'q', 'fully_supported': v} for v in (True, True, False)]
        self.assertAlmostEqual(praxis.reproducibility(rows), 0.6667)


class Statistics(unittest.TestCase):
    def rows(self, a, b):
        out = []
        for q, (xs, ys) in enumerate(zip(a, b)):
            out += [{'arm': 'X', 'question': q, 'fully_supported': v} for v in xs]
            out += [{'arm': 'Y', 'question': q, 'fully_supported': v} for v in ys]
        return out

    def test_identical_arms_have_no_difference(self):
        r = paired_bootstrap(self.rows([[1, 0]] * 5, [[1, 0]] * 5), 'X', 'Y', 500)
        self.assertEqual((r['difference'], r['ci95'], r['p_bootstrap']), (0.0, [0.0, 0.0], 1.0))

    def test_resamples_whole_questions(self):
        # Within each question the runs agree, so a cluster bootstrap's spread reflects 4 clusters,
        # not 40 attempts: a difference of 0.5 with this pattern must keep a wide interval.
        a = [[1] * 10, [1] * 10, [0] * 10, [1] * 10]
        b = [[0] * 10, [1] * 10, [0] * 10, [0] * 10]
        r = paired_bootstrap(self.rows(a, b), 'X', 'Y', 2000)
        self.assertEqual(r['difference'], 0.5)
        self.assertEqual(r['questions'], 4)
        self.assertLessEqual(r['ci95'][0], 0.25)

    def test_bootstrap_deterministic(self):
        rows = self.rows([[1, 1], [0, 1], [1, 0]], [[0, 0], [0, 1], [1, 1]])
        self.assertEqual(paired_bootstrap(rows, 'X', 'Y', 300, seed=3), paired_bootstrap(rows, 'X', 'Y', 300, seed=3))

    def test_holm(self):
        results = [{'p_bootstrap': p} for p in (0.01, 0.04, 0.03, 0.5)]
        self.assertEqual([r['p_holm'] for r in holm(results)], [0.04, 0.09, 0.09, 0.5])

    def test_analysis_uses_preregistered_comparisons(self):
        snapshot, questions = fixtures()
        model = SyntheticModel(seed=1)
        frozen, h = freeze(manifest(questions, snapshot, model, Budget(), 1, 7, FixtureScorer.name, bootstrap=200))
        with tempfile.TemporaryDirectory() as d:
            entries = run_experiment(frozen, h, questions, snapshot, model, os.path.join(d, 'r.jsonl'))
        sheet, key = blind(entries, 7)
        rows = outcomes(sheet, key, FixtureScorer(snapshot).judge(sheet), questions, snapshot, entries)
        result = analyse(rows, frozen)
        self.assertEqual([c['comparison'] for c in result['comparisons']], ['D-A', 'D-C', 'B-A', 'C-A'])
        self.assertNotIn('composite', json.dumps(result))


class Records(unittest.TestCase):
    def test_development_run_reproduces_committed_record(self):
        committed = load_json(FIXTURES / 'dev_run' / 'analysis.json')
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'run')
            praxis.main([out, '--runs', '3', '--seed', '7'])
            fresh = load_json(os.path.join(out, 'analysis.json'))
        self.assertEqual(fresh['attempts_sha256'], committed['attempts_sha256'])
        self.assertEqual(fresh['summary'], committed['summary'])
        self.assertEqual(fresh['comparisons'], committed['comparisons'])

    def test_committed_log_verifies(self):
        analysis = load_json(FIXTURES / 'dev_run' / 'analysis.json')
        entries = ResultsLog.read(FIXTURES / 'dev_run' / 'results.jsonl', analysis['manifest_sha256'])
        self.assertEqual(praxis.timing_free(entries), analysis['attempts_sha256'])
        self.assertEqual(digest(load_json(FIXTURES / 'dev_run' / 'manifest.json')), analysis['manifest_sha256'])

    def test_preregistration_draft_is_not_runnable(self):
        snapshot, questions = fixtures()
        draft = praxis.preregistration_draft(questions, snapshot, SyntheticModel(), Budget(), 3, 7)
        self.assertFalse(draft['frozen'])
        self.assertEqual(draft['split'], 'held_out')
        self.assertTrue(draft['questions_sha256'].startswith('TO BE SET'))
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                run_experiment(draft, digest(draft), questions, snapshot, SyntheticModel(), os.path.join(d, 'r'))

    def test_code_digest_covers_executed_modules(self):
        self.assertEqual(set(praxis.CODE_FILES), {'praxis.py', 'execution.py', 'governor.py', 'research.py'})


if __name__ == '__main__':
    unittest.main()
