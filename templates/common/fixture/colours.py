"""Emitters of the fixture (GDTF Emitter Color, ColorCIE "x,y,Y") from the LED datasheet.

Source: TODO LED datasheet (peak wavelength, spectral bandwidth, flux of each colour).
The values below are TYPICAL stand-ins until the datasheet is found: list them as a
hypothesis in NOTES.md, replace them, and delete the colours the fixture lacks.
"""
from gdtf_kit.emitter_set import EmitterSet

# Coloured dies: name -> (peak nm, spectral bandwidth FWHM nm, lumens at full output)
LED_SPECTRA = {"Red": (625, 20, 60), "Green": (525, 35, 140), "Blue": (455, 25, 25)}
# White dies (phosphor): name -> ((x, y), lumens at full output); colorimetry.planck_xy(K) helps
WHITES = {"White": ((0.3221, 0.3318), 180)}       # about 6000 K
EMITTERS = ("Red", "Green", "Blue", "White")       # order of the Emitters node

_SET = EmitterSet(LED_SPECTRA, WHITES, EMITTERS)
emitter_colours, dominant, white_cct = _SET.colours, _SET.dominant, _SET.white_cct
