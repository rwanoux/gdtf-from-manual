"""Channels found in most DMX charts, ready to adapt: fixture/channels.py starts from these
and changes what the manual says otherwise (ranges, names, start values).

Every builder returns a gdtf_kit.dmx.Channel. The geometry is the one that moves or emits:
the Axis for Pan / Tilt, the Beam (or the head) for light attributes, the root for
control channels. DMX values of manuals are 8 bit: v(n) = "n/1".
"""
from gdtf_kit.dmx import Channel, Function, fader, v


def continuous(name, attr, original, byte_count=1, phys=(0, 1), default="0/1", low="", high=""):
    """0-255 (or 0-65535) fader with optional named ends (spec Listing 1: Closed / Open)."""
    return fader(name, attr, byte_count, low, high, default=default, phys=phys, original=original)


def pan(geometry="Yoke", degrees=540, byte_count=2):
    half = degrees / 2
    fn = Function("Pan", "Pan", default=f"{2 ** (8 * byte_count - 1)}/{byte_count}", phys=(-half, half), original="Pan")
    return Channel(geometry, "Pan", [fn])


def tilt(geometry="Head", degrees=270, byte_count=2):
    half = degrees / 2
    fn = Function("Tilt", "Tilt", default=f"{2 ** (8 * byte_count - 1)}/{byte_count}", phys=(-half, half), original="Tilt")
    return Channel(geometry, "Tilt", [fn])


def pan_tilt_speed(geometry="Base"):
    fn = Function("P/T speed", "PositionMSpeed", original="Pan/Tilt speed",
                  sets=[("Max speed", "0/1"), ("", "1/1"), ("Min speed", "255/1")])
    return Channel(geometry, "PositionMSpeed", [fn])


def dimmer(geometry, byte_count=1, master="Grand"):
    fn = continuous("Dimmer", "Dimmer", "Dimmer", byte_count, low="Closed", high="Open")
    return Channel(geometry, "Dimmer", [fn], master=master, highlight="255/1")


def colour(letter, name, geometry, byte_count=1, default="255/1", highlight="255/1"):
    """Additive emitter channel: ColorAdd_R / G / B / W / A / UV..., linked to the Emitter
    of the same name in physical.py (Function Emitter attribute)."""
    fn = continuous(name, f"ColorAdd_{letter}", name, byte_count, default=default)
    fn.emitter = name
    return Channel(geometry, f"ColorAdd_{letter}", [fn], highlight=highlight)


def ctc(geometry, kelvin=(2700, 6500), start=0, byte_count=1):
    """Variable white / colour temperature; start > 0 keeps "No function" below (8 bit)."""
    text = f"CTC {kelvin[0]} K to {kelvin[1]} K"
    if not start:
        return Channel(geometry, "CTC", [continuous("CTC", "CTC", text, byte_count, phys=kelvin)])
    fns = [Function("No function", "NoFeature", v(0)), Function("CTC", "CTC", v(start), None, kelvin, text)]
    return Channel(geometry, "CTC", fns)


def zoom(geometry, degrees, byte_count=1):
    fn = continuous("Zoom", "Zoom", f"Zoom {degrees[0]} to {degrees[1]} degrees", byte_count, phys=degrees)
    return Channel(geometry, "Zoom", [fn])


def focus(geometry, byte_count=1):
    return Channel(geometry, "Focus1", [continuous("Focus", "Focus1", "Focus near to far", byte_count)])


# A shutter channel is a list of segments (kind, DMX start, optional Hz range or name).
# kinds: the keys of SHUTTER_ATTRS (Annex B). Hz ranges run in DMX direction, e.g.
# (0.5, 20) = slow to fast; None when the manual prints no frequency (random effects
# often): the function gets the default physical range 0-1. "effect" = a manufacturer
# strobe effect (bursts, breaks...). The first open segment is the InitialFunction.
SHUTTER_ATTRS = {"closed": "Shutter1", "open": "Shutter1", "strobe": "Shutter1Strobe",
                 "pulse": "Shutter1StrobePulse", "pulse_open": "Shutter1StrobePulseOpen",
                 "pulse_close": "Shutter1StrobePulseClose", "random": "Shutter1StrobeRandom",
                 "random_pulse": "Shutter1StrobeRandomPulse",
                 "random_pulse_open": "Shutter1StrobeRandomPulseOpen",
                 "random_pulse_close": "Shutter1StrobeRandomPulseClose", "effect": "Shutter1StrobeEffect"}


def _shutter_function(kind, start, hz, counters):
    counters[kind] = counters.get(kind, 0) + 1
    label = kind.replace("_", " ").capitalize()
    name = label if counters[kind] == 1 else f"{label} {counters[kind]}"
    if kind in ("closed", "open"):
        state = 0 if kind == "closed" else 1
        return Function(name, "Shutter1", v(start), v(start), (state, state), f"Shutter {kind}")
    text = f"{label} {hz[0]} to {hz[1]} Hz" if hz else label
    return Function(name, SHUTTER_ATTRS[kind], v(start), None, hz or (0, 1), text)


def shutter(geometry, segments=(("closed", 0, None), ("open", 8, None), ("strobe", 16, (0.5, 20)),
                                ("open", 248, None))):
    counters = {}
    fns = [_shutter_function(kind, start, hz, counters) for kind, start, hz in segments]
    opened = next((fn for fn in fns if fn.attr == "Shutter1" and fn.phys == (1, 1)), None)
    return Channel(geometry, "Shutter1", fns, snap="Yes", initial=opened and opened.name,
                   highlight=opened and opened.dmx_from)


def strobe_rate(geometry, hz=(0.5, 25), byte_count=1):
    fn = continuous("Strobe rate", "StrobeRate", f"Strobe rate {hz[0]} to {hz[1]} Hz", byte_count, phys=hz)
    return Channel(geometry, "StrobeRate", [fn])


def strobe_duration(geometry, seconds=(0.0, 0.65), byte_count=1):
    fn = continuous("Strobe duration", "StrobeDuration", f"Flash duration {seconds[0]} to {seconds[1]} s",
                    byte_count, phys=seconds)
    return Channel(geometry, "StrobeDuration", [fn])


def control(geometry, functions):
    """Settings channel (Control1): functions = [(name, attribute, DMX start)], the first
    one starting at 0 is usually "No function" (NoFeature)."""
    fns = [Function(name, attr, v(start)) for name, attr, start in functions]
    return Channel(geometry, "Control1", fns, snap="Yes")
