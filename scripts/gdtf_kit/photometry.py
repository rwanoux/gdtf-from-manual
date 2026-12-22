"""Beam values (GDTF Beam, Table 41) derived from the photometric data manuals give.

Manuals usually give one of: lux at a distance (sometimes a table per zoom), luminous
flux, or candela. Assumption when only part of it is known: Gaussian beam profile
I(theta) = I0 exp(-theta^2 / 2 sigma^2): beam angle (50 % of I0) and field angle (10 %)
both follow from sigma. With an IES / LDT file, use intake/photometric.py instead.
"""
import math

LN2, LN10 = math.log(2), math.log(10)


def intensity_cd(lux, distance_m):
    """Inverse square law: I0 = E d^2."""
    return lux * distance_m ** 2


def sigma_rad(beam_angle_deg):
    return math.radians(beam_angle_deg / 2) / math.sqrt(2 * LN2)


def flux_from_intensity(i0_cd, beam_angle_deg):
    """Gaussian beam, small angles: flux = I0 * 2 pi sigma^2."""
    return i0_cd * 2 * math.pi * sigma_rad(beam_angle_deg) ** 2


def intensity_from_flux(flux_lm, beam_angle_deg):
    return flux_lm / (2 * math.pi * sigma_rad(beam_angle_deg) ** 2)


def field_from_beam(beam_angle_deg):
    """Full angle at 10 % of I0: beam angle * sqrt(ln 10 / ln 2) (about 1.82 x)."""
    return beam_angle_deg * math.sqrt(LN10 / LN2)


def beam_from_field(field_angle_deg):
    return field_angle_deg / math.sqrt(LN10 / LN2)


def beam_angle_from_diameter(diameter_m, distance_m):
    """Full angle of a spot of given diameter at a distance (manual tables of 'beam diameter')."""
    return math.degrees(2 * math.atan(diameter_m / 2 / distance_m))


# ------------------------------------------------- diffusing faces (pixel bars, LED video)
# Specified in nits (cd/m², luminance of the face) with a viewing angle of 90-180 degrees:
# the Gaussian law no longer holds (field_from_beam would pass 180 degrees). Cosine law
# I(theta) = I0 cos^m(theta) instead, m = 1 for a Lambertian face (viewing angle 120).
def cosine_exponent(beam_angle_deg):
    """m such that cos^m(beam / 2) = 1/2."""
    return -LN2 / math.log(math.cos(math.radians(beam_angle_deg / 2)))


def flux_from_luminance(nits, area_m2, beam_angle_deg):
    """I0 = L A on the axis, flux = 2 pi I0 / (m + 1) for the cos^m law."""
    return 2 * math.pi * nits * area_m2 / (cosine_exponent(beam_angle_deg) + 1)


def field_from_beam_cosine(beam_angle_deg):
    """Full angle at 10 % of I0 for the cos^m law of the same beam angle."""
    m = cosine_exponent(beam_angle_deg)
    return 2 * math.degrees(math.acos(0.1 ** (1 / m)))
