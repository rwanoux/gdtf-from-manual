"""The four DMX modes of the manual (pp. 27-46).

Offset = GDTF array, most significant byte first ("1,3" = coarse 1, fine 3).
Per-LED channels sit on the referenced geometry "Pixel" with offsets 1-4: the
GeometryReference Breaks (geometry.py) move them to their final address.
Macros: one per setting of the Functions channel (manual: "the selected function starts
after 5 seconds"): hold 6 s, then back to "No function".
"""
from fixture import channels as ch
from gdtf_kit.dmx import Mode, control_macros, rows


def mode_21ch():
    return [("1,3", ch.pan()), ("2,4", ch.tilt()), ("5", ch.pan_tilt_speed()),
            ("6", ch.dimmer(1)), ("7", ch.shutter()),
            ("8", ch.colour("R", "Red", 1)), ("9", ch.colour("G", "Green", 1)),
            ("10", ch.colour("B", "Blue", 1)), ("11", ch.colour("W", "White", 1)),
            ("12", ch.ctc()), ("13", ch.colour_macros()), ("14", ch.static_pixels()),
            ("15", ch.dynamic_programs()), ("16", ch.program_speed()), ("17", ch.program_fade()),
            ("18", ch.background_dimmer(1)), ("19", ch.background_colour()),
            ("20", ch.zoom()), ("21", ch.functions())]


def mode_28ch():
    return [("1,3", ch.pan()), ("2,4", ch.tilt()), ("5", ch.pan_tilt_speed()),
            ("6,7", ch.dimmer(2)), ("8", ch.shutter()),
            ("9,10", ch.colour("R", "Red", 2)), ("11,12", ch.colour("G", "Green", 2)),
            ("13,14", ch.colour("B", "Blue", 2)), ("15,16", ch.colour("W", "White", 2)),
            ("17", ch.ctc()), ("18", ch.colour_macros()), ("19", ch.static_pixels()),
            ("20", ch.dynamic_programs()), ("21", ch.program_speed()), ("22", ch.program_fade()),
            ("23,24", ch.background_dimmer(2)), ("25", ch.background_colour()),
            ("26,27", ch.zoom()), ("28", ch.functions())]


def mode_15ch_base():
    return [("1,3", ch.pan()), ("2,4", ch.tilt()), ("5", ch.pan_tilt_speed()),
            ("6,7", ch.dimmer(2)), ("8", ch.shutter()),
            ("9", ch.colour("R", "Red", 1)), ("10", ch.colour("G", "Green", 1)),
            ("11", ch.colour("B", "Blue", 1)), ("12", ch.colour("W", "White", 1)),
            ("13,14", ch.zoom()), ("15", ch.functions())]


def with_pixels(pairs, pixel_break):
    """Control channels on break 1, then RGBW per LED (offsets 1-4) on pixel_break."""
    pixels = [(str(i + 1), channel) for i, channel in enumerate(ch.pixel_colours())]
    return rows(*pairs) + rows(*pixels, dmx_break=pixel_break)


def mode(name, description, mode_rows):
    control = next(row.channel for row in mode_rows if row.channel.attr == "Control1")
    return Mode(name, description, mode_rows, macros=control_macros(control, hold_s=6, release_s=1))


MODES = [
    mode("21ch", "21 channels", rows(*mode_21ch())),
    mode("28ch", "28 channels: 16 bit dimmer, RGBW, background dimmer and zoom", rows(*mode_28ch())),
    mode("63ch", "63 channels: 15 control channels + RGBW per LED (channels 16-63)",
         with_pixels(mode_15ch_base(), 1)),
    mode("15ch + 48ch Art-Net", "DMX + Art-Net: 15 control channels on break 1 (DMX), "
         "RGBW per LED on break 2 (48 channels, Art-Net universe)", with_pixels(mode_15ch_base(), 2)),
]
