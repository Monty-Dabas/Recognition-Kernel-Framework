"""Use PDRC to request the missing context in the existing finite role bank."""
import argparse
import json

from .verify import ROLES,VOICES,case,candidates,decide
from applications.recognition_unified import representation as rep, purpose_network as pn


def recognize(readings, *, available=VOICES):
    """Categorical one-hot bank over the surviving licensed roles, not a parser."""
    if (not set(readings)<=set(VOICES) or not set(available)<=set(VOICES)
            or any(type(v) is not int or not 1<=v<=7 for v in readings.values())):
        raise ValueError("voice contexts and integer grammatical case 1..7 required")
    old=decide(readings)
    if old["status"]!="REQUEST_EVIDENCE":
        return {**old,"requested_contexts":[]}
    bank=tuple(candidates(readings))
    unit="role_indicator"
    carrier=rep.Schema("licensed-role-candidates",tuple(rep.Axis(r,unit) for r in bank))
    facts={}
    for voice in VOICES:
        # A reported case maps to its exact indicator pattern, not a
        # numerical interpolation between lexical categories.
        cases=sorted({case(r,voice) for r in bank})
        facts[voice]=rep.make_view(carrier,voice,
                            tuple(rep.Axis(f"case_{n}",unit) for n in cases),
                            tuple(tuple(int(case(r,voice)==n) for r in bank) for n in cases))
    network=pn.Network(facts,tuple(pn.Recipe(v,(),(v,),1,"read") for v in VOICES
                                   if v in available and v not in readings))
    purpose=pn.compile_purpose(rep.relational(carrier))
    plan=network.plan(purpose)
    if plan.status!="PASS":
        return {"status":"REQUEST_EVIDENCE","candidates":list(bank),"requested_contexts":[],
                "catalogue_status":plan.status}
    return {"status":"REQUEST_EVIDENCE","candidates":list(bank),"requested_contexts":list(plan.order),
            "catalogue_status":"PASS","declared_cost":plan.cost}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kartari",type=int)
    p.add_argument("--karmaṇi","--karmani",dest="karmani",type=int)
    a=p.parse_args()
    readings={k:v for k,v in (("kartari",a.kartari),("karmaṇi",a.karmani)) if v is not None}
    print(json.dumps(recognize(readings),ensure_ascii=False,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
