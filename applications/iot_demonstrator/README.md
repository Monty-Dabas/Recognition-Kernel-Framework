# Recognition Kernel IoT Edge Instrument

**Monty · Celextrix · Public application demonstrator**

A concrete, read-only instrument reference design: a physical analog input can
be sampled by a low-voltage microcontroller and processed by the existing
Recognition Kernel on a USB-connected host. The demonstration works offline
with synthetic frames today. The hardware firmware and wiring are supplied as
a reference design; **no physical assembly, flashing, calibration, network
deployment or measured hardware performance is asserted**.

```mermaid
flowchart LR
    A["Physical input<br/>10 kΩ potentiometer"] --> B["ESP32-DevKitC V4<br/>12-bit raw ADC"]
    B -->|USB serial frames| C["Host frame admission<br/>sequence + range"]
    S["Synthetic replay<br/>no hardware required"] --> C
    C -->|admitted records| D["Existing Recognition Kernel<br/>prepared representation"]
    D --> E["Read-only instrument panel<br/>latest · adjacent change"]
    C -->|missing / invalid| F["HOLD / REFUSED<br/>no numeric output"]
```

This is an IoT **edge-acquisition reference design**, not an internet-connected
deployment. It intentionally uses the USB transport without Wi-Fi credentials,
remote services, device authentication, actuators, or control authority.

## Make the instrument visible now

From the repository root, with Python 3.12:

```bash
python3.12 -B -m applications.iot_demonstrator.readout --demo --html iot-panel.html
```

Open the generated local HTML report in a browser. The panel includes the
declared retained rank, last exact reading, signed change, and admission history.
It is explicitly marked **SYNTHETIC**. No external packages, network or hardware
are required in this mode. The demo has 12 frames: 9 exact readouts, one
warm-up HOLD, one gap HOLD, one duplicate refusal.

| Incoming frame | Expected public demo result |
| --- | --- |
| `RKF1,0,300` | HOLD — needs second sample |
| `RKF1,1,320` | EXACT — latest 320, change +20 |
| `RKF1,2,650` | EXACT — latest 650, change +330 |
| Repeated sequence | REFUSED — no numeric report |
| Future sequence with a gap | HOLD — no numeric report |

## Physical reference instrument — optional assembly

| Component | Role |
| --- | --- |
| Original ESP32-DevKitC V4 (ESP32-WROOM-32 family) | Raw ADC acquisition and USB serial |
| 10 kΩ linear potentiometer | Manually variable analog test input |
| Breadboard and three jumper leads | Low-voltage signal connections |
| USB data cable and Python-capable host | Power, transport and actual RKF execution |

Use the **original ESP32** board identified above; GPIO mappings are not
necessarily the same on an ESP32-C3/S3 or other module. With USB unplugged,
wire the potentiometer as follows:

| Potentiometer terminal | ESP32-DevKitC V4 |
| --- | --- |
| One outer terminal | 3V3 |
| Centre wiper | IO34 (ADC1_CH6, input only) |
| Other outer terminal | GND |

Power the board only via its USB connector. No 5 V to IO34, external power
supply, mains circuit or load. The board's ADC may saturate and is not
calibrated here; the displayed number is the raw 12-bit ADC count, **not volts,
temperature, a calibrated angle or other physical unit**.

1. Install the ESP32 Arduino board package using the [official installation guide](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html).
2. Review the [board pinout and power guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) and
   the [ADC API](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html).
3. Open [the firmware sketch](firmware/rkf_adc_demo/rkf_adc_demo.ino), select the
   original ESP32 board and the correct USB port, and compile/upload using your
   Arduino installation. No additional firmware libraries are required.
4. Close the Arduino Serial Monitor so the Python host can open the same port.
5. Install the optional host serial dependency and choose your actual port:

```bash
python3.12 -m pip install pyserial
python3.12 -B -m applications.iot_demonstrator.readout --serial /dev/ttyUSB0 --limit 40 --html physical-panel.html
```

On Windows the port might be `COM3`; use your actual enumerated USB port.
Turn the potentiometer slowly during the finite acquisition. The serial
stream is printed as JSON events; the panel is written at the end. A serial
timeout ends acquisition; an overlong or incomplete frame is refused and ends
the acquisition. Firmware reset/wrap requires a new host session. The host
does not send control commands; some USB-serial drivers may toggle reset
control lines during port opening.

An offline capture with one `RKF1,sequence,adc_count` line per record can also be
read with `--input capture.txt`. The report identifies a file or USB source as
unverified, not a certified hardware measurement. Choose a new report filename
each time; existing files are not overwritten.

## What the existing kernel contributes

The declared illustration uses an eight-sample shift register as its full
finite carrier. The requested task is only the current ADC code and the
difference from the preceding code (not a time derivative). The public
[prepared representation API](../recognition_unified/PREPARED_REPRESENTATION.md)
compiles the exact reachable/all-future observation state: reachable rank 8,
retained task rank 2. The host actually uses the compiled state for each
accepted frame; it does not implement a second recognition engine. The original
history is not reconstructed, and the eight-coordinate reference is an
illustrative baseline, not an optimized conventional comparator.

This is a scoped reduction in exact mathematical state coordinates, not a
measured RAM, bandwidth, energy, latency or hardware advantage. A conventional
two-sample display can also implement this particular task directly. The
technical point is that the general public kernel derives the retained state
from declared inputs, evolution and target rather than requiring a separate
hand-coded reduction.

```bash
python3.12 -B -m unittest applications.iot_demonstrator.test_readout
python3.12 -OB -m unittest applications.iot_demonstrator.test_readout
```

Seven local test methods exercise 200 deterministic synthetic inputs against a
full shift-register reference, plus malformed input, gaps, duplicate refusal,
full range, ranks and generated HTML. Firmware compilation is a separate CI
check; actual board upload and measurements are not covered by these tests.

## Disclosure boundary

This is an independently authored illustrative port built solely against the
existing public kernel API. It includes no private IoT runtime, device
credentials, private certificates, filing records, or operational data. It does
not define patent claims or claim an invention has been granted a patent.
See this repository's [Patent Notice](../../PATENT_NOTICE.md), [Public Review
Notice](../../NOTICE.md) and [governance](../../GOVERNANCE.md). Those existing
rights and permissions remain unchanged.
