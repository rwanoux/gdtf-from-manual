"""DMX modes, transcribed from the manual's DMX chart (TODO pages).

One mode = rows of (offset, channel); offset "1,2" = coarse on 1, fine on 2. Channels
come from gdtf_kit.channel_kit: adapt each one to the chart. Motorised shutters:
Blade1A / Blade1B / Blade1Rot... (Annex B, Shapers); motorised iris: Iris; gobo wheel:
wheels.py + a Gobo1 channel.
"""
from gdtf_kit import channel_kit as k
from gdtf_kit.dmx import Mode, rows


def standard():
    fan = k.control("Body", [("Fans auto", "FanMode", 0), ("Fans silent", "FanMode", 128)])
    return [("1,2", k.dimmer("Beam", 2)), ("3", k.shutter("Beam")), ("4", fan)]


MODES = [
    Mode("Standard", "16 bit dimmer, strobe, fan mode", rows(*standard()), geometry="Bracket"),
    Mode("1ch", "Dimmer", rows(("1", k.dimmer("Beam"))), geometry="Bracket"),
]
