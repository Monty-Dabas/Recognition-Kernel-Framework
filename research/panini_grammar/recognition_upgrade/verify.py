"""PG-RC: bounded recognition adapter, not an independent grammar engine.
Run at repo root: python3.12 -B -m research.panini_grammar.recognition_upgrade.verify
"""
import hashlib
import json
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from proof_lab import karaka_vibhakti_carrier as k
from proof_lab import pada_to_line_external_sandhi as s

BASE = "dbf58ed0b798a1939c909122d320d4352d7b0172"
ROLES = tuple(k.SANJNA) + ("śeṣa",)
VOICES = ("kartari", "karmaṇi")
def case(role, voice):
    if role not in ROLES or voice not in VOICES:
        raise ValueError("outside declared comparison bank")
    f = {"verb": {"voice": voice}, "nominals": [{"stem":"x","rel":role}]}
    return k.assign(f)["x"]["vibhakti"]

def candidates(readings):
    if any(v not in VOICES for v in readings):
        raise ValueError("unknown observation")
    return [r for r in ROLES if all(case(r,v)==n for v,n in readings.items())]

def decide(readings):
    bank = candidates(readings)
    if not bank:
        return {"status":"CONTRADICTION","candidates":[]}
    if len(bank)==1:
        return {"status":"SUPPORTED","role":bank[0]}
    probes = [v for v in VOICES if v not in readings
              and len({case(r,v) for r in bank})>1]
    return {"status":"REQUEST_EVIDENCE","candidates":bank,"probes":probes}

def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",",":")).encode()
def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def trace_line(name):
    labels, expected = s.LINES[name]
    state = tuple(s.tok(s.PADAS[p][1]) for p in labels)
    initial = state
    events = []
    for _ in range(40):
        for sid, fn in sorted(s.RULES,key=lambda r:(r[0].startswith("8."),r[0])):
            new = fn(state)
            if new is not None and new != state:
                events.append({"rule":sid,"before":state,"after":new})
                state = new
                break
        else:
            assert s.render(state)==expected
            # Only the new trace is compared with the existing bounded function.
            end, path = s.derive(initial,s.RULES)
            assert end==state and path==[e["rule"] for e in events]
            record = {"source":BASE,"line":name,"padas":labels,
                      "provenance":[s.PADAS[p][0] for p in labels],
                      "initial":initial,"events":events,"output":s.render(state)}
            return record
    raise AssertionError("bounded path did not terminate")

def ledger(record):
    header = {k:v for k,v in record.items() if k not in ("events",)}
    prev = digest(header)
    rows=[]
    for e in record["events"]:
        row={"previous":prev,"event":e}
        prev=digest(row)
        rows.append({**row,"hash":prev})
    return {"header":header,"rows":rows,"head":prev}

def replay(record, packet, expected_head):
    # Compare the actual source-bound transition sequence, not just self-hashes.
    return (packet==ledger(record) and packet["head"]==expected_head)

def mul(a,b):
    out={}
    for w,c in a.items():
        for x,d in b.items():
            out[w+x]=out.get(w+x,0)+c*d
    return {w:c for w,c in out.items() if c}

def payload(word):
    p={():1}
    for e in word:
        p=mul({():1,(e,):1},p)
    return p

def mm(a,b):
    return [[sum((a[i][k]*b[k][j] for k in range(len(b))),F(0))
             for j in range(len(b[0]))] for i in range(len(a))]
def sub(a,b):
    return [[x-y for x,y in zip(r,t)] for r,t in zip(a,b)]

def build():
    # Exact T68 comparisons: one role label, two supplied voice contexts.
    table={r:{v:case(r,v) for v in VOICES} for r in ROLES}
    signatures={tuple(t[v] for v in VOICES) for t in table.values()}
    passive=decide({"karmaṇi":3})
    census=[decide({"karmaṇi":case(r,"karmaṇi")}) for r in ROLES]
    acquired=sum(x["status"]=="REQUEST_EVIDENCE" for x in census)
    assert acquired==2 and len(signatures)==7
    complete=[decide(table[r]) for r in ROLES]
    l1,l2=s.LINES
    lines=[trace_line(n) for n in (l1,l2)]
    provenance=[p for line in lines for p in line["provenance"]]
    frames=[k.assign(k.GAYATRI_L1),k.assign(k.GAYATRI_L2)]
    actual={name:v["vibhakti"] for frame in frames for name,v in frame.items()
            if v["vibhakti"] is not None}
    # Two-dimensional rational coordinate of the passive-case collision.
    P=[[F(1,2),F(1,2)],[F(1,2),F(1,2)]]
    I=[[F(1),F(0)],[F(0),F(1)]]
    Q=sub(I,P)
    D=[[F(case("agent","kartari")),F(0)],
       [F(0),F(case("instrument","kartari"))]]
    residue=mm(mm(Q,D),P)
    correction=mm(mm(mm(mm(P,D),Q),D),P)
    left=mm(mm(P,mm(D,D)),P)
    right=mm(mm(mm(P,D),P),mm(D,P))
    packets=[ledger(line) for line in lines]
    mutated=json.loads(canonical(packets[0]))
    mutated["rows"][0]["event"]["rule"]="UNLICENSED"
    # Rehash the altered chain, but it still cannot match the expected source.
    prev=digest(mutated["header"])
    for row in mutated["rows"]:
        row["previous"]=prev
        row["hash"]=digest({"previous":prev,"event":row["event"]})
        prev=row["hash"]
    mutated["head"]=prev
    words=[tuple(f"{i}:{e['rule']}" for i,e in enumerate(line["events"]))
           for line in lines]
    polys=[payload(w) for w in words]
    checks={
      "seven_roles_distinguished_by_joint_context":len(signatures)==len(ROLES)==7,
      "passive_case_collision_abstains":passive["status"]=="REQUEST_EVIDENCE"
          and set(passive["candidates"])=={"agent","instrument"},
      "adaptive_probe_resolves_every_admitted_role":
          all(d=={"status":"SUPPORTED","role":r} for r,d in zip(ROLES,complete)),
      "minimum_one_extra_binary_label_for_collision":len(passive["candidates"])==2
          and len({case(r,"kartari") for r in passive["candidates"]})==2,
      "impossible_joint_reading_refused":decide({"kartari":1,"karmaṇi":2})["status"]=="CONTRADICTION",
      "case_only_wrongly_identifies_roles_control":case("agent","karmaṇi")==case("instrument","karmaṇi"),
      "gayatri_cases_match_frozen_oracle":actual==k.PADA_VIBHAKTI,
      "implicit_agent_retained_no_pada":frames[0]["(vayam)"]["abhihita"] and frames[0]["(vayam)"]["vibhakti"] is None,
      "guard_erasure_exposes_wrong_case":k.assign(k.PASSIVE_L1,guard_2_3_1=False)["bhargas"]["vibhakti"]==2
          and k.assign(k.PASSIVE_L1)["bhargas"]["vibhakti"]==1,
      "two_mantra_lines_recognized":all(line["output"]==s.LINES[line["line"]][1] for line in lines),
      "five_derived_and_five_supplied_preserved":sum(p.startswith("DERIVED") for p in provenance)==5 and len(provenance)==10,
      "all_trace_payloads_have_unit_zero_reading":all(p.get(())==1 for p in polys),
      "ordered_composition_for_every_split":all(payload(w)==mul(payload(w[j:]),payload(w[:j]))
          for w in words for j in range(len(w)+1)),
      "word_order_not_erased":payload(("a","b"))!=payload(("b","a")),
      "complementary_residue_nonzero":residue!=[[0,0],[0,0]],
      "seam_correction_exact":sub(left,right)==correction==P,
      "ledger_replay":all(replay(line,p,p["head"]) for line,p in zip(lines,packets)),
      "rehash_mutation_rejected":not replay(lines[0],mutated,packets[0]["head"]),
    }
    if not all(checks.values()):
        raise AssertionError([name for name,ok in checks.items() if not ok])
    return {"schema":"rkf.pg-recognition-adapter.v1","status":"PASS_FINITE_ADAPTER",
            "source":BASE,"checks":checks,"role_table":table,
            "passive_case_3":passive,"adaptive":{"initial":7,"extra":acquired,
            "total":7+acquired,"both_contexts_baseline":14},
            "mantra":packets,"path_lengths":[len(w) for w in words],
            "payload_terms":[len(p) for p in polys],
            "seam_correction":[[str(x) for x in row] for row in correction],
            "frozen_credit":{"PG":0,"sutras":0,"word_positions":0},
            "open_gates":["general lexical meaning","Vedic accent","five supplied padas",
                          "source transmission S1-S7","independent linguistic review",
                          "whole grammar closure"]}

if __name__=="__main__":
    if sys.version_info[:2]!=(3,12):
        raise SystemExit("Python 3.12 required")
    result=build()
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))

