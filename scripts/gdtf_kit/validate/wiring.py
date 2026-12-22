"""WiringObject checks: attributes GDTF Builder reads as mandatory, connector types of
Annex D, pin patches."""
import json
from functools import lru_cache
from pathlib import Path

CONNECTOR_TYPES_FILE = Path(__file__).parent.parent / "data" / "connector_types.json"
# Read as mandatory by GDTF Builder (gdtf-share.com), checked 2026-12-20: a missing one
# raises "Mandatory XML attribute missing" when the file is opened.
WIRING_REQUIRED = ("ConnectorType", "ComponentType", "SignalType", "PinCount", "SignalLayer",
                   "Orientation", "WireGroup")
WIRING_REQUIRED_BY_TYPE = {
    "Fuse": ("FuseCurrent", "FuseRating"),
    "Consumer": ("ElectricalPayLoad", "VoltageRangeMax", "VoltageRangeMin",
                 "FrequencyRangeMax", "FrequencyRangeMin", "CosPhi"),
    "PowerSource": ("MaxPayLoad", "Voltage"),
}


@lru_cache(maxsize=1)
def connector_types():
    return set(json.loads(CONNECTOR_TYPES_FILE.read_text(encoding="utf-8")))


def check_wiring_attributes(report, fixture):
    for wiring in fixture.iter("WiringObject"):
        name = wiring.get("Name")
        required = WIRING_REQUIRED + WIRING_REQUIRED_BY_TYPE.get(wiring.get("ComponentType"), ())
        missing = [attr for attr in required if wiring.get(attr) is None]
        report.check(not missing, f"WiringObject {name} misses {missing} (GDTF Builder mandatory)")
        connector = wiring.get("ConnectorType")
        if wiring.get("ComponentType") != "Fuse" and connector is not None:
            report.warn(connector in connector_types(),
                        f"WiringObject {name}: ConnectorType '{connector}' is not in Annex D")


def check_pin_patches(report, fixture):
    wiring = {w.get("Name"): w for w in fixture.iter("WiringObject")}
    for parent in wiring.values():
        for patch in parent.findall("PinPatch"):
            target = wiring.get(patch.get("ToWiringObject"))
            report.check(target is not None, f"PinPatch target {patch.get('ToWiringObject')}")
            if target is None:
                continue
            report.check(int(patch.get("FromPin")) <= int(parent.get("PinCount", 0)),
                         f"FromPin {patch.get('FromPin')} of {parent.get('Name')}")
            report.check(int(patch.get("ToPin")) <= int(target.get("PinCount", 0)),
                         f"ToPin {patch.get('ToPin')} of {target.get('Name')}")
