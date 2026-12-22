"""DMX modes, transcribed from the manual's DMX chart (TODO pages).

One mode = rows of (offset, channel); offset "1,2" = coarse on 1, fine on 2. Channels
come from gdtf_kit.channel_kit: adapt each one to the chart. Drop the Zoom channel when
the zoom is manual (its range then goes into NOTES.md).
"""
from fixture import colours
from gdtf_kit import channel_kit as k
from gdtf_kit.dmx import Mode, rows

ZOOM_DEG = (15, 50)          # TODO manual: motorised zoom range (beam angle)


def standard():
    return [("1,2", k.dimmer("Beam", 2)), ("3", k.ctc("Beam", colours.CCT_RANGE)),
            ("4", k.zoom("Beam", ZOOM_DEG)), ("5", k.shutter("Beam"))]


MODES = [
    Mode("Standard", "16 bit dimmer, CTC, zoom, strobe", rows(*standard()), geometry="Bracket"),
    Mode("1ch", "Dimmer", rows(("1", k.dimmer("Beam"))), geometry="Bracket"),
]
