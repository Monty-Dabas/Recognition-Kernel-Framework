"""Run outside checkout with the installed SDK: python -m sdk.paninian_sdk_example."""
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
        semantic_label_contract="review",context_label_contract="review")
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
    print("PASS: Paninian cognitive SDK example")

if __name__=="__main__":
    main()
