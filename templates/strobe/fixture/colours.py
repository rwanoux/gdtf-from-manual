"""Emitters of the fixture (GDTF Emitter Color, ColorCIE "x,y,Y") from the datasheet.

Strobe: one cool white emitter. Source: TODO manual (CCT, flux). TYPICAL stand-in until
found (hypothesis in NOTES.md). Xenon tube: about 5600-6000 K. RGB(W) plates: list each
die as in templates/common colours.py and add their channels.
"""
from gdtf_kit import colorimetry as c
from gdtf_kit.emitter_set import EmitterSet

LED_SPECTRA = {}
WHITES = {"White": (c.planck_xy(6500), 20000)}
EMITTERS = ("White",)

_SET = EmitterSet(LED_SPECTRA, WHITES, EMITTERS)
emitter_colours, dominant, white_cct = _SET.colours, _SET.dominant, _SET.white_cct
