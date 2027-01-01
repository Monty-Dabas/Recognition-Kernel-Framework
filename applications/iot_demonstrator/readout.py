"""One-channel lab demonstrator using the existing public RKF prepared API."""
import argparse
from dataclasses import dataclass, asdict
from html import escape
from itertools import islice
import json
from pathlib import Path
import re

from applications.recognition_unified.representation import Axis, Schema, View, compile_prepared

HISTORY_WIDTH = 8
UNIT = "ADC count"
FRAME = re.compile(r"RKF1,([0-9]{1,10}),([0-9]{1,4})")
DEMO_FRAMES = (
    "RKF1,0,300", "RKF1,1,320", "RKF1,2,650", "RKF1,3,900",
    "RKF1,3,900", "RKF1,5,1200", "RKF1,4,1110", "RKF1,5,1200",
    "RKF1,6,1700", "RKF1,7,1400", "RKF1,8,1300", "RKF1,9,1550",
)


def compile_instrument():
    """A declared 8-sample shift register, latest and adjacent difference only."""
    n = HISTORY_WIDTH
    source = Schema("adc-input/1", (Axis("code", UNIT),))
    state = Schema("adc-history/1", tuple(Axis(f"slot{i}", UNIT) for i in range(n)))
    output = Schema("adc-display/1", (Axis("latest", UNIT), Axis("difference", UNIT)))
    injection = View(source, state, tuple((int(i == n - 1),) for i in range(n)))
    shift = View(state, state, tuple(tuple(int(j == i + 1) for j in range(n))
                                     for i in range(n)))
    task = View(state, output, (tuple(int(i == n - 1) for i in range(n)),
                                tuple(int(i == n - 1) - int(i == n - 2)
                                      for i in range(n))))
    return compile_prepared(injection, task, {"tick": shift})


@dataclass(frozen=True)
class Reading:
    sequence: int | None
    status: str
    reason: str
    latest: int | None = None
    difference: int | None = None


class Instrument:
    """Session-local readout. Record framing is not identity or authentication."""
    def __init__(self):
        self.kernel = compile_instrument()
        self._state = None
        self._next = None

    def feed(self, line):
        # A bounded ASCII grammar; no implicit numeric conversion or guesses.
        if not isinstance(line, str) or len(line) > 64:
            return Reading(None, "REFUSED", "malformed_frame")
        match = FRAME.fullmatch(line.rstrip("\r\n"))
        if match is None:
            return Reading(None, "REFUSED", "malformed_frame")
        seq, code = map(int, match.groups())
        if seq > 0xFFFFFFFF or not 0 <= code <= 4095:
            return Reading(seq, "REFUSED", "outside_declared_range")
        if self._next is not None:
            if seq < self._next:
                return Reading(seq, "REFUSED", "old_or_duplicate_sequence")
            if seq > self._next:
                return Reading(seq, "HOLD", "missing_sequence")
        warm = self._state is None
        candidate = (self.kernel.prepare((code,)) if warm else
                     self.kernel.step(self._state, "tick", (code,)))
        if warm:
            result = Reading(seq, "HOLD", "needs_second_sample")
        else:
            raw = self.kernel.read(candidate).fractions()
            if len(raw) != 2 or any(v.denominator != 1 for v in raw):
                raise RuntimeError("unexpected kernel output")
            result = Reading(seq, "EXACT", "declared_readout", *(int(v) for v in raw))
        self._state, self._next = candidate, seq + 1
        return result


def serial_lines(port, timeout):
    """Optional operator-selected USB receive-only path; no transmitted commands."""
    try:
        import serial  # optional pyserial, only for physical serial acquisition
    except ImportError as exc:
        raise SystemExit("USB mode needs pyserial: python -m pip install pyserial") from exc
    with serial.Serial(port=port, baudrate=115200, timeout=timeout) as device:
        while True:
            raw = device.read_until(b"\n", size=65)
            if not raw:
                break
            # An overlong or timed-out partial frame ends this acquisition.
            # Never reinterpret an unread suffix or drain an unbounded byte stream.
            if not raw.endswith(b"\n"):
                yield ""
                break
            try:
                yield raw.decode("ascii")
            except UnicodeDecodeError:
                yield ""


def write_panel(path, source, model, records):
    """Static, self-contained report: no internet, device control, or scripts."""
    exact = [r for r in records if r.status == "EXACT"]
    recent = exact[-1] if exact else None
    # A compact bar sequence, not a calibrated time-axis or physical voltage.
    bars = "".join(
        f'<div class="point" title="Sequence {r.sequence}: {r.latest} ADC counts">'
        f'<div class="bar" style="height:{r.latest / 4095 * 100:.2f}%"></div>'
        f'<span>{r.sequence}</span></div>' for r in exact[-32:]
    )
    rows = "".join(
        f'<tr><td>{r.sequence if r.sequence is not None else "—"}</td>'
        f'<td><span class="{r.status.lower()}">{r.status}</span></td>'
        f'<td>{r.latest if r.latest is not None else "—"}</td>'
        f'<td>{format(r.difference, "+d") if r.difference is not None else "—"}</td>'
        f'<td>{escape(r.reason.replace("_", " "))}</td></tr>' for r in records
    )
    page = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Recognition Kernel | IoT Edge Instrument</title>
<style>
:root{{color-scheme:dark; font:16px/1.55 system-ui,sans-serif;background:#0b1421;color:#e4edf6}}
body{{max-width:1040px;margin:0 auto;padding:36px 24px}}
h1{{font-size:clamp(26px,5vw,42px);margin:0;letter-spacing:-.045em}} h2{{font-size:18px;margin:0 0 12px}}
p{{color:#a2b4c7;margin:8px 0}} .source{{color:#fbbf77;font-weight:600}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:24px 0}}
.card,section{{background:#121f30;border:1px solid #293b50;border-radius:14px;padding:20px}}
.kpi{{font-size:36px;font-weight:700;line-height:1.2;letter-spacing:-.04em}}
small{{color:#a2b4c7}} section{{margin:16px 0}} .trace{{display:flex;gap:7px;height:160px;overflow:auto;align-items:stretch}}
.point{{display:flex;flex:1;min-width:14px;flex-direction:column;justify-content:end;text-align:center;font-size:10px;color:#a2b4c7}}
.bar{{background:linear-gradient(#7ce4d3,#277b91);border-radius:3px 3px 0 0;margin-bottom:6px;min-height:2px}}
table{{width:100%;border-collapse:collapse;font-size:13px}} td,th{{text-align:left;padding:9px;border-bottom:1px solid #293b50}} th{{color:#a2b4c7}}
.exact{{color:#7ce4d3}} .hold{{color:#fbbf77}} .refused{{color:#fda4af}} .scroll{{overflow:auto}}
</style><main><header><p>CELEXTRIX · RECOGNITION KERNEL FRAMEWORK</p><h1>IoT Edge Instrument</h1>
<p class="source">{escape(source)}</p><p>Read-only, one-channel laboratory demonstrator · uncalibrated ADC codes</p></header>
<div class="grid"><div class="card"><small>Retained / reachable rank</small><div class="kpi">{model.rank} / {model.reachable_rank}</div><small>Declared observation task</small></div>
<div class="card"><small>Last exact code</small><div class="kpi">{recent.latest if recent else "—"}</div><small>ADC counts</small></div>
<div class="card"><small>Adjacent change</small><div class="kpi">{format(recent.difference, "+d") if recent else "—"}</div><small>ADC counts, not a derivative</small></div>
<div class="card"><small>Exact readouts / frames</small><div class="kpi">{len(exact)} / {len(records)}</div><small>Not a hardware accuracy score</small></div></div>
<section><h2>Admitted readings</h2><p>Last 32 exact outputs · full scale 4095 counts · sequence labels</p>
<div class="trace">{bars or "<p>No exact observations.</p>"}</div></section>
<section><h2>Frame-by-frame outcomes</h2><div class="scroll"><table><thead><tr><th>Sequence</th><th>Status</th><th>Latest</th><th>Change</th><th>Reason</th></tr></thead>
<tbody>{rows}</tbody></table></div></section>
<p>EXACT means algebraic task readout on supplied records, not authenticated or calibrated physical truth.
Missing and refused frames produce no numeric result. No actuation, network protocol or new certification.</p></main></html>"""
    with Path(path).open("x", encoding="utf-8") as file:
        file.write(page)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true", help="deterministic synthetic frames")
    mode.add_argument("--input", type=Path, help="recorded frame text, provenance unverified")
    mode.add_argument("--serial", help="explicit USB serial port (optional pyserial)")
    parser.add_argument("--limit", type=int, default=60, help="maximum frames, 1..1000")
    parser.add_argument("--timeout", type=float, default=3.0, help="USB read timeout seconds")
    parser.add_argument("--html", type=Path, help="optional local report path")
    args = parser.parse_args(argv)
    if not 1 <= args.limit <= 1000 or not 0 < args.timeout <= 60:
        parser.error("limit 1..1000 and timeout >0..60 required")
    if args.html and args.html.exists():
        parser.error("HTML output path already exists; choose a new filename")
    instrument = Instrument()
    records = []
    def consume(lines):
        for line in islice(lines, args.limit):
            result = instrument.feed(line)
            records.append(result)
            print(json.dumps(asdict(result)), flush=True)
    if args.demo:
        source = "SYNTHETIC demonstration — no physical device data"
        consume(DEMO_FRAMES)
    elif args.input:
        source = "Supplied frame file — provenance unverified"
        with args.input.open(encoding="ascii", errors="replace") as file:
            consume(file)
    else:
        source = "USB serial acquisition — device identity and calibration unverified"
        lines = serial_lines(args.serial, args.timeout)
        try:
            consume(lines)
        finally:
            lines.close()
    if args.html:
        # Never overwrite a supplied frame file or any preexisting path.
        try:
            write_panel(args.html, source, instrument.kernel, records)
        except FileExistsError:
            parser.error("HTML output path already exists; choose a new filename")
    print(json.dumps({"source": source, "reachable_rank": instrument.kernel.reachable_rank,
                      "retained_rank": instrument.kernel.rank, "frames": len(records),
                      "exact_readouts": sum(r.status == "EXACT" for r in records)}), flush=True)


if __name__ == "__main__":
    main()
