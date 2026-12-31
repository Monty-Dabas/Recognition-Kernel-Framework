"""Read an exact finite spectral request from JSON, emit rational values."""
import argparse
import json
from pathlib import Path
from .engine import Sample, prepare, compile_bank


def report(obj):
    samples = [Sample(**s) for s in obj["samples"]]
    q = obj.get("q",1)
    center = obj.get("center",0)
    phases = obj["phases"]
    sparse = prepare(samples,q=q,center=center,budget=obj.get("budget",0))
    # Fixed query-bank coefficients describe the nominal weighted residual.
    idx = [i for i,_ in sparse.retained]
    bank = compile_bank(idx,phases)
    compact = bank.recognize([a for _,a in sparse.retained])
    values = bank.reconstruct(compact)
    return {"source_terms":sparse.source_terms,"grouped_terms":sparse.grouped_terms,
            "retained_terms":len(idx),"retained_indices":idx,
            "discard_bound":str(sparse.omitted_mass),"input_bound":str(sparse.input_radius),
            "absolute_complex_error_bound":str(sparse.error),
            "bank_rank":bank.rank,"channels":[str(c) for c in compact],
            "values":[[str(x),str(y)] for x,y in values]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request",type=Path)
    args = parser.parse_args()
    print(json.dumps(report(json.loads(args.request.read_text())),indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
