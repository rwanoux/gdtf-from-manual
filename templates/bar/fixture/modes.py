"""DMX modes, transcribed from the manual's DMX chart (TODO pages).

Whole-bar channels sit on "Body"; per-pixel channels on the referenced Beam "Pixel" with
offsets 1..PIXEL_CHANNELS: the GeometryReference Breaks (geometry.py) move each pixel to
its address. GDTF gives each reference ONE offset per DMX break: two pixel modes whose
pixels start at different addresses need a second top-level Beam and its own references.
"""
from fixture.geometry import PIXEL_CHANNELS
from fixture.layout import PIXEL_COUNT
from gdtf_kit import channel_kit as k
from gdtf_kit.dmx import Mode, rows

RGBW = (("R", "Red"), ("G", "Green"), ("B", "Blue"), ("W", "White"))


def colours_on(geometry, default="255/1"):
    return [k.colour(letter, name, geometry, default=default, highlight=None if geometry == "Pixel" else "255/1")
            for letter, name in RGBW]


def numbered(channels):
    return [(str(i + 1), channel) for i, channel in enumerate(channels)]


MODES = [
    Mode("6ch", "Dimmer, RGBW, strobe for the whole bar",
         rows(*numbered([k.dimmer("Body"), *colours_on("Body"), k.shutter("Body")])), geometry="Body"),
    Mode(f"{PIXEL_COUNT * PIXEL_CHANNELS}ch", f"RGBW per pixel ({PIXEL_COUNT} pixels)",
         rows(*numbered(colours_on("Pixel", default="0/1"))), geometry="Body"),
]
