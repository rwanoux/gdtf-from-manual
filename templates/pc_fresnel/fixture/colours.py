"""Emitters of the fixture (GDTF Emitter Color, ColorCIE "x,y,Y") from the LED datasheet.

Bicolour (variable white) source: a warm and a cool white die mixed by the CTC channel.
Source: TODO manual / LED datasheet (CCT range, flux). TYPICAL stand-ins until found: list
them as a hypothesis in NOTES.md. Tungsten / halogen lamp: one "Lamp" white at 3200 K.
"""
from gdtf_kit import colorimetry as c
from gdtf_kit.emitter_set import EmitterSet

LED_SPECTRA = {}
WHITES = {"Warm white": (c.planck_xy(2700), 4000), "Cool white": (c.planck_xy(6500), 4500)}
EMITTERS = ("Warm white", "Cool white")
CCT_RANGE = (2700, 6500)          # the CTC channel range, kelvin

_SET = EmitterSet(LED_SPECTRA, WHITES, EMITTERS)
emitter_colours, dominant, white_cct = _SET.colours, _SET.dominant, _SET.white_cct
