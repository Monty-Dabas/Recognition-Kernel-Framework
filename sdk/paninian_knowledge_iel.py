"""Bridge knowledge provenance to caller-supplied native IEL functions."""
from sdk.paninian_knowledge_receipt import verify, PreparedKnowledge

def evidence(index,observation,receipt,origin,event):
    return _evidence(PreparedKnowledge(index),observation,receipt,origin,event)

def _evidence(prepared,observation,receipt,origin,event):
    if not prepared.verify(observation,receipt):
        raise ValueError("invalid knowledge provenance")
    if any(type(x) is not str or not 1<=len(x)<=256 for x in (origin,event)):
        raise ValueError("invalid identity")
    body=receipt["body"]
    return {"index_sha256":body["index_sha256"],
            "observation_sha256":body["observation_sha256"],
            "receipt_sha256":receipt["sha256"],"origin":origin,"event":event}

def export_links(index,links,*,evaluate,authorize):
    events=[]
    prepared=PreparedKnowledge(index)
    for observation,receipt,origin,event in links:
        ev=_evidence(prepared,observation,receipt,origin,event)
        if not authorize(ev):
            raise ValueError("unauthorized evidence")
        events.append(ev)
    return evaluate(events)

def verify_links(index,links,certificate,expected_head,*,replay,evaluate,authorize):
    verified=replay(certificate,expected_head)
    expected=export_links(index,links,evaluate=evaluate,authorize=authorize)
    if verified!=expected:
        raise ValueError("knowledge links do not match committed evidence")
    return verified
