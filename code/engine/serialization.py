"""JSON reader accepting both historical and English game schemas."""
import json as _json
from .legacy_schema import normalize

JSONDecodeError = _json.JSONDecodeError

def loads(value, **kwargs):
    return normalize(_json.loads(value, **kwargs))

def load(stream, **kwargs):
    return normalize(_json.load(stream, **kwargs))

def dumps(value, **kwargs):
    return _json.dumps(value, **kwargs)

def dump(value, stream, **kwargs):
    return _json.dump(value, stream, **kwargs)
