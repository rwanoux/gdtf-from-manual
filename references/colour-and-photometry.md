# Colour and photometry: turning datasheet figures into GDTF values

Manuals rarely give GDTF's quantities directly. These methods derive them, reproducibly;
write the inputs, the method and the result in NOTES.md ("Valeurs dérivées").

## Emitters (Emitter Color, DominantWaveLength)

`fixture/colours.py` lists the dies; `gdtf_kit.emitter_set.EmitterSet` does the maths:

- coloured die: `(peak nm, FWHM nm, lumens at full)` → Gaussian spectrum over the CIE 1931
  colour matching functions (Wyman, Sloan, Shirley 2013) → XYZ;
- white die: `((x, y), lumens)`; `colorimetry.planck_xy(K)` gives a CCT's point;
- Emitter Color = `x,y,Y`, Y in % of the Beam LuminousFlux (Table 26). `colours()` takes
  all emitters at full as 100, which is right when the fixture's full white is every die
  at full; when a measured full-on flux is lower than the sum of the colours (output
  limited, calibrated white), pass it: `colours(reference_lm=full_on)`;
- DominantWaveLength: computed from the chromaticity (seen from D65) on the CIE 1931
  spectral locus table, coloured dies only (None for a purple).

Where the numbers come from, best first: the LED datasheet named by the manual (search
the part, cite the URL); the manufacturer's spec page; typical values (the template's) as
a stated hypothesis. A die given in mW (deep blue, royal blue): `led_xyz(peak, fwhm,
radiant_w=...)`.

## Raw and calibrated colours

Many LED fixtures publish **calibrated** colours: the fixture's "Red", "White"... after its
factory calibration, which mixes several dies. The GDTF Emitter is the **raw die**, the one a
ColorAdd channel drives in a "direct / raw" mode.

- A published "White" whose flux is close to the "full on" flux is a mix of all dies, not
  the white die: never write it as the White emitter.
- Look for the raw values: datasheets and photometric sheets sometimes print both, and a
  PDF can hold them in a hidden layer of its CIE chart (in `text.txt`, not on the page
  image: grep `text.txt` for "raw").
- Raw chromaticities go to the Emitters; the calibrated primaries and white go to
  `ColorSpace` Mode="Custom" (Table 20), the colour space of the calibrated ColorRGB_*
  channels. Direct modes use ColorAdd_* linked to the Emitters.
- Raw flux unpublished: keep the calibrated flux of each primary (calibration barely
  desaturates them), and bound the raw white flux with `colorimetry.white_flux_window()`:
  the white fluxes for which every measured white stays reachable. Take the middle and
  write the window in NOTES.md.

## Colour macros and colour wheel slots

`colorimetry.macro_colour(target_xy, emitters_xyz, full_y)` gives `x,y,Y` at the maximum
output reachable for that chromaticity (a small linear programme over the emitters).
Targets: Planck point for white presets (`planck_xy`), the emitter itself for primaries,
and for secondaries the named hue as a dominant wavelength on the gamut edge between two
primaries (`edge_point_at_hue`): cyan 490 nm on G-B, yellow 578 nm on R-G, magenta /
violet = complementary of 560 nm on R-B. Do not mix "full G + full B" for cyan: with a
strong blue die it lands on blue. Worked code: examples/infinity-iw-1240/fixture/colours.py.

Physical colour wheels with no colour data: the slot names give the hue; use the same
targets with a typical dichroic transmission (Y) and say so.

## Beam photometry (Beam attributes)

`gdtf_kit.photometry`, Gaussian beam model:

| From the manual | To the Beam |
|---|---|
| lux at a distance d (centre of the beam) | I0 = lux · d² (cd) = `intensity_cd(lux, d)` |
| I0 and the beam angle (50 %) | LuminousFlux = I0 · 2πσ² = `flux_from_intensity(i0, beam)` |
| beam angle only | FieldAngle (10 %) = beam · √(ln10 / ln2) = `field_from_beam(beam)` |
| field angle only | BeamAngle = `beam_from_field(field)` |
| luminance in nits (cd/m², pixel bars, LED video) and a viewing angle | LuminousFlux = `flux_from_luminance(nits, area, angle)` (cos^m law, area = the lit face); FieldAngle = `field_from_beam_cosine(angle)`: the Gaussian law fails past ~90° |
| spot diameter at a distance | angle = `beam_angle_from_diameter(diameter, distance)` |

- Use the narrowest zoom figures for BeamAngle / FieldAngle / LuminousFlux and put the zoom
  range on the Zoom function (PhysicalFrom / PhysicalTo in degrees).
- A manual's "output 12 000 lm" is usually the source flux before the optics: prefer the
  lux table, and say which one you used.
- Several emitters (pixels, cells): the referenced Beam holds one emitter's share
  (total / count).
- An IES / LDT file (intake `photometry.md`) gives the measured peak, beam, field and flux:
  it beats the Gaussian estimates and the marketing figures.
- Hard-edged profiles are not Gaussian: write the manual's field angle directly.
- BeamRadius: the radius of the exit lens (m). ColorTemperature: the white die's CCT
  (`white_cct()`), or the lamp's. ColorRenderingIndex: only from a published CRI.

## Power

Inlet WiringObject `ElectricalPayLoad` = maximum consumption (W). Beam `PowerConsumption`
= the source's own power (per emitter for referenced beams). Both from the manual; when only
the total is known, the Beam gets total minus a stated overhead hypothesis, or the total.
