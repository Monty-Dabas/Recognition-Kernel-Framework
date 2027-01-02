"""Run outside checkout with the installed SDK: python -m sdk.paninian_sdk_example."""
from fractions import Fraction
from proof_lab.semantic_paninian_types import SemanticPresentation, RelationSpec, TypedClaim
from sdk.rkl_execution_router import Device
from sdk.rkl_paninian_cognitive import PaninianCognitive

def main():
    p=SemanticPresentation(
        entity_aliases={"iron":("iron",),"metal":("iron",),"heat":("heat",)},
        predicate_aliases={"responds to":("responds",)},
        entity_types={"iron":"material","heat":"stimulus"},
        ontology_parents={},
        relation_specs={"responds":RelationSpec(("material",),("stimulus",))},
        source_pins={})
    c=PaninianCognitive(p,[Device("host","native-c99",32,64,8,1)],"demo",
        semantic_label_contract="review",context_label_contract="review",frame_label_contract="review")
    claim=TypedClaim("Iron responds to heat","iron","responds to","heat")
    if not c.admit_claim("one",claim)[0]:
        raise RuntimeError("claim not admitted")
    result=c.inspect(("i","i"),claim)
    if result["grammar"]["normal_form"] != ("I",) or result["semantic"].canonical is None:
        raise RuntimeError("recognition mismatch")
    c.observe("context",claim,"local","two",0)
    result=c.execute(("i","i"),"local","three",{"host":lambda x:(-2*x[0],)},authorize=lambda e:True)
    if result["execution"]["status"]!="PASS":
        raise RuntimeError("execution mismatch")
    from research.panini_grammar.vertical_slice import DEFAULT_REQUEST
    for root,sense in (("gam","motion"),("bhU","being"),("labh","obtain")):
        for number in ("singular","dual","plural"):
            for boundary in ("samhita","avasana"):
                request=dict(DEFAULT_REQUEST,root_lexeme=root,root_sense=sense,
                             agent_number=number,verb_number=number,boundary=boundary)
                frame=c.generate_frame(request)
                if frame["status"]!="licensed" or not frame["events"]["verbal"]:
                    raise RuntimeError("historical frame mismatch")
    if c.generate_frame(dict(DEFAULT_REQUEST,verb_number="dual"))["status"]!="rejected":
        raise RuntimeError("agreement control failed")
    if c.generate_frame(dict(DEFAULT_REQUEST,root_lexeme="unknown"))["status"]!="unsupported":
        raise RuntimeError("domain control failed")
    c.observe("frame",dict(DEFAULT_REQUEST),"local","frame-one",1)
    frame,prob=c.predict("frame",dict(DEFAULT_REQUEST),"frame-two")
    if frame["status"]!="licensed" or prob!=(Fraction(1,3),Fraction(2,3)):
        raise RuntimeError("frame learning mismatch")
    print("PASS: Paninian cognitive SDK, 18 historical frames and frame learning")

if __name__=="__main__":
    main()
