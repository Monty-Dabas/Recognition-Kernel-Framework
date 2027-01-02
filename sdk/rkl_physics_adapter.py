"""Adapter for existing exact physics demonstrations, not physical measurements."""
from recognition_sdk.physics_examples import sr_lorentz, observer_curvature
from sdk.rkl_shared_demo import SharedRecognition

EXAMPLES = {"lorentz": sr_lorentz, "observer-curvature": observer_curvature}

def replay_example(name):
    if name not in EXAMPLES:
        raise ValueError("unknown physics example")
    result = EXAMPLES[name]()
    residual, adverse = result["residual"], result["adverse_residual"]
    if len(residual) != len(adverse) or not 1 <= len(residual) <= 8:
        raise ValueError("unsupported residual width")
    n = len(residual)
    source = "\n".join(
        [f"axis r{i} normalized" for i in range(n)] +
        [f"target d{i} normalized " + " ".join(str(int(i==j)) for j in range(n)) for i in range(n)] +
        ["flip " + " ".join(f"r{i}" for i in range(n))] +
        [f"invariant d{i}" for i in range(n)])
    learner = SharedRecognition(source, "synthetic control: 0=reference,1=adverse:"+name)
    for record, values, label in (("reference",residual,0),("adverse",adverse,1)):
        # The sign-flip residue is -2 times the original; zero flags are preserved.
        learner.accept(learner.evidence(name,record,values,label))
    return learner, residual, adverse
