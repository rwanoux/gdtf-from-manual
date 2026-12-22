"""CIE 1931 values of the iW-1240 emitters and colour macros, from the LED datasheet.

Source: OSRAM OSTAR Stage LE RTDUW S2W datasheet v1.5 (2020-07-15), the RGBW 4-in-1
family named by the manual (exact part number not given by the manual):
https://look.ams-osram.com/m/718832ae5a82a350/original/LE-RTDUW-S2W.pdf
Method: gdtf_kit.colorimetry (Gaussian spectra, Wyman 2013 CMF, Kim 2002 locus, LP).
"""
from functools import lru_cache

from gdtf_kit import colorimetry as c

# Datasheet: peak wavelength / spectral bandwidth (nm), flux at 700 mA (min..max groups)
LED_SPECTRA = {"Red": (632, 18), "Green": (520, 33), "Blue": (449, 25)}
LED_DOMINANT = {"Red": 625, "Green": 527, "Blue": 453}
LED_FLUX_LM = {"Red": (45 + 112) / 2, "Green": (90 + 180) / 2, "White": (140 + 224) / 2}
BLUE_RADIANT_W = (0.630 + 0.900) / 2
WHITE_XY = (0.31, 0.32)
EMITTERS = ("Red", "Green", "Blue", "White")

# Secondary macros: hue of the colour name as a dominant wavelength seen from D65, on the
# gamut edge between two primaries (full G + full B sits almost on blue: the blue chip has
# 2.7 x the radiant power of green). Violet is a purple: complementary of 560 nm.
SECONDARY_HUES = {"Cyan": (("Green", "Blue"), 490, 1), "Yellow": (("Red", "Green"), 578, 1),
                  "Violet": (("Red", "Blue"), 560, -1)}
PRIMARY_MACROS = ("Blue", "Green", "Red")
CCT_MACROS = (2700, 3200, 4200, 5600, 8000)


@lru_cache(maxsize=1)
def emitter_xyz():
    """Absolute XYZ (Y in lumens) of each emitter at full output."""
    table = {"Red": c.led_xyz(*LED_SPECTRA["Red"], lumens=LED_FLUX_LM["Red"]),
             "Green": c.led_xyz(*LED_SPECTRA["Green"], lumens=LED_FLUX_LM["Green"]),
             "Blue": c.led_xyz(*LED_SPECTRA["Blue"], radiant_w=BLUE_RADIANT_W)}
    table["White"] = c.xy_to_xyz(WHITE_XY, LED_FLUX_LM["White"])
    return table


def full_y():
    return c.mix(emitter_xyz(), emitter_xyz())[1]


def emitter_colours():
    return {name: c.cie(emitter_xyz()[name], full_y()) for name in EMITTERS}


def macro_colours():
    """Slot name -> 'x,y,Y%': each macro = its target chromaticity at the maximum output."""
    table = emitter_xyz()
    targets = {f"{cct} K": c.planck_xy(cct) for cct in CCT_MACROS}
    targets |= {name: c.xy(table[name]) for name in PRIMARY_MACROS}
    for name, ((a, b), wavelength, direction) in SECONDARY_HUES.items():
        targets[name] = c.edge_point_at_hue(c.xy(table[a]), c.xy(table[b]), wavelength, direction)
    emitters = [table[n] for n in EMITTERS]
    return {name: c.macro_colour(xy, emitters, full_y()) for name, xy in targets.items()}


def white_cct():
    return c.mccamy_cct(WHITE_XY)
