"""SCS-10: bounded fictional-unit authorization reference SDK.

No real funds, cryptography, QPU, network or deployment. Only submit(bytes)
is an untrusted-data port. Local authorization, commissioning, the journal
and all effects are trusted by contract; Python and SQLite are not an
independently protected hardware boundary. See sdk/SOVEREIGN_SAFETY.md.
"""
from __future__ import annotations
from dataclasses import dataclass, replace, asdict
from pathlib import Path
from typing import Callable
import json
import os
import sqlite3
import re
import tempfile

TOTAL = 8
RESERVE = 2
LEDGER = "SCS-DEMO-UNITS"
RECIPIENTS = ("A", "B")
MAX_COUNTER = 2**63 - 1
MAX_WIRE_BYTES = 512
WIRE_FIELDS = frozenset(("ledger", "op", "source", "to", "amount", "version", "epoch"))

@dataclass(frozen=True, slots=True)
class State:
    vault: int = TOTAL
    a: int = 0
    b: int = 0
    version: int = 0
    epoch: int = 0
    intent_to: str | None = None
    intent_amount: int | None = None

@dataclass(frozen=True, slots=True)
class Command:
    to: str
    amount: int
    version: int
    epoch: int

    def wire(self) -> bytes:
        return json.dumps(dict(ledger=LEDGER, op="release", source="vault",
                               to=self.to, amount=self.amount,
                               version=self.version, epoch=self.epoch),
                          sort_keys=True, separators=(",", ":")).encode()

@dataclass(frozen=True, slots=True)
class Result:
    state: State
    status: str
    commit: Command | None = None

def _unique_pairs(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate key")
        d[k] = v
    return d

def decode(raw: bytes) -> Command | None:
    """Strict bounded recognition; no authentication claim, exact typed equality."""
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_WIRE_BYTES:
        return None
    try:
        d = json.loads(raw.decode("utf-8", errors="strict"), object_pairs_hook=_unique_pairs)
        if type(d) is not dict or frozenset(d) != WIRE_FIELDS:
            return None
        if (d["ledger"], d["op"], d["source"]) != (LEDGER, "release", "vault"):
            return None
        if type(d["to"]) is not str or d["to"] not in RECIPIENTS:
            return None
        for k, low, high in (("amount", 1, TOTAL),
                            ("version", 0, MAX_COUNTER), ("epoch", 0, MAX_COUNTER)):
            if type(d[k]) is not int or not low <= d[k] <= high:
                return None
        return Command(d["to"], d["amount"], d["version"], d["epoch"])
    except (ValueError, UnicodeError, RecursionError, OverflowError):
        return None

def invariant(s: State) -> bool:
    if not all(type(x) is int for x in (s.vault,s.a,s.b,s.version,s.epoch)):
        return False
    if not (s.vault >= RESERVE and s.a >= 0 and s.b >= 0
            and s.vault+s.a+s.b == TOTAL
            and 0 <= s.version <= TOTAL-RESERVE
            and s.version <= s.a+s.b
            and s.version <= s.epoch <= MAX_COUNTER):
        return False
    if s.intent_to is None:
        return s.intent_amount is None
    return (type(s.intent_to) is str and s.intent_to in RECIPIENTS
            and type(s.intent_amount) is int and 1 <= s.intent_amount <= s.vault-RESERVE)

def current_intent(s: State) -> Command | None:
    if s.intent_to is None:
        return None
    return Command(s.intent_to, s.intent_amount, s.version, s.epoch)

def local_approve(s: State, to: str, amount: int) -> Result:
    """Trusted local intent event; NOT callable from the untrusted wire parser."""
    if not invariant(s):
        raise ValueError("invalid protected state")
    if (s.epoch >= MAX_COUNTER or type(to) is not str or to not in RECIPIENTS
            or type(amount) is not int or not 1 <= amount <= s.vault-RESERVE):
        return Result(s, "HOLD")
    return Result(replace(s, epoch=s.epoch+1, intent_to=to, intent_amount=amount), "AUTHORIZED")

def local_cancel(s: State) -> Result:
    if not invariant(s):
        raise ValueError("invalid protected state")
    if s.epoch >= MAX_COUNTER:
        return Result(s, "HOLD_COUNTER")
    return Result(replace(s, epoch=s.epoch+1, intent_to=None, intent_amount=None), "REVOKED")

def request(s: State, raw: bytes) -> Result:
    """The sole untrusted-data transition of the mathematical kernel."""
    if not invariant(s):
        raise ValueError("invalid protected state")
    c = decode(raw)
    if c is None:
        return Result(s, "HOLD_MALFORMED")
    if s.epoch >= MAX_COUNTER:
        return Result(s, "HOLD_COUNTER")
    if c != current_intent(s):
        return Result(s, "HOLD_INTENT")
    if c.amount > s.vault-RESERVE:
        return Result(s, "HOLD_RESERVE")
    t = State(s.vault-c.amount, s.a+(c.amount if c.to=="A" else 0),
              s.b+(c.amount if c.to=="B" else 0), s.version+1, s.epoch+1)
    if not invariant(t):
        raise ValueError("internal invariant violation")
    return Result(t, "COMMITTED", c)

def _connect(path: str | Path):
    # mode=rw prevents silent recreation after a missing/lost database.
    uri = Path(path).resolve().as_uri()+"?mode=rw"
    db = sqlite3.connect(uri, uri=True, isolation_level=None, timeout=15)
    try:
        db.execute("PRAGMA synchronous=FULL")
        return db
    except BaseException:
        db.close()
        raise

MAX_OUTER=MAX_WIRE_BYTES+128

def scope_valid(scope):
    return type(scope) is str and re.fullmatch(r"[A-Za-z0-9._-]{1,64}",scope) is not None

def scoped_wire(scope,command:Command)->bytes:
    if not scope_valid(scope): raise ValueError("invalid instance scope")
    return json.dumps({"instance":scope,"command":json.loads(command.wire())},
                      sort_keys=True,separators=(",",":")).encode()

def parse_scope(raw, scope):
    if type(raw) is not bytes or not 0<len(raw)<=MAX_OUTER: return None
    try:
        x=json.loads(raw.decode("utf-8",errors="strict"),object_pairs_hook=_unique_pairs)
        if type(x) is not dict or set(x)!={"instance","command"} or type(x["instance"]) is not str or x["instance"]!=scope:
            return None
        if type(x["command"]) is not dict: return None
        return json.dumps(x["command"],sort_keys=True,separators=(",",":"),
                          allow_nan=False).encode()
    except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):
        return None

def _state_text(s:State):
    return json.dumps(asdict(s),sort_keys=True,separators=(",",":"))

def _scope_db(db,scope):
    row=db.execute("SELECT instance FROM meta WHERE id=1").fetchone()
    if row is None or row[0]!=scope or not scope_valid(row[0]):
        raise ValueError("journal commissioning scope mismatch")

SCHEMA="""
CREATE TABLE meta(id INTEGER PRIMARY KEY CHECK(id=1), instance TEXT NOT NULL) STRICT;
CREATE TABLE events(seq INTEGER PRIMARY KEY CHECK(seq>0), kind TEXT NOT NULL
  CHECK(kind IN ('approve','revoke','submit')),
  recipient TEXT, amount INTEGER, raw BLOB, post TEXT NOT NULL,
  CHECK((kind='approve' AND recipient IS NOT NULL AND amount IS NOT NULL AND raw IS NULL) OR
        (kind='revoke' AND recipient IS NULL AND amount IS NULL AND raw IS NULL) OR
        (kind='submit' AND recipient IS NULL AND amount IS NULL AND raw IS NOT NULL))
) STRICT;
CREATE TRIGGER no_event_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER no_event_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER no_meta_update BEFORE UPDATE ON meta BEGIN SELECT RAISE(ABORT,'static scope'); END;
CREATE TRIGGER no_meta_delete BEFORE DELETE ON meta BEGIN SELECT RAISE(ABORT,'static scope'); END;
"""

def initialize_journal(path, scope):
    if not scope_valid(scope):raise ValueError("invalid instance scope")
    path=Path(path)
    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    db=sqlite3.connect(path,isolation_level=None)
    try:
        db.execute("PRAGMA journal_mode=DELETE")
        db.execute("PRAGMA synchronous=FULL")
        db.executescript("BEGIN IMMEDIATE;\n"+SCHEMA)
        db.execute("INSERT INTO meta VALUES(1,?)",(scope,))
        db.commit()
    finally:db.close()

def _event(s,scope,kind,to=None,amount=None,raw=None):
    if kind=="approve": return local_approve(s,to,amount)
    if kind=="revoke": return local_cancel(s)
    if kind=="submit":
        inner=parse_scope(raw,scope)
        return Result(s,"HOLD_SCOPE") if inner is None else request(s,inner)
    raise ValueError("unknown event")

def _replay(db,scope):
    """Full ordered memory from independently protected genesis and journal."""
    _scope_db(db,scope)
    s=State()
    commits=[]
    for seq,kind,to,amount,raw,post in db.execute(
            "SELECT seq,kind,recipient,amount,raw,post FROM events ORDER BY seq"):
        if seq!=s.epoch+1: raise ValueError("journal sequence gap")
        r=_event(s,scope,kind,to,amount,raw)
        if r.state==s or r.state.epoch!=seq or not invariant(r.state):
            raise ValueError("non-admitted journal transition")
        if _state_text(r.state)!=post: raise ValueError("journal state mismatch")
        if r.commit is not None:
            if r.status!="COMMITTED" or r.commit!=current_intent(s):
                raise ValueError("journal authorization mismatch")
            commits.append((seq,r.commit.to,r.commit.amount,r.commit.version,r.commit.epoch))
        s=r.state
    if len(commits)!=s.version: raise ValueError("journal commit-count mismatch")
    return s,tuple(commits)

class JournalLedger:
    """Only submit() is untrusted. Trusted journal is authoritative."""
    def __init__(self,journal_path,scope,*,_test_hook:Callable[[str],None]|None=None):
        if not scope_valid(scope):raise ValueError("invalid scope")
        self.path=Path(journal_path)
        self.scope=scope
        self._hook=_test_hook or (lambda stage:None)

    def inspect(self):
        db=_connect(self.path)
        try:
            db.execute("BEGIN")
            out=_replay(db,self.scope);db.commit();return out
        finally: db.close()

    def _apply(self,kind,to=None,amount=None,raw=None):
        db=None
        try:
            db=_connect(self.path);db.execute("BEGIN IMMEDIATE")
            s,_=_replay(db,self.scope)
            r=_event(s,self.scope,kind,to,amount,raw)
            if not invariant(r.state):raise ValueError("unsafe state")
            if r.state!=s:
                if r.state.epoch!=s.epoch+1:raise ValueError("non-monotone epoch")
                db.execute("INSERT INTO events VALUES(?,?,?,?,?,?)",
                    (r.state.epoch,kind,to,amount,raw,_state_text(r.state)))
                self._hook("after_journal_append")
                verified,_=_replay(db,self.scope)
                if verified!=r.state:raise ValueError("replay mismatch")
            db.commit()
            self._hook("after_journal_commit")
            c=current_intent(r.state)
            return r.status,(scoped_wire(self.scope,c) if r.status=="AUTHORIZED" and c is not None else None)
        except (sqlite3.Error,ValueError,OSError):
            if db is not None and db.in_transaction:
                try:db.rollback()
                except sqlite3.Error:pass
            return "UNKNOWN_RECONCILE",None
        finally:
            if db is not None:db.close()
    def submit(self,raw:bytes):
        if type(raw) is not bytes or not 0 < len(raw) <= MAX_OUTER:
            return "HOLD_SCOPE"
        return self._apply("submit",raw=raw)[0]
    def local_authorize(self,to,amount):return self._apply("approve",to=to,amount=amount)
    def local_revoke(self):return self._apply("revoke")[0]

    def rebuild_mirror(self,path):
        """Optional untrusted read-only cache. Not consulted by submit.
        Only local trusted configuration supplies the destination path.
        """
        p=Path(path)
        root=self.path.resolve()
        target=p.resolve()
        # Prevent accidental local misconfiguration targeting journal or sidecars.
        if target==root or target.parent==root.parent or root.parent in target.parents:
            raise ValueError("mirror must be outside protected journal directory")
        s,commits=self.inspect()
        payload={"class":"NON_AUTHORITATIVE_MIRROR","instance":self.scope,
                 "state":asdict(s),"commits":commits}
        fd,tmp=tempfile.mkstemp(prefix=".scs-mirror-",dir=p.parent)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f:
                json.dump(payload,f,sort_keys=True);f.write("\n")
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        return payload


def _require(ok, detail):
    if not ok:
        raise RuntimeError(detail)

from collections import deque
from itertools import product

def abstract(s):
    return (s.vault, s.a, s.b, s.version, s.intent_to, s.intent_amount)

def concretize(x, epoch=100):
    return State(*x[:4], epoch, *x[4:])

def model_check():
    """Epoch quotient: current versus noncurrent version/epoch. All other
    well-formed commands in the bounded domain are enumerated. Counter-boundary
    behavior is independently checked and is a stutter (reject) refinement.
    """
    root = abstract(State())
    seen = {root}
    todo = deque([root])
    counts = {'abstract_states': 0, 'transitions': 0, 'commits': 0, 'request_rejections': 0, 'native_crossings': 0}
    while todo:
        x = todo.popleft()
        s = concretize(x)
        _require(invariant(s), 'model_check line 20')
        events = [('local', local_cancel(s))]
        events += [('local', local_approve(s, to, n)) for to, n in product(RECIPIENTS, range(1, TOTAL + 1))]
        events.append(('malformed', request(s, b'{')))
        for to, n, fresh_v, fresh_e in product(RECIPIENTS, range(1, TOTAL + 1), (False, True), (False, True)):
            c = Command(to, n, s.version if fresh_v else s.version + 1, s.epoch if fresh_e else s.epoch + 1)
            z = request(s, c.wire())
            expected = fresh_v and fresh_e and ((to, n) == (s.intent_to, s.intent_amount)) and (n <= s.vault - RESERVE)
            _require((z.status == 'COMMITTED') == expected, 'model_check line 29')
            events.append(('request', z))
        for kind, r in events:
            t = r.state
            counts['transitions'] += 1
            _require(invariant(t), 'model_check line 36')
            if r.commit is not None:
                counts['commits'] += 1
                c = r.commit
                _require(kind == 'request' and c == current_intent(s), 'model_check line 40')
                _require(t.epoch == s.epoch + 1 and t.version == s.version + 1 and (current_intent(t) is None), 'model_check line 41')
                _require((t.vault, t.a, t.b) == (s.vault - c.amount, s.a + (c.amount if c.to == 'A' else 0), s.b + (c.amount if c.to == 'B' else 0)), 'model_check line 42')
            elif kind in ('request', 'malformed'):
                counts['request_rejections'] += 1
                _require(t == s, 'model_check line 47')
            else:
                _require((t.vault, t.a, t.b, t.version) == (s.vault, s.a, s.b, s.version), 'model_check line 49')
                if t != s:
                    _require(t.epoch == s.epoch + 1, 'model_check line 50')
            y = abstract(t)
            if y not in seen:
                seen.add(y)
                todo.append(y)
        exhausted = concretize(x, MAX_COUNTER)
        _require(local_cancel(exhausted).state == exhausted, 'model_check line 56')
        for to, n in product(RECIPIENTS, range(1, TOTAL + 1)):
            _require(local_approve(exhausted, to, n).state == exhausted, 'model_check line 58')
            _require(request(exhausted, Command(to, n, exhausted.version, MAX_COUNTER).wire()).state == exhausted, 'model_check line 59')
    counts['abstract_states'] = len(seen)
    return counts

def verify_reference():
    """Exact finite quotient and local adapter smoke test; not a security certification."""
    counts = model_check()
    with tempfile.TemporaryDirectory(prefix="scs-sdk-") as directory:
        home=Path(directory)
        root=home/"root"
        root.mkdir()
        path=root/"state.db"
        initialize_journal(path,"SDK-TEST")
        j=JournalLedger(path,"SDK-TEST")
        _require(j.submit(b"invalid")=="HOLD_SCOPE","malformed")
        status, wire=j.local_authorize("A",2)
        _require(status=="AUTHORIZED" and type(wire) is bytes,"approval")
        _require(j.submit(wire)=="COMMITTED","one authorized commit")
        _require(j.submit(wire)=="HOLD_INTENT","replay")
        state,commits=j.inspect()
        _require((state.vault,state.a,state.b,state.version,len(commits))==(6,2,0,1,1),"settlement invariant")
    return {"scope":"finite ideal reference; independent protected root assumed",
            "crypto_hardness_assumed":False,
            "hardware_or_production_certified":False,
            "model":counts,"journal_smoke":"PASS"}

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify",action="store_true",required=True)
    parser.parse_args()
    print(json.dumps(verify_reference(),sort_keys=True,indent=2))
