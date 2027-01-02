"""Experimental local adaptive execution; no remote trust or energy claim."""
from fractions import Fraction
from collections import deque
from time import perf_counter_ns
from recognition_sdk.rkl import compile_rkl
from sdk.rkl_execution_router import select_device
from sdk.rkl_passport import verify_passport

class AdaptiveExecution:
    def __init__(self, source, receipt, files, devices, *, residue=False, rational=False, window=16, exploration_interval=8, curvature=False, shared=None, environment=None, guided=False, residue_guard=False):
        if not verify_passport(source, receipt, files, residue=residue, rational=rational):
            raise ValueError("passport mismatch")
        if type(window) is not int or not 2 <= window <= 1024:
            raise ValueError('invalid window')
        if type(exploration_interval) is not int or not 2 <= exploration_interval <= 1024:
            raise ValueError('invalid exploration interval')
        if type(curvature) is not bool:
            raise ValueError('invalid curvature mode')
        from sdk.rkl_execution_evidence import ExecutionLedger
        if shared is not None and (type(shared) is not ExecutionLedger or shared.passport != receipt['sha256'] or shared.environment != environment):
            raise ValueError('incompatible shared ledger')
        if type(guided) is not bool:
            raise ValueError('invalid guided mode')
        if type(residue_guard) is not bool:
            raise ValueError('invalid residue guard')
        self.residue_guard = residue_guard
        self.guided = guided
        self.shared = shared
        self.curvature = curvature
        self.window = window
        self.exploration_interval = exploration_interval
        self.program = compile_rkl(source)
        self.residue = residue
        if not isinstance(devices, (tuple, list)) or len(devices) > 128:
            raise ValueError('device list limit')
        self.devices = {}
        seen = set()
        for d in devices:
            if d.name in seen:
                raise ValueError("duplicate device")
            seen.add(d.name)
            choice = select_device(source, receipt, files, [d], residue=residue, rational=rational)
            if choice["status"] == "READY":
                self.devices[d.name] = d
        self.stats = {name: (0, 0) for name in self.devices}
        self.quarantine = set()
        self.recent = {n: deque(maxlen=window) for n in self.devices}
        self.last = {n: 0 for n in self.devices}
        self.completed = 0

    def choose(self, available=None):
        eligible = [n for n in self.devices if n not in self.quarantine and (available is None or n in available)]
        if not eligible:
            return None
        unseen = [n for n in eligible if not self.recent[n]]
        if unseen and self.guided and self.shared is not None and self.completed % self.exploration_interval != 0:
            # A locally verified route may defer, never permanently suppress, exploration.
            known = [n for n in eligible if self.recent[n]]
            hint = self.shared.recommend(eligible)
            if hint in known and self.residue_guard:
                predicted = self.shared.means().get(hint)
                observed = Fraction(sum(self.recent[hint]), len(self.recent[hint]))
                # Exact relative discrepancy; factor two is an experimental policy.
                if predicted is None or observed > 2 * predicted or predicted > 2 * observed:
                    hint = None
            if hint in known:
                return min(known, key=lambda n: (Fraction(sum(self.recent[n]), len(self.recent[n])), n))
        if unseen:
            if self.shared is not None:
                hint = self.shared.curvature_recommend(unseen) if self.curvature else self.shared.recommend(unseen)
                if hint is not None:
                    return hint
            return min(unseen, key=lambda n: (self.devices[n].cost, n))
        if self.completed % self.exploration_interval == 0:
            return min(eligible, key=lambda n: (self.last[n], n))
        means = {n: Fraction(sum(self.recent[n]), len(self.recent[n])) for n in eligible}
        if not self.curvature or len(eligible) == 1:
            return min(eligible, key=lambda n: (means[n], n))
        from applications.recognition_unified.native_curvature_learning import pair_operator
        # Dimensionless inverse-latency contrast; preserve exact rational ordering.
        scale = max(means.values()) or 1
        winner = min(eligible)
        for n in sorted(eligible):
            if n == winner:
                continue
            result = pair_operator(-means[winner]/scale, -means[n]/scale)
            if result["status"] != "PASS":
                return None
            if result["decision"] == -1:
                winner = n
        return winner

    def execute(self, record, values, runners):
        name = self.choose(runners)
        if name is None:
            return {"status": "HOLD"}
        values = tuple(values)
        if any(type(v) is not int or not -(2**31) <= v < 2**31 for v in values):
            raise ValueError("native input must be int32")
        expected = (self.program.verify(record, values)["residue"] if self.residue
                    else self.program.run(record, values).value.fractions())
        if name not in runners:
            return {"status": "HOLD", "reason": "runner missing", "device": name}
        start = perf_counter_ns()
        try:
            actual = tuple(runners[name](values))
            elapsed = perf_counter_ns() - start
            valid = (all(type(v) in (int, Fraction) for v in actual)
                     and actual == expected)
        except Exception:
            valid = False
        if not valid:
            self.quarantine.add(name)
            return {"status": "HOLD", "reason": "execution mismatch", "device": name}
        count, total = self.stats[name]
        self.stats[name] = count + 1, total + elapsed
        self.recent[name].append(elapsed)
        self.completed += 1
        self.last[name] = self.completed
        return {"status": "PASS", "device": name, "value": expected, "elapsed_ns": elapsed}
