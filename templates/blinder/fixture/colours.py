"""Emitters of the fixture (GDTF Emitter Color, ColorCIE "x,y,Y") from the datasheet.

Blinder: one warm white emitter (tungsten look). Source: TODO manual (CCT, flux). TYPICAL
stand-in until found (hypothesis in NOTES.md). Amber-shift / RGB+W cells: list each die
as in templates/common colours.py and add their channels per cell.
"""
from gdtf_kit import colorimetry as c
from gdtf_kit.emitter_set import EmitterSet

LED_SPECTRA = {}
WHITES = {"Warm white": (c.planck_xy(2700), 8000)}
EMITTERS = ("Warm white",)

_SET = EmitterSet(LED_SPECTRA, WHITES, EMITTERS)
emitter_colours, dominant, white_cct = _SET.colours, _SET.dominant, _SET.white_cct
