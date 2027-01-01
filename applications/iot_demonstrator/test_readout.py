import contextlib
from io import StringIO
import random
import tempfile
from pathlib import Path
import unittest

from .readout import Instrument, compile_instrument, main, DEMO_FRAMES


class TestInstrument(unittest.TestCase):
    def test_rank(self):
        model = compile_instrument()
        self.assertEqual((model.reachable_rank, model.rank, model.minimum_rank), (8, 2, 2))

    def test_exact_against_full_shift_register(self):
        samples = [random.Random(i).randrange(4096) for i in range(200)]
        instrument = Instrument()
        history = [0] * 8
        for sequence, code in enumerate(samples):
            history = history[1:] + [code]
            got = instrument.feed(f"RKF1,{sequence},{code}")
            if sequence == 0:
                self.assertEqual(got.status, "HOLD")
                self.assertIsNone(got.latest)
            else:
                self.assertEqual((got.status, got.latest, got.difference),
                                 ("EXACT", history[-1], history[-1] - history[-2]))

    def test_gap_and_duplicate_do_not_mutate(self):
        instrument = Instrument()
        self.assertEqual(instrument.feed("RKF1,10,100").status, "HOLD")
        for line, status in (("RKF1,12,1200", "HOLD"), ("RKF1,10,999", "REFUSED"),
                             ("RKF1,11,9000", "REFUSED"), ("broken", "REFUSED")):
            result = instrument.feed(line)
            self.assertEqual(result.status, status)
            self.assertIsNone(result.difference)
        result = instrument.feed("RKF1,11,200")
        self.assertEqual((result.status, result.latest, result.difference), ("EXACT", 200, 100))
        result = instrument.feed("RKF1,12,150")
        self.assertEqual(result.difference, -50)

    def test_malformed_ranges(self):
        for value in (None, "RKF1,-1,0", "RKF1,1,4096", "RKF1,4294967296,42",
                      "RKF1,1,1.2", "RKF1,1,1 " * 100, "RKF1,1,NaN"):
            self.assertEqual(Instrument().feed(value).status, "REFUSED")

    def test_demo_panel(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "panel.html"
            with contextlib.redirect_stdout(StringIO()) as out:
                main(["--demo", "--html", str(path)])
            report = path.read_text()
            self.assertIn("SYNTHETIC demonstration", report)
            self.assertIn("missing sequence", report)
            self.assertIn("old or duplicate sequence", report)
            self.assertIn('"exact_readouts": 9', out.getvalue())
            self.assertEqual(len(out.getvalue().splitlines()), len(DEMO_FRAMES) + 1)

    def test_supplied_file_panel_not_implied_hardware(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "frames.txt"
            report = Path(folder) / "panel.html"
            source.write_text("RKF1,5,200\nRKF1,6,250\n")
            with contextlib.redirect_stdout(StringIO()):
                main(["--input", str(source), "--html", str(report)])
            self.assertIn("provenance unverified", report.read_text())
            self.assertEqual(source.read_text(), "RKF1,5,200\nRKF1,6,250\n")

    def test_zero_and_full_scale(self):
        instrument = Instrument()
        instrument.feed("RKF1,0,0")
        self.assertEqual(instrument.feed("RKF1,1,4095").difference, 4095)
        self.assertEqual(instrument.feed("RKF1,2,0").difference, -4095)
