"""TASK 004 evaluation: compare OMNIS JSON serializers with the WX-CJSON-1 vectors.

Read-only and offline. The vectors file is passed as an argument, from a local clone of
ryansctt1994-sudo/Weaver_Os (MIT); it is not vendored. Usage:

    python3 -I foundation/integration_001/wx_cjson_conformance.py FOUNDATION_DIR VECTORS_JSON

Prints one JSON report. This is an evaluation, not a conformance claim: WX-CJSON-1 also
constrains the reader (duplicate keys, exponents, BOM, integer range), and the encoders
below are only checked on the valid vectors.
"""
import hashlib
import json
import sys


def _serializers():
    import omnis, execution, commitments, reaudit
    out = {
        'omnis.encode (records.body storage)': omnis.encode,
        'execution.canonical (receipts digest)': execution.canonical,
        'commitments.canonical (journal chain)': lambda v: commitments.canonical(v).decode('utf-8'),
        'reaudit.stored_body (proposals storage)': reaudit.stored_body,
    }
    try:
        import evidence
        out['evidence.canonical (fingerprint)'] = evidence.canonical
    except ImportError:  # pydantic optional
        out['evidence.canonical (fingerprint)'] = None
    return out


def run(foundation, vectors_path):
    sys.path.insert(0, foundation)
    with open(vectors_path, 'rb') as f:
        raw = f.read()
    vectors = json.loads(raw)
    report = {'vectors_sha256': hashlib.sha256(raw).hexdigest(),
              'profile': vectors['profile'], 'valid_count': len(vectors['valid']),
              'reject_count': len(vectors['reject']), 'serializers': {}, 'readers': {}}
    for name, fn in _serializers().items():
        if fn is None:
            report['serializers'][name] = 'not evaluated: optional dependency missing'
            continue
        diverges = []
        for v in vectors['valid']:
            try:
                text = fn(json.loads(v['input']))
            except Exception as exc:  # record, do not hide
                diverges.append(f"{v['id']}: raised {type(exc).__name__}")
                continue
            if text != v['canonical']:
                diverges.append(v['id'])
        report['serializers'][name] = {'agree': len(vectors['valid']) - len(diverges),
                                       'diverge': diverges}
    import strict_json, execution
    readers = {
        'strict_json.load_exact(execution.canonical)':
            lambda b: strict_json.load_exact(b.decode('utf-8'), execution.canonical, 'rejected'),
        'json.loads (Python default)': lambda b: json.loads(b),
    }
    for name, fn in readers.items():
        accepted = []
        for v in vectors['reject']:
            try:
                fn(bytes.fromhex(v['input_hex']))
                accepted.append(v['id'])
            except Exception:
                pass
        # load_exact only accepts a top-level object, so a bare scalar is refused for that
        # reason alone. Re-test each vector wrapped as the value of an object member.
        wrapped = []
        for v in vectors['reject']:
            try:
                fn(b'{"v":' + bytes.fromhex(v['input_hex']) + b'}')
                wrapped.append(v['id'])
            except Exception:
                pass
        report['readers'][name] = {'rejected': len(vectors['reject']) - len(accepted),
                                   'accepted_reject_vectors': accepted,
                                   'accepted_when_wrapped_in_object': wrapped}
    return report


if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1], sys.argv[2]), indent=2, sort_keys=True))
