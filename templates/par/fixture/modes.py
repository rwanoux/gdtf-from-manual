"""DMX modes, transcribed from the manual's DMX chart (TODO pages).

One mode = rows of (offset, channel); offset "1,2" = coarse on 1, fine on 2. Channels
come from gdtf_kit.channel_kit: adapt each one to the chart (ranges, names, start
values). The geometry of a channel is the one it acts on: "Beam" here.
"""
from gdtf_kit import channel_kit as k
from gdtf_kit.dmx import Mode, rows


def rgbw():
    return [k.colour("R", "Red", "Beam"), k.colour("G", "Green", "Beam"),
            k.colour("B", "Blue", "Beam"), k.colour("W", "White", "Beam")]


def numbered(channels, first=1):
    return [(str(first + i), channel) for i, channel in enumerate(channels)]


MODES = [
    Mode("6ch", "Dimmer, RGBW, strobe", rows(*numbered([k.dimmer("Beam"), *rgbw(), k.shutter("Beam")])),
         geometry="Bracket"),
    Mode("4ch", "RGBW", rows(*numbered(rgbw())), geometry="Bracket"),
]
