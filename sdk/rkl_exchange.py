"""Experimental wire format for compatible RKL evidence; not authentication."""
import json
from sdk.rkl_shared_demo import Evidence

VERSION = "rkl-evidence/1"
MAX_BYTES = 4096

def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate field")
        out[key] = value
    return out

def decode(payload):
    if type(payload) is not bytes or len(payload) > MAX_BYTES:
        raise ValueError("invalid payload")
    try:
        obj = json.loads(payload.decode("utf-8"), object_pairs_hook=_unique)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise ValueError("invalid wire encoding") from exc
    if type(obj) is not dict or set(obj) != {"version","schema","origin","record","bits","label"}:
        raise ValueError("invalid envelope")
    if obj["version"] != VERSION:
        raise ValueError("unsupported version")
    schema = obj["schema"]
    if (type(schema) is not str or len(schema) != 64
            or any(c not in "0123456789abcdef" for c in schema)
            or any(type(obj[k]) is not str or not 1 <= len(obj[k]) <= 256
                   for k in ("origin","record"))
            or type(obj["bits"]) is not list or not 1 <= len(obj["bits"]) <= 8
            or any(type(b) is not int or b not in (0,1) for b in obj["bits"])
            or type(obj["label"]) is not int or obj["label"] not in (0,1)):
        raise ValueError("invalid evidence fields")
    return Evidence(schema, obj["origin"], obj["record"], tuple(obj["bits"]), obj["label"])

def encode(event):
    if type(event) is not Evidence:
        raise ValueError("evidence required")
    payload = json.dumps({"version":VERSION,"schema":event.schema,
        "origin":event.origin,"record":event.record,"bits":event.bits,
        "label":event.label}, sort_keys=True, separators=(",",":"),
        ensure_ascii=True).encode("ascii")
    if decode(payload) != event:
        raise ValueError("noncanonical evidence")
    return payload

def receive(receiver, payload, *, authorize):
    """Caller must supply a trust policy; schema and replay checks still apply."""
    event = decode(payload)
    if authorize(event, payload) is not True:
        raise ValueError("evidence not authorized")
    return receiver.accept(event)
