"""Scoped PG1001 frame evidence; learning does not change licensed grammar."""
from sdk.rkl_shared_demo import SharedRecognition
from sdk.rkl_exchange import encode, receive

AXES=("rejected","unsupported","middle","dual","plural","pause","junction","verbal")
SOURCE="\n".join(
    ["axis "+a+" count" for a in AXES]+
    ["target r"+str(i)+" count "+" ".join(str(int(i==j)) for j in range(len(AXES))) for i in range(len(AXES))]+
    ["flip "+" ".join(AXES)]+["invariant r"+str(i) for i in range(len(AXES))])

class FrameLearning:
    def __init__(self,label_contract):
        if type(label_contract) is not str or not label_contract:
            raise ValueError("explicit label contract required")
        self.memory=SharedRecognition(SOURCE,"pg1001-frame-v1:"+label_contract)

    def recognize(self,request):
        from research.panini_grammar.vertical_slice import generate
        result=generate(request)
        frame=result["request"]
        events=result.get("events",{})
        licensed=result["status"]=="licensed"
        bits=(int(result["status"]=="rejected"),int(result["status"]=="unsupported"),
              int(licensed and frame.get("root_lexeme")=="labh"),
              int(licensed and frame.get("agent_number")=="dual"),
              int(licensed and frame.get("agent_number")=="plural"),
              int(licensed and frame.get("boundary")=="avasana"),
              int(bool(events.get("junction"))),int(bool(events.get("verbal"))))
        return result,bits

    def observe(self,request,origin,record,label):
        _,bits=self.recognize(request)
        event=self.memory.evidence(origin,record,bits,label)
        self.memory.accept(event)
        return encode(event)

    def receive(self,payload,*,authorize):
        return receive(self.memory,payload,authorize=authorize)

    def predict(self,request,record,*,curvature=False):
        result,bits=self.recognize(request)
        fn=self.memory.curvature_predict if curvature else self.memory.predict
        return result,fn(record,bits)
