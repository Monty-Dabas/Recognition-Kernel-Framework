"""New illustrative public port declarations; not exported private models.

Each task is exact rational arithmetic over a declared source. A domain name
is a routing label, not a scientific, operational or security claim.
"""
from types import MappingProxyType
from applications.recognition_unified.representation import Axis, Schema, View
from .ports import ObservationPort


def _port(name, coordinates, task, channels):
    source = Schema(name + "/source-v1", tuple(Axis(*axis) for axis in coordinates))

    def view(label, rows):
        axes, matrix = zip(*rows, strict=True)
        return View(source, Schema(name + "/" + label, tuple(Axis(*axis) for axis in axes)),
                    tuple(matrix))

    return ObservationPort(name, view("task-v1", task),
                           tuple((key, view(key, rows)) for key, rows in channels))


def _row(label, unit, *weights):
    return ((label, unit), weights)


def _paired(name, unit, first, second, target_name):
    # The declared difference is a signed observation, not a domain law.
    a, b = _row(first, unit, 1, 0), _row(second, unit, 0, 1)
    d = _row(target_name, unit, -1, 1)
    return _port(name, ((first, unit), (second, unit)), (b, d),
                 (("reference", (a,)), ("observation", (b,)), ("difference", (d,))))


PORTS = MappingProxyType({port.name: port for port in (
    _paired("iot-edge", "mK", "previous_reading", "latest_reading", "adjacent_change"),
    _port("energy-accounting", (("supplied", "Wh"), ("load", "Wh"), ("stored", "Wh")),
          (_row("unaccounted", "Wh", 1, -1, -1), _row("load_plus_stored", "Wh", 0, 1, 1)),
          (("supply", (_row("supplied", "Wh", 1, 0, 0),)),
           ("combined", (_row("load_plus_stored", "Wh", 0, 1, 1),)),
           ("components", (_row("load", "Wh", 0, 1, 0), _row("stored", "Wh", 0, 0, 1))))),
    _paired("earth-environment", "ug/m3", "reference", "station", "station_offset"),
    _port("water-agriculture", (("delivered", "L"), ("used", "L"), ("returned", "L")),
          (_row("unaccounted_volume", "L", 1, -1, -1), _row("used", "L", 0, 1, 0)),
          (("inlet", (_row("delivered", "L", 1, 0, 0),)),
           ("outlets", (_row("used", "L", 0, 1, 0), _row("returned", "L", 0, 0, 1))),
           ("total_out", (_row("total_out", "L", 0, 1, 1),)))),
    _paired("biotech-assay", "arb_signal", "blank", "sample", "blank_corrected"),
    _paired("material-response", "um", "unloaded", "loaded", "signed_displacement"),
    _port("robotics-observation", (("reference_x", "mm"), ("reference_y", "mm"),
                                  ("measured_x", "mm"), ("measured_y", "mm")),
          (_row("offset_x", "mm", -1, 0, 1, 0), _row("offset_y", "mm", 0, -1, 0, 1)),
          (("reference", (_row("reference_x", "mm", 1, 0, 0, 0),
                          _row("reference_y", "mm", 0, 1, 0, 0))),
           ("observation", (_row("measured_x", "mm", 0, 0, 1, 0),
                            _row("measured_y", "mm", 0, 0, 0, 1))))),
    _port("assurance-accounting", (("submitted", "count"), ("admitted", "count"),
                                   ("held", "count"), ("rejected", "count")),
          (_row("unclassified", "count", 1, -1, -1, -1), _row("held", "count", 0, 0, 1, 0)),
          (("submitted", (_row("submitted", "count", 1, 0, 0, 0),)),
           ("classified", (_row("admitted", "count", 0, 1, 0, 0),
                            _row("held", "count", 0, 0, 1, 0),
                            _row("rejected", "count", 0, 0, 0, 1))),
           ("classified_total", (_row("classified_total", "count", 0, 1, 1, 1),)))),
    _paired("civilian-instrument", "mV", "calibration_reference", "instrument_reading",
            "calibration_offset"),
)})
