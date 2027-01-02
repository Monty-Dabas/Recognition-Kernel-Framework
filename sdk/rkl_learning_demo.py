"""Source-tree integration experiment; no wheel dependency or new learner."""
from recognition_sdk.rkl import compile_rkl
from applications.recognition_unified.recognition_learning import RecognitionLedger

class ResidueLearning:
    def __init__(self, source):
        self.program = compile_rkl(source)
        n = len(self.program.invariant)
        if not 1 <= n <= 8:
            raise ValueError("require 1..8 declared invariants")
        self.cut = tuple(range(n))
        self.ledger = RecognitionLedger(n, 2, (self.cut,))

    def features(self, record, values):
        return tuple(int(r != 0) for r in self.program.verify(record, values)["residue"])

    def predict(self, record, values):
        return self.ledger.probabilities(self.features(record, values), self.cut)

    def observe(self, record, values, label):
        if type(label) is not int or label not in (0, 1):
            raise ValueError("independently supplied binary label required")
        bits = self.features(record, values)
        prior = self.ledger.probabilities(bits, self.cut)
        self.ledger.learn(bits, label)
        return prior, self.ledger.probabilities(bits, self.cut)

    def curvature_predict(self, record, values, *, order=1):
        """Delegate to the canonical T48 exponential recognizer.

        The native module currently uses a script-style sibling import.
        No global path mutation: use its existing module if importable.
        """
        from applications.recognition_unified.native_curvature_learning import exponential_recognize
        probabilities = self.predict(record, values)
        return {"probabilities": probabilities,
                **exponential_recognize(probabilities, order=order)}
