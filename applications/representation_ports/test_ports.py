"""Synthetic contract controls; no private data or predecessor replay required."""
import unittest
from fractions import Fraction as Q
from itertools import combinations
from unittest.mock import patch

from applications.recognition_unified.representation import Axis, Schema, View
from . import PORTS, ObservationPort, OrderedSamplePort, Reading


# Independently entered fixture observations and expected direct arithmetic.
# For each port, list the minimally sufficient named channel combinations.
CASES = {
    "iot-edge": ({"reference": (7,), "observation": (10,), "difference": (3,)},
                 (10, 3), (("reference", "observation"), ("reference", "difference"),
                            ("observation", "difference"))),
    "energy-accounting": ({"supply": (20,), "combined": (17,), "components": (13, 4)},
                          (3, 17), (("supply", "combined"), ("supply", "components"))),
    "earth-environment": ({"reference": (11,), "observation": (9,), "difference": (-2,)},
                          (9, -2), (("reference", "observation"), ("reference", "difference"),
                                    ("observation", "difference"))),
    "water-agriculture": ({"inlet": (30,), "outlets": (15, 12), "total_out": (27,)},
                          (3, 15), (("inlet", "outlets"),)),
    "biotech-assay": ({"reference": ("1/4",), "observation": ("3/2",), "difference": ("5/4",)},
                      (Q(3, 2), Q(5, 4)), (("reference", "observation"),
                                          ("reference", "difference"), ("observation", "difference"))),
    "material-response": ({"reference": (5,), "observation": (2,), "difference": (-3,)},
                          (2, -3), (("reference", "observation"), ("reference", "difference"),
                                    ("observation", "difference"))),
    "robotics-observation": ({"reference": (2, 3), "observation": (7, 1)}, (5, -2),
                             (("reference", "observation"),)),
    "assurance-accounting": ({"submitted": (16,), "classified": (8, 3, 4), "classified_total": (15,)},
                             (1, 3), (("submitted", "classified"),)),
    "civilian-instrument": ({"reference": (12,), "observation": (11,), "difference": (-1,)},
                            (11, -1), (("reference", "observation"), ("reference", "difference"),
                                      ("observation", "difference"))),
}


def reading(port, name, values, record="synthetic-record"):
    return Reading(name, record, tuple(a.unit for a in dict(port.channels)[name].target.axes), values)


def request(port, *items):
    return port.read("synthetic-record", tuple(items))


class PortControls(unittest.TestCase):
    def test_all_channel_subsets(self):
        self.assertEqual(set(PORTS), set(CASES))
        count = exact = holds = 0
        for name, (values, expected, sufficient) in CASES.items():
            port = PORTS[name]
            for n in range(len(values) + 1):
                for subset in combinations(values, n):
                    with self.subTest(port=name, subset=subset):
                        outcome = request(port, *(reading(port, key, values[key]) for key in subset))
                        sufficient_here = any(set(s) <= set(subset) for s in sufficient)
                        count += 1
                        if sufficient_here:
                            self.assertEqual((outcome.status, outcome.values), ("EXACT", expected))
                            exact += 1
                        else:
                            self.assertEqual((outcome.status, outcome.values), ("HOLD", ()))
                            holds += 1
        self.assertEqual((count, exact, holds), (68, 28, 40))

    def test_redundancy_inconsistency(self):
        p = PORTS["iot-edge"]
        result = request(p, reading(p, "reference", (7,)), reading(p, "observation", (10,)),
                         reading(p, "difference", (2,)))
        self.assertEqual((result.status, result.reason, result.values),
                         ("REFUSED", "INCONSISTENT_OBSERVATIONS", ()))
        # Even a task-blind subset must not conceal inconsistent data.
        p = PORTS["energy-accounting"]
        result = request(p, reading(p, "combined", (16,)), reading(p, "components", (13, 4)))
        self.assertEqual((result.status, result.reason, result.values),
                         ("REFUSED", "INCONSISTENT_OBSERVATIONS", ()))

    def test_malformed_and_mixed_records(self):
        p = PORTS["iot-edge"]
        a = reading(p, "reference", (7,))
        cases = (
            (a, reading(p, "observation", (10,), "other-record")),
            (a, a),
            (Reading("unregistered", "synthetic-record", ("mK",), (10,)),),
            (Reading("observation", "synthetic-record", ("K",), (10,)),),
            (reading(p, "observation", (10, 11)),),
            (reading(p, "observation", (10.0,)),),
            (reading(p, "observation", (True,)),),
            (reading(p, "observation", (None,)),),
            (reading(p, "observation", ("1/0",)),),
            (reading(p, "observation", ("not-a-number",)),),
            (Reading([], "synthetic-record", ("mK",), (10,)),),
        )
        for items in cases:
            with self.subTest(items=items):
                result = request(p, *items)
                self.assertEqual((result.status, result.values), ("REFUSED", ()))
        self.assertEqual(p.read("", ()).status, "REFUSED")
        self.assertEqual(p.read("synthetic-record", []).status, "REFUSED")

    def test_declaration_guards(self):
        p = PORTS["iot-edge"]
        q = PORTS["earth-environment"]
        with self.assertRaises(ValueError):
            ObservationPort("unreachable", p.target, (p.channels[0],))
        with self.assertRaises(ValueError):
            ObservationPort("mixed", p.target, (q.channels[0],))
        with self.assertRaises(ValueError):
            ObservationPort("duplicate", p.target, (p.channels[0], p.channels[0]))
        incompatible = Schema("new-unit", (Axis("a", "K"),))
        with self.assertRaises(ValueError):
            View(p.target.source, incompatible, ((1, 0),))

    def test_no_unexpected_engine_failure_promotion(self):
        p = PORTS["iot-edge"]
        with patch("applications.representation_ports.ports.transfer",
                   side_effect=ValueError("unexpected engine failure")):
            with self.assertRaises(ValueError):
                request(p, reading(p, "reference", (7,)), reading(p, "observation", (10,)))

    def test_stream_controls(self):
        p = OrderedSamplePort(stream="synthetic", unit="mK", start=5)

        def push(seq, value, stream="synthetic", unit="mK"):
            return p.push(stream=stream, sequence=seq, unit=unit, value=value)

        self.assertEqual(p.retained_rank, 2)
        self.assertEqual((push(7, 99).status, p.next_sequence), ("HOLD", 5))
        self.assertEqual((push(5, 7).reason, p.next_sequence), ("WARMUP", 6))
        for r in (push(5, 7), push(6, 10.0), push(6, "1/0"),
                  push(6, 10, unit="K"), push(6, 10, stream="other")):
            self.assertEqual((r.status, r.values, p.next_sequence), ("REFUSED", (), 6))
        self.assertEqual((push(8, 99).reason, p.next_sequence), ("MISSING_SEQUENCE", 6))
        self.assertEqual(push(6, 10).values, (10, 3))
        self.assertEqual(push(7, "9/2").values, (Q(9, 2), Q(-11, 2)))
        self.assertEqual(push(8, 4).values, (4, Q(-1, 2)))
        self.assertEqual(p.next_sequence, 9)

    def test_stream_against_direct_readout(self):
        samples = tuple(Q((i*i + 3*i) % 17 - 8, i % 5 + 1) for i in range(64))
        for unit in ("mK", "Wh", "arb_signal"):
            p = OrderedSamplePort(stream=unit, unit=unit)
            for i, x in enumerate(samples):
                result = p.push(stream=unit, sequence=i, unit=unit, value=x)
                if i:
                    self.assertEqual((result.status, result.values), ("EXACT", (x, x-samples[i-1])))
                else:
                    self.assertEqual((result.status, result.values), ("HOLD", ()))
            self.assertEqual(p.next_sequence, len(samples))


if __name__ == "__main__":
    unittest.main()
