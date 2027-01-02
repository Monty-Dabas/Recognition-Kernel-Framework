"""Experimental execution evidence. Caller authorization is not authentication."""
from dataclasses import dataclass
from fractions import Fraction
import re

@dataclass(frozen=True)
class ExecutionEvidence:
    passport: str
    environment: str
    origin: str
    event: str
    route: str
    elapsed_ns: int

class ExecutionLedger:
    def __init__(self, passport, environment, routes):
        if type(passport) is not str or not re.fullmatch("[0-9a-f]{64}",passport):
            raise ValueError("invalid passport")
        if not self.valid_name(environment) or not isinstance(routes,(tuple,list)) or not 1<=len(routes)<=128:
            raise ValueError("invalid compatibility contract")
        if not all(self.valid_name(n) for n in routes) or len(set(routes))!=len(routes):
            raise ValueError("invalid routes")
        self.passport, self.environment = passport, environment
        self.routes = frozenset(routes)
        self._events = {}

    @staticmethod
    def valid_name(value):
        return type(value) is str and 0<len(value)<=256

    def accept(self, evidence, *, authorize):
        if type(evidence) is not ExecutionEvidence:
            raise ValueError("invalid evidence")
        if evidence.passport!=self.passport or evidence.environment!=self.environment:
            raise ValueError("incompatible evidence")
        if not all(self.valid_name(v) for v in (evidence.origin,evidence.event,evidence.route)):
            raise ValueError("invalid identity")
        if evidence.route not in self.routes or type(evidence.elapsed_ns) is not int or not 0<=evidence.elapsed_ns<=10**15:
            raise ValueError("invalid measurement")
        if authorize(evidence) is not True:
            raise ValueError("unauthorized evidence")
        key = (evidence.origin,evidence.event)
        if key in self._events:
            if self._events[key]!=evidence:
                raise ValueError("conflicting evidence")
            return False
        if len(self._events)>=4096:
            raise ValueError("ledger capacity")
        self._events[key]=evidence
        return True

    def export(self):
        return tuple(self._events[k] for k in sorted(self._events))

    def means(self):
        result = {}
        for route in sorted(self.routes):
            values = [e.elapsed_ns for e in self._events.values() if e.route==route]
            if values:
                result[route]=Fraction(sum(values),len(values))
        return result

    def recommend(self, available):
        means = self.means()
        candidates = [n for n in means if n in available]
        return min(candidates,key=lambda n:(means[n],n)) if candidates else None

    def curvature_recommend(self, available):
        """Canonical signed comparison of dimensionless shared latency scores."""
        from applications.recognition_unified.native_curvature_learning import pair_operator
        means = self.means()
        candidates = sorted(n for n in means if n in available)
        if not candidates:
            return None
        scale = max(means[n] for n in candidates) or 1
        winner = candidates[0]
        for n in candidates[1:]:
            result = pair_operator(-means[winner]/scale,-means[n]/scale)
            if result["status"] != "PASS":
                return None
            if result["decision"] == -1:
                winner = n
        return winner
