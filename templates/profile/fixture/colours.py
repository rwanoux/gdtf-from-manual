"""Emitters of the fixture (GDTF Emitter Color, ColorCIE "x,y,Y") from the datasheet.

White-light profile: one white emitter. Source: TODO manual (CCT, CRI, flux). TYPICAL
stand-in until found (hypothesis in NOTES.md). Tungsten / halogen: "Lamp" at 3200 K.
Colour-mixing LED engine (RGBAL...): list each die as in templates/common colours.py.
"""
from gdtf_kit import colorimetry as c
from gdtf_kit.emitter_set import EmitterSet

LED_SPECTRA = {}
WHITES = {"White": (c.planck_xy(3200), 9000)}
EMITTERS = ("White",)

_SET = EmitterSet(LED_SPECTRA, WHITES, EMITTERS)
emitter_colours, dominant, white_cct = _SET.colours, _SET.dominant, _SET.white_cct
