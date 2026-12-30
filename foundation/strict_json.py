"""Bind verified JSON values to the exact stored text; standard library only."""
import json


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate key')
        result[key] = value
    return result


def load_exact(text, serialize, error):
    """Parse an object and require text to be exactly serialize(value).

    A digest over a parsed value does not bind the stored text: duplicate keys
    (last-wins in Python, first-wins elsewhere) or reformatting would otherwise
    pass verification. Every failure is reported as ValueError(error).
    """
    try:
        value = json.loads(text, object_pairs_hook=unique_pairs)
        if type(value) is dict and serialize(value) == text:
            return value
    except (TypeError, ValueError, RecursionError):
        pass
    raise ValueError(error)
