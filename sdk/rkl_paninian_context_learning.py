"""Contextual relation learning; external labels never override canonical relations."""
from sdk.rkl_paninian_context import PaninianContext
from sdk.rkl_shared_demo import SharedRecognition
from sdk.rkl_exchange import encode, receive
from proof_lab.semantic_paninian_types import ClaimRelation

AXES = ("identity","entailment","polarity","time","functional","unresolved")
SOURCE = "\n".join(
    ["axis "+a+" count" for a in AXES] +
    ["target r"+str(i)+" count "+" ".join(str(int(i==j)) for j in range(len(AXES))) for i in range(len(AXES))] +
    ["flip "+" ".join(AXES)] +
    ["invariant r"+str(i) for i in range(len(AXES))])

class ContextLearning:
    def __init__(self,presentation,label_contract):
        if type(label_contract) is not str or not label_contract:
            raise ValueError("explicit label contract required")
        self.context=PaninianContext(presentation)
        self.memory=SharedRecognition(SOURCE,"paninian-context-v1:"+self.context.presentation_hash+":"+label_contract)

    def recognize(self,claim):
        normalized,comparisons=self.context.inspect(claim)
        relations={r.relation for _,r in comparisons}
        R=ClaimRelation
        bits=(int(R.IDENTICAL in relations),
              int(bool(relations & {R.LEFT_ENTAILS_RIGHT,R.RIGHT_ENTAILS_LEFT})),
              int(R.CONTRADICTS_POLARITY in relations),
              int(R.CONTRADICTS_TIME in relations),
              int(R.CONTRADICTS_FUNCTIONAL_TARGET in relations),
              int(normalized.canonical is None or R.UNRESOLVED in relations))
        return normalized,comparisons,bits

    def observe(self,claim,origin,record,label):
        _,_,bits=self.recognize(claim)
        event=self.memory.evidence(origin,record,bits,label)
        self.memory.accept(event)
        return encode(event)

    def receive(self,payload,*,authorize):
        return receive(self.memory,payload,authorize=authorize)

    def predict(self,claim,record,*,curvature=False):
        normalized,relations,bits=self.recognize(claim)
        predict=self.memory.curvature_predict if curvature else self.memory.predict
        return normalized,relations,predict(record,bits)
