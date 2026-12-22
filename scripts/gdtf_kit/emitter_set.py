"""The emitters of a fixture from datasheet figures: ColorCIE of each Emitter, dominant
wavelengths and the Beam ColorTemperature.

Y (GDTF Table 26) is relative to the Luminous Flux of the Beam. By default the reference is
all emitters at full = 100: right when the fixture's full white IS every emitter at full.
When measurements show a full-on flux below the sum of the per-colour fluxes (the fixture
limits its output, or calibrates its white), pass that full-on flux: colours(reference_lm).

Coloured dies: (peak nm, spectral bandwidth FWHM nm, lumens at full output), modelled as
Gaussian spectra (gdtf_kit.colorimetry). White dies: ((x, y), lumens at full output).
"""
from functools import cached_property

from gdtf_kit import colorimetry as c


class EmitterSet:
    def __init__(self, spectra, whites, order):
        self.spectra, self.whites, self.order = dict(spectra), dict(whites), tuple(order)

    @cached_property
    def xyz(self):
        """Absolute XYZ (Y in lumens) of each emitter at full output."""
        table = {name: c.led_xyz(peak, fwhm, lumens=lm) for name, (peak, fwhm, lm) in self.spectra.items()}
        table |= {name: c.xy_to_xyz(chromaticity, lm) for name, (chromaticity, lm) in self.whites.items()}
        return table

    def colours(self, reference_lm=None):
        """{name: "x,y,Y"}, Y in % of reference_lm (default: all emitters at full)."""
        full_y = reference_lm or c.mix(self.order, self.xyz)[1]
        return {name: c.cie(self.xyz[name], full_y) for name in self.order}

    def dominant(self, name):
        """DominantWaveLength of a coloured die (nm), None for a white one."""
        if name not in self.spectra:
            return None
        wavelength = c.dominant_wavelength(c.xy(self.xyz[name]))
        return None if wavelength is None else round(wavelength)   # None: a purple die

    def white_cct(self):
        """ColorTemperature of the Beam: the first white die, else the mix of all."""
        if self.whites:
            return c.mccamy_cct(next(iter(self.whites.values()))[0])
        return c.mccamy_cct(c.xy(c.mix(self.order, self.xyz)))
