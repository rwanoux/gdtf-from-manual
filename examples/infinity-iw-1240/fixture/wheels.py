"""The colour macros of the colour and background colour channels as a virtual wheel.

The iW-1240 has no physical wheel. A wheel lets the macro ChannelSets point to a slot
colour (WheelSlotIndex). Slot Color = CIE xyY, Y relative to full RGBW (= 100).
"""
from fixture import colours
from gdtf_kit.wheels import Slot, Wheel

COLOUR_MACRO_WHEEL = "Colour Macros"
SLOTS = ["2700 K", "3200 K", "4200 K", "5600 K", "8000 K",
         "Blue", "Cyan", "Green", "Yellow", "Red", "Violet"]

WHEELS = [Wheel(COLOUR_MACRO_WHEEL, [Slot(name, colours.macro_colours()[name]) for name in SLOTS])]
