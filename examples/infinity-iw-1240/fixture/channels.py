"""DMX channel contents of the iW-1240, transcribed from manual 41527_MANUAL_F_V2 (pp. 27-46).

A channel = one gdtf_kit.dmx.Channel; DMX values of the manual are 8 bit: v(n) = "n/1".
"""
from fixture.wheels import COLOUR_MACRO_WHEEL
from gdtf_kit.dmx import Channel, ChannelSet, Function, fader, v


def continuous(name, attr, original, byte_count, phys=(0, 1), default="0/1", low="", high=""):
    """0-255 fader with optional named ends, like Listing 1 of the spec (closed / open)."""
    return fader(name, attr, byte_count, low, high, default=default, phys=phys, original=original)


# ------------------------------------------------------------------ tables
# (set name, DMX from, wheel slot); a crossfade between two slots has no slot of its own
COLOUR_MACROS = [("2700 K", 1, "2700 K"), ("3200 K", 3, "3200 K"), ("4200 K", 5, "4200 K"),
                 ("5600 K", 7, "5600 K"), ("8000 K", 9, "8000 K"), ("Blue", 11, "Blue"),
                 ("Blue to cyan", 12, None), ("Cyan", 49, "Cyan"), ("Cyan to green", 50, None),
                 ("Green", 87, "Green"), ("Green to yellow", 88, None), ("Yellow", 125, "Yellow"),
                 ("Yellow to red", 126, None), ("Red", 163, "Red"), ("Red to violet", 164, None),
                 ("Violet", 201, "Violet"), ("Violet to blue", 202, None), ("Blue 2", 239, "Blue")]
# Manual: channels 16-17 need channel 15 at 15-255, channel 19 needs channel 18 at 1-255
PROGRAMS_RUNNING = ("Head_Effects2", "15/1", "255/1")
BACKGROUND_ON = ("Head_Effects1Adjust1", "1/1", "255/1")


def static_pixel_sets():
    """Channel 14 (21ch): 61 patterns of 4 DMX steps from 12. GDTF Names forbid ',' -> '+'."""
    patterns = [(n,) for n in range(1, 13)]
    patterns += [(1, k) for k in range(2, 13)]
    patterns += [(1, 2, k) for k in range(4, 13)]
    patterns += [(1, 2, 3, k) for k in range(4, 13)]
    patterns += [(k, k + 1) for k in range(4, 12)] + [(4, 12)]
    patterns += [(4, 5, 6), (7, 8, 9), (10, 11, 12), (3, 4, 12), (1, 6, 7), (2, 9, 10),
                 (5, 8, 11), (6, 9, 12), (4, 7, 10), (1, 2, 3), (5, 6, 7, 8, 10, 11, 12)]
    assert len(patterns) == 61
    label = lambda p: ("LED " if len(p) == 1 else "LEDs ") + "+".join(map(str, p))  # noqa: E731
    return [(label(p), v(12 + 4 * i)) for i, p in enumerate(patterns)]


def program_sets():
    """Channel 15 (21ch): programs 1-40, 6 DMX steps from 15; 21-40 run a colour flow."""
    return [(f"Program {p}" + (" colour flow" if p > 20 else ""), v(15 + 6 * (p - 1)))
            for p in range(1, 41)]


# --------------------------------------------------------------- channels
def pan():
    fn = Function("Pan", "Pan", default="32768/2", phys=(-270, 270), original="Pan")
    return Channel("Yoke", "Pan", [fn])


def tilt():
    fn = Function("Tilt", "Tilt", default="32768/2", phys=(-135, 135), original="Tilt")
    return Channel("Head", "Tilt", [fn])


def pan_tilt_speed():
    fn = Function("P/T speed", "PositionMSpeed", original="Pan/Tilt speed",
                  sets=[("Max speed", "0/1"), ("", "1/1"), ("Min speed", "255/1")])
    return Channel("Base", "PositionMSpeed", [fn])


def dimmer(byte_count):
    fn = continuous("Dimmer", "Dimmer", "Dimmer", byte_count, low="Closed", high="Open")
    return Channel("Head", "Dimmer", [fn], master="Grand", highlight="255/1")


def shutter():
    open_ = lambda name, start: Function(name, "Shutter1", v(start), v(start), (1, 1), "Shutter open")  # noqa: E731
    fns = [Function("Closed", "Shutter1", v(0), v(0), (0, 0), "Shutter closed"),
           open_("Open", 5),
           Function("Strobe 1", "Shutter1Strobe", v(10), None, (20, 0), "Strobe effect 1 fast to slow"),
           open_("Open 2", 51),
           Function("Strobe 2", "Shutter1StrobePulseClose", v(55), None, (20, 0),
                    "Strobe effect 2 (fast on and slow off) fast to slow"),
           open_("Open 3", 96),
           Function("Strobe 3", "Shutter1StrobePulseClose", v(100), None, (20, 0),
                    "Strobe effect 3 (fast on and slow off) fast to slow"),
           open_("Open 4", 141),
           Function("Random strobe", "Shutter1StrobeRandom", v(145), None, (0, 20),
                    "Strobe effect 4 (random strobe) slow to fast"),
           open_("Open 5", 196),
           Function("Pulse strobe", "Shutter1StrobePulse", v(200), None, (20, 0),
                    "Strobe effect 5 (pulse strobe) fast to slow"),
           open_("Open 6", 240)]
    return Channel("Head", "Shutter1", fns, snap="Yes", highlight="5/1", initial="Open")


def colour(letter, name, byte_count, geometry="Head", default="255/1", highlight="255/1"):
    fn = continuous(name, f"ColorAdd_{letter}", name, byte_count, default=default)
    fn.emitter = name  # the Emitter of the same name (PhysicalDescriptions)
    return Channel(geometry, f"ColorAdd_{letter}", [fn], highlight=highlight)


def ctc():
    fns = [Function("No function", "NoFeature", v(0)),
           Function("CTC", "CTC", v(1), None, (1900, 2700), "CTC correction 1900 K to 2700 K")]
    return Channel("Head", "CTC", fns)


def colour_macro_functions(macro_attr, flow_attr, original, mode_master=None):
    """Colour macro table shared by channel 13 (colour) and 19 (background colour)."""
    def speed_range(name, start, end, text):
        return Function(name, flow_attr, v(start), original=text, mode_master=mode_master,
                        sets=[("Fast", v(start)), ("", v(start + 1)), ("Slow", v(end))])
    macro_sets = [ChannelSet(name, v(start), slot=slot) for name, start, slot in COLOUR_MACROS]
    return [Function("No function", "NoFeature", v(0), mode_master=mode_master),
            Function("Colour macros", macro_attr, v(1), original=original, sets=macro_sets,
                     wheel=COLOUR_MACRO_WHEEL, mode_master=mode_master),
            speed_range("Colour flow", 240, 247, "Colour flow fast to slow"),
            speed_range("Colour change", 248, 255, "Colour change fast to slow")]


def colour_macros():
    fns = colour_macro_functions("ColorMacro1", "ColorEffects1", "Colour macros")
    return Channel("Head", "ColorMacro1", fns, snap="Yes")


def static_pixels():
    fns = [Function("No function", "NoFeature", v(0)),
           Function("Static pixels", "Effects1", v(12), original="Static LED pixel control",
                    sets=static_pixel_sets())]
    return Channel("Head", "Effects1", fns, snap="Yes")


def dynamic_programs():
    fns = [Function("No function", "NoFeature", v(0)),
           Function("Programs", "Effects2", v(15), original="Dynamic LED control",
                    sets=program_sets())]
    return Channel("Head", "Effects2", fns, snap="Yes")


def program_speed():
    fn = Function("Program speed", "Effects2Rate", original="Dynamic LED speed slow to fast",
                  mode_master=PROGRAMS_RUNNING, sets=[("Slow", "0/1"), ("", "1/1"), ("Fast", "255/1")])
    return Channel("Head", "Effects2Rate", [fn])


def program_fade():
    fn = Function("Program fade", "Effects2Fade", original="Dynamic LED fade time slow to fast",
                  mode_master=PROGRAMS_RUNNING, sets=[("Slow", "0/1"), ("", "1/1"), ("Fast", "255/1")])
    return Channel("Head", "Effects2Fade", [fn])


def background_dimmer(byte_count):
    fn = continuous("Background dimmer", "Effects1Adjust1", "Background dimmer", byte_count,
                    low="Closed", high="Open")
    return Channel("Head", "Effects1Adjust1", [fn])


def background_colour():
    fns = colour_macro_functions("Effects1Adjust2", "Effects1Adjust2", "Background colour macros",
                                 mode_master=BACKGROUND_ON)
    return Channel("Head", "Effects1Adjust2", fns, snap="Yes")


def zoom():
    fn = Function("Zoom", "Zoom", phys=(4.5, 36), original="Zoom narrow to wide")
    return Channel("Head", "Zoom", [fn])


def functions():
    """Channel functions (manual: the selected function starts after 5 seconds)."""
    fns = [Function("No function", "NoFeature", v(0)),
           Function("P/T blackout", "BlackoutMode", v(10), original="Pan/Tilt blackout",
                    sets=[("P/T blackout on", v(10)), ("P/T blackout off", v(20))]),
           Function("P/T speed mode", "PositionModes", v(30), original="Pan/Tilt speed",
                    sets=[("P/T fast", v(30)), ("P/T slow", v(40))]),
           Function("Dimmer curve", "DimmerCurve", v(50),
                    sets=[("Linear curve", v(50)), ("Square curve", v(60)),
                          ("Inverse square curve", v(70)), ("S-curve", v(80))]),
           Function("Dimmer mode", "DimmerMode", v(90),
                    sets=[("Dimmer fast", v(90)), ("Dimmer smooth", v(100))]),
           Function("Colour mixing", "ColorModelMode", v(110),
                    sets=[("CMY mixing", v(110)), ("RGBW mixing", v(120))]),
           Function("LED PWM frequency", "LEDFrequency", v(130), phys=(1200, 25000),
                    sets=[(f"PWM {hz} Hz", v(start), hz, hz) for hz, start in
                          ((1200, 130), (2000, 150), (2400, 160), (6000, 170), (25000, 180))]),
           Function("Fans", "FanMode", v(190),
                    sets=[("Fans slow", v(190)), ("Fans fast", v(200)), ("Fans auto", v(210))]),
           Function("Auto test", "Function", v(220)),
           Function("P/T reset", "PositionReset", v(230)),
           Function("Zoom reset", "ZoomReset", v(240)),
           Function("Total reset", "FixtureGlobalReset", v(250))]
    return Channel("Base", "Control1", fns, snap="Yes")


def pixel_colours():
    """Per-LED RGBW on the referenced geometry "Pixel" (offsets 1-4, GDTF Listing 1)."""
    names = (("R", "Red"), ("G", "Green"), ("B", "Blue"), ("W", "White"))
    return [colour(letter, name, 1, geometry="Pixel", default="0/1", highlight=None)
            for letter, name in names]
