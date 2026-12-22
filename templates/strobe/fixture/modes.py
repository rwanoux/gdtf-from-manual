"""DMX modes, transcribed from the manual's DMX chart (TODO pages).

One mode = rows of (offset, channel). A strobe chart usually has intensity, flash
duration and flash rate; effects channels (ramps, random) become Shutter1StrobeRandom /
StrobeModeEffect functions (Annex B "Strobe" attributes).
"""
from gdtf_kit import channel_kit as k
from gdtf_kit.dmx import Mode, rows

RATE_HZ = (0.5, 25)           # TODO manual: flash rate range
DURATION_S = (0.0, 0.65)      # TODO manual: flash duration range


def standard():
    return [("1", k.dimmer("Beam")), ("2", k.strobe_duration("Beam", DURATION_S)),
            ("3", k.strobe_rate("Beam", RATE_HZ))]


MODES = [Mode("3ch", "Intensity, flash duration, flash rate", rows(*standard()), geometry="Bracket")]
