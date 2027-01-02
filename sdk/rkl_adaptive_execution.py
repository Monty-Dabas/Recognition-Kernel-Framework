"""Experimental local adaptive execution; no remote trust or energy claim."""
from fractions import Fraction
from time import perf_counter_ns
from recognition_sdk.rkl import compile_rkl
from sdk.rkl_execution_router import select_device
from sdk.rkl_passport import verify_passport

class AdaptiveExecution:
    def __init__(self, source, receipt, files, devices, *, residue=False, rational=False):
        if not verify_passport(source, receipt, files, residue=residue, rational=rational):
            raise ValueError("passport mismatch")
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

    def choose(self, available=None):
        eligible = [n for n in self.devices if n not in self.quarantine and (available is None or n in available)]
        if not eligible:
            return None
        # Explore each compatible device once, then minimize observed mean.
        return min(eligible, key=lambda n: (self.stats[n][0] != 0,
                   Fraction(self.stats[n][1], self.stats[n][0]) if self.stats[n][0] else self.devices[n].cost, n))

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
        return {"status": "PASS", "device": name, "value": expected, "elapsed_ns": elapsed}
