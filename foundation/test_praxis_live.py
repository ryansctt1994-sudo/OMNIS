"""Offline tests for the PRAXIS 002 live-model adapter. No test opens a network connection: every
adapter uses RecordedTransport, and HttpsTransport.send is replaced by a failing stub wherever an
HttpsTransport is constructed."""
import json
import os
import tempfile
import unittest
from unittest import mock

import praxis
import praxis_live
from praxis import Budget, ModelError, StopRun, attempt, digest, freeze, manifest, public, records, run_experiment
from praxis_live import (PROMPTS, SCHEMAS, AnthropicMessages, HttpsTransport, LiveModel, RecordedTransport, decode,
                         simulated_provider, view)

MODEL = 'test-model-1'  # a placeholder: no provider identifier is stored in the repository
PRICES = {'input_per_token': 1e-7, 'output_per_token': 5e-7}
FORBIDDEN_KEYWORDS = {'minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum', 'multipleOf', 'minLength',
                      'maxLength', 'pattern', 'minItems', 'maxItems', 'uniqueItems', 'minProperties', 'maxProperties'}


def message(text='{}', model=MODEL, stop='end_turn', usage=None, content=None):
    return 200, {'type': 'message', 'role': 'assistant', 'model': model, 'stop_reason': stop,
                 'content': content if content is not None else [{'type': 'text', 'text': text}],
                 'usage': usage if usage is not None else {'input_tokens': 100, 'output_tokens': 20}}


def step(action='search', query='', ids=(), answer=None):
    return json.dumps({'action': action, 'query': query, 'ids': list(ids), 'answer': answer})


def adapter(responses, **kw):
    return LiveModel(AnthropicMessages(MODEL), RecordedTransport(responses), PRICES, **kw)


def schema_nodes(node):
    yield node
    for value in node.values():
        if isinstance(value, dict):
            yield from schema_nodes(value)
        elif isinstance(value, list):
            for v in value:
                if isinstance(v, dict):
                    yield from schema_nodes(v)


class Base(unittest.TestCase):
    def setUp(self):
        self.snapshot, self.questions, self.key = praxis.development_inputs()
        self.q = self.questions['questions'][0]
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def request(self, role='agent', **kw):
        base = {'role': role, 'question': public(self.q), 'run': 0, 'query': self.q['query'],
                'observations': [], 'notes': {}}
        return dict(base, **kw)

    def phase0(self, model, stops=None, budget=None):
        p = praxis.PHASE0
        frozen, h = freeze(manifest(self.questions, self.snapshot, model, budget or p['budget'], p['runs'], 7,
                                    'fixture', cost_cap_usd=p['cost_cap_usd'], stops=stops or p['stops']))
        log = os.path.join(self.dir.name, 'results.jsonl')
        return [e['attempt'] for e in run_experiment(frozen, h, self.questions, self.snapshot, model, log)]


class Request(Base):
    def test_body_is_the_fixed_configuration(self):
        body = adapter([]).wire.body(self.request(), 1536)
        self.assertEqual(set(body), {'model', 'max_tokens', 'system', 'messages', 'thinking', 'output_config',
                                     'service_tier'})
        self.assertEqual(body['model'], MODEL)
        self.assertEqual(body['max_tokens'], 1536)
        self.assertEqual(body['thinking'], {'type': 'disabled'})
        self.assertEqual(body['output_config'], {'effort': 'low', 'format': {'type': 'json_schema', 'schema': SCHEMAS['agent']}})
        self.assertEqual(body['service_tier'], 'standard_only')
        for absent in ('temperature', 'top_p', 'top_k', 'tools', 'tool_choice', 'stop_sequences', 'metadata', 'stream'):
            self.assertNotIn(absent, body)

    def test_settings_are_restricted(self):
        for bad in ('Model X', '', 'a' * 100, None):
            with self.assertRaises(ValueError):
                AnthropicMessages(bad)
        with self.assertRaises(ValueError):
            AnthropicMessages(MODEL, effort='max')  # thinking cannot be disabled above high
        with self.assertRaises(ValueError):
            AnthropicMessages(MODEL, thinking='enabled')
        with self.assertRaises(ValueError):
            LiveModel(AnthropicMessages(MODEL), RecordedTransport([]), {'input_per_token': 0, 'output_per_token': 0})

    def test_view_hides_run_arm_and_reference(self):
        shown = view(self.request(observations=[{'id': 'D1', 'claim': 'One. | Two.'}], run=5))
        text = json.dumps(shown)
        for hidden in ('"run"', '"id": "q01"', 'reference', '"type"', '"arm"'):
            self.assertNotIn(hidden, text)
        self.assertEqual(shown['observations'][0]['sentences'][1], {'locator': 'D1#1', 'text': 'Two.'})

    def test_prompt_depends_only_on_role_and_view(self):
        # Arms differ in orchestration, never in what one call of a given role is told.
        w = AnthropicMessages(MODEL)
        a = w.body(self.request(run=0), 100)
        b = w.body(self.request(run=3), 100)
        self.assertEqual(a, b)
        self.assertEqual(set(PROMPTS), set(SCHEMAS))
        self.assertTrue(PROMPTS['worker'].startswith(PROMPTS['agent']))

    def test_schemas_use_only_supported_constructs(self):
        for role, schema in SCHEMAS.items():
            for node in schema_nodes(schema):
                self.assertFalse(FORBIDDEN_KEYWORDS & set(node), role)
                if node.get('type') == 'object':
                    self.assertIs(node['additionalProperties'], False)
                    self.assertEqual(set(node['required']), set(node['properties']))

    def test_reservation_bounds_the_request(self):
        model = adapter([])
        for role, extra in (('agent', {}), ('planner', {}), ('merger', {'answers': []})):
            r = self.request(role, **extra)
            size = len(praxis.canonical(model.wire.body(r, model.max_output_tokens)).encode())
            self.assertGreaterEqual(model.count_input(r), size // 2 + 1024)


class Responses(Base):
    def test_actions_decode(self):
        r = self.request(observations=[{'id': 'D2', 'claim': 'x'}, {'id': '-', 'claim': ''}])
        self.assertEqual(decode(r, step('search', query='span')), {'action': 'search', 'query': 'span'})
        self.assertEqual(decode(r, step('lookup', ids=['D1'])), {'action': 'lookup', 'ids': ['D1']})
        answer = {'status': 'abstained', 'claims': [], 'contradiction': False, 'confidence': 0.1}
        out = decode(r, step('answer', answer=answer))
        self.assertEqual(out['note'], ['D2'])  # memory comes from what was observed, not from the model
        self.assertEqual(decode(self.request('planner'), '{"queries": ["a"]}'), {'action': 'delegate', 'queries': ['a']})

    def test_off_schema_output_fails(self):
        r = self.request()
        for text in ('not json', '[]', step('search'), step('lookup'), step('answer'), step('run', query='x'),
                     '{"action": "search", "query": "x", "ids": [], "answer": null, "extra": 1}',
                     '{"action": "search", "action": "search", "query": "x", "ids": [], "answer": null}'):
            with self.assertRaises(ModelError):
                decode(r, text)

    def test_identity_mismatch_halts(self):
        model = adapter([message(step('search', query='x'), model='other-model')])
        with self.assertRaises(StopRun):
            model.complete(self.request())

    def test_configuration_violations_halt(self):
        cases = [
            message(step('search', query='x'), usage={'input_tokens': 1, 'output_tokens': 1, 'server_tool_use': {'web_search_requests': 1}}),
            message(step('search', query='x'), usage={'input_tokens': 1, 'output_tokens': 1, 'service_tier': 'priority'}),
            message(content=[{'type': 'thinking', 'thinking': ''}, {'type': 'text', 'text': step('search', query='x')}]),
            message(content=[{'type': 'tool_use', 'id': 't', 'name': 'x', 'input': {}}]),
            message(step('search', query='x'), stop='pause_turn'),
            message(step('search', query='x'), usage={'input_tokens': 1, 'output_tokens': 9, 'output_tokens_details': {'thinking_tokens': 8}}),
            (401, {'type': 'error', 'error': {'type': 'authentication_error'}}),
        ]
        for response in cases:
            with self.assertRaises(StopRun):
                adapter([response]).complete(self.request())

    def test_refusal_truncation_and_http_errors_fail_without_retry(self):
        for response in (message(stop='refusal'), message(stop='max_tokens'), (529, {'error': {'type': 'overloaded_error'}}),
                         (429, None), (500, {'error': {'type': 'api_error'}})):
            model = adapter([response, message(step('search', query='x'))])
            with self.assertRaises(ModelError) as ctx:
                model.complete(self.request())
            self.assertNotIsInstance(ctx.exception, StopRun)
            self.assertEqual(len(model.transport.sent), 1)  # sent once: no retry

    def test_missing_usage_charges_the_reservation(self):
        model = adapter([message(step('search', query='x'), usage={'output_tokens': 3})])
        record, _ = attempt('A', self.q, 0, model, records(self.snapshot), praxis.PHASE0['budget'])
        self.assertEqual(record['status'], 'failed')
        self.assertIn('missing or invalid usage', record['detail'])
        reserved = model.count_input(self.request()) + model.max_output_tokens
        self.assertEqual(record['usage']['tokens'], reserved)

    def test_failed_call_charges_the_reservation(self):
        model = adapter([(529, None)])
        record, _ = attempt('A', self.q, 0, model, records(self.snapshot), praxis.PHASE0['budget'])
        self.assertEqual(record['status'], 'failed')
        self.assertEqual(record['usage']['tokens'], model.count_input(self.request()) + model.max_output_tokens)
        self.assertGreater(record['usage']['cost_usd'], 0)

    def test_cache_tokens_are_charged_as_input(self):
        model = adapter([message(step('search', query='x'),
                                 usage={'input_tokens': 10, 'output_tokens': 5, 'cache_read_input_tokens': 7,
                                        'cache_creation_input_tokens': 3})])
        _, usage = model.complete(self.request())
        self.assertEqual(usage, {'input_tokens': 20, 'output_tokens': 5})


class Cancellation(Base):
    def test_identity_mismatch_halts_the_phase(self):
        def respond(body):
            return message(step('search', query='x'), model='substituted-model')
        model = adapter(respond)
        attempts = self.phase0(model)
        self.assertEqual(len(attempts), 44)
        self.assertEqual(len(model.transport.sent), 1)  # nothing is sent after the mismatch
        self.assertEqual(attempts[0]['status'], 'failed')
        self.assertIn('served model', attempts[0]['halt'])
        self.assertTrue(all(a['status'] == 'not_run' and a['detail'].startswith('run halted: ') for a in attempts[1:]))

    def test_consecutive_failures_halt_the_phase(self):
        model = adapter(lambda body: (529, None))
        attempts = self.phase0(model)
        self.assertEqual([a['status'] for a in attempts[:3]], ['failed'] * 3)
        self.assertEqual(len(model.transport.sent), 3)
        self.assertTrue(all(a['status'] == 'not_run' for a in attempts[3:]))
        self.assertIn('3 consecutive failed attempts', attempts[3]['detail'])

    def test_total_failures_halt_the_phase(self):
        calls = []

        def respond(body):
            calls.append(1)
            return (529, None) if len(calls) % 2 else message('not json')
        stops = dict(praxis.PHASE0['stops'], max_consecutive_failures=0, max_failures=2)
        attempts = self.phase0(adapter(respond), stops=stops)
        self.assertEqual(sum(a['status'] == 'failed' for a in attempts), 2)
        self.assertEqual(sum(a['status'] == 'not_run' for a in attempts), 42)

    def test_reservation_overrun_halts_the_phase(self):
        def respond(body):
            text = '{"queries": ["x"]}' if body['system'] == PROMPTS['planner'] else step('search', query='x')
            return message(text, usage={'input_tokens': 10 ** 6, 'output_tokens': 1})
        model = adapter(respond)
        attempts = self.phase0(model)
        self.assertEqual(attempts[0]['status'], 'budget_exhausted')
        self.assertTrue(attempts[0]['usage']['overruns'])
        self.assertTrue(all(a['status'] == 'not_run' and 'reservation' in a['detail'] for a in attempts[1:]))

    def test_deadline_is_prospective(self):
        model = adapter(lambda body: message(step('search', query='x')))
        stops = dict(praxis.PHASE0['stops'], deadline_seconds=60.0)  # below one attempt's 120 s ceiling
        attempts = self.phase0(model, stops=stops)
        self.assertEqual(model.transport.sent, [])
        self.assertTrue(all(a['status'] == 'not_run' and a['detail'] == 'phase deadline reached' for a in attempts))

    def test_halt_survives_a_resume(self):
        model = adapter(lambda body: message(step('search', query='x'), model='substituted-model'))
        p = praxis.PHASE0
        frozen, h = freeze(manifest(self.questions, self.snapshot, model, p['budget'], 1, 7, 'fixture',
                                    cost_cap_usd=p['cost_cap_usd'], stops=p['stops']))
        log = os.path.join(self.dir.name, 'r.jsonl')
        run_experiment(frozen, h, self.questions, self.snapshot, model, log)
        with open(log) as f:
            lines = f.read().splitlines()
        cut = next(i for i, l in enumerate(lines) if 'not_run' in l) + 1
        with open(log, 'w') as f:  # keep the halted attempt and one not_run entry, drop the rest
            f.write('\n'.join(lines[:cut]) + '\n')
        entries = run_experiment(frozen, h, self.questions, self.snapshot, model, log)
        self.assertEqual(len(model.transport.sent), 1)
        self.assertEqual(sum(e['attempt']['status'] == 'not_run' for e in entries), 43)

    def test_stop_rules_are_validated(self):
        model = adapter([])
        for bad in ({'deadline_seconds': 1.0}, dict(praxis.PHASE0['stops'], max_failures=-1),
                    dict(praxis.PHASE0['stops'], halt_on_overrun=1), dict(praxis.PHASE0['stops'], deadline_seconds=3600)):
            with self.assertRaises(ValueError):
                manifest(self.questions, self.snapshot, model, Budget(), 1, 7, 'x', stops=bad)


class Gate(Base):
    def test_https_transport_refuses_without_two_matching_authorizations(self):
        h = 'a' * 64
        with mock.patch.object(HttpsTransport, 'send', side_effect=AssertionError('network')):
            for env, arg, digest_ in (({}, h, h), ({'OMNIS_PRAXIS_LIVE': h}, None, h), ({'OMNIS_PRAXIS_LIVE': h}, 'b' * 64, h),
                                      ({'OMNIS_PRAXIS_LIVE': 'b' * 64}, h, h), ({'OMNIS_PRAXIS_LIVE': 'x'}, 'x', 'x')):
                with mock.patch.dict(os.environ, env, clear=True):
                    with self.assertRaises(PermissionError):
                        HttpsTransport(digest_, arg)

    def test_live_transport_without_a_key_halts_before_sending(self):
        h = 'c' * 64
        with mock.patch.dict(os.environ, {'OMNIS_PRAXIS_LIVE': h}, clear=True), \
                mock.patch.object(HttpsTransport, 'send', side_effect=AssertionError('network')) as send:
            model = LiveModel(AnthropicMessages(MODEL), HttpsTransport(h, h), PRICES)
            with self.assertRaises(StopRun):
                model.complete(self.request())
            send.assert_not_called()

    def test_cli_refuses_to_write_inside_the_repository(self):
        inside = os.path.join(os.path.dirname(praxis_live.__file__), 'phase0_manifest.json')
        with self.assertRaises(SystemExit):
            praxis_live.main(['manifest', '--model', MODEL, '--input-per-mtok', '0.1', '--output-per-mtok', '0.5',
                              '--out', inside])
        self.assertFalse(os.path.exists(inside))


class Rehearsal(Base):
    def test_phase0_rehearsal_completes_within_bounds(self):
        out = praxis_live.rehearse(MODEL, 'low', 'disabled', PRICES, os.path.join(self.dir.name, 'r.jsonl'))
        self.assertEqual(out['attempts'], 44)
        self.assertEqual(out['status']['failed'] + out['status']['not_run'], 0)
        self.assertLessEqual(out['max_attempt_tokens'], praxis.PHASE0['budget'].tokens)
        self.assertLessEqual(out['reserved_ceiling_usd'], praxis.PHASE0['cost_cap_usd'])
        # The token ceiling bounds the real cost of any attempt, whatever the model does.
        self.assertLessEqual(praxis.PHASE0['budget'].tokens * PRICES['output_per_token'], praxis.PHASE0['budget'].cost_usd)

    def test_manifest_records_the_configuration(self):
        model = adapter([])
        frozen, h = praxis_live.phase0_manifest(model)
        self.assertEqual(h, praxis_live.phase0_manifest(adapter([]))[1])  # deterministic
        self.assertEqual(frozen['model']['wire']['model'], MODEL)
        self.assertEqual(frozen['model']['retries'], 0)
        self.assertEqual(frozen['stops'], praxis.PHASE0['stops'])
        self.assertEqual((frozen['runs'], frozen['cost_cap_usd'], frozen['budget']['tokens'], frozen['budget']['cost_usd']),
                         (1, 2.0, 20000, 0.045))
        self.assertEqual(frozen['split'], 'development')
        self.assertNotEqual(h, praxis_live.phase0_manifest(LiveModel(AnthropicMessages(MODEL, effort='medium'),
                                                                     RecordedTransport([]), PRICES))[1])

    def test_simulated_provider_round_trips_the_view(self):
        respond = simulated_provider(MODEL, self.questions)
        model = adapter(respond)
        out, usage = model.complete(self.request())
        self.assertEqual(out, {'action': 'search', 'query': self.q['query']})
        self.assertGreater(usage['input_tokens'], 0)


if __name__ == '__main__':
    unittest.main()
