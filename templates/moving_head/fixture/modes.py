"""DMX modes, transcribed from the manual's DMX chart (TODO pages).

One mode = rows of (offset, channel). Offset = GDTF array, most significant byte first:
"1,2" = coarse on 1, fine on 2. Channels come from gdtf_kit.channel_kit; adapt each one
to the chart (DMX ranges, names, physical ranges). Pixel modes: per-emitter channels on
the referenced Beam, moved to their address by the GeometryReference Breaks
(examples/infinity-iw-1240/fixture/modes.py).
"""
from gdtf_kit import channel_kit as k
from gdtf_kit.dmx import Mode, rows

PAN_DEG, TILT_DEG = 540, 270          # TODO manual: pan / tilt range
ZOOM_DEG = (10, 40)                   # TODO manual: zoom range (beam angle, degrees)


def control():
    return k.control("Base", [("No function", "NoFeature", 0), ("Lamp / LED reset", "FixtureGlobalReset", 250)])


def standard():
    return [("1,2", k.pan("Yoke", PAN_DEG)), ("3,4", k.tilt("Head", TILT_DEG)), ("5", k.pan_tilt_speed("Base")),
            ("6", k.dimmer("Beam")), ("7", k.shutter("Beam")),
            ("8", k.colour("R", "Red", "Beam")), ("9", k.colour("G", "Green", "Beam")),
            ("10", k.colour("B", "Blue", "Beam")), ("11", k.colour("W", "White", "Beam")),
            ("12", k.zoom("Beam", ZOOM_DEG)), ("13", control())]


MODES = [Mode("Standard", "13 channels", rows(*standard()))]
