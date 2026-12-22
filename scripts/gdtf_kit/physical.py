"""<PhysicalDescriptions> (GDTF Tables 15-31), children written in the order of Table 15:
Emitters, Filters, ColorSpace, AdditionalColorSpaces, Gamuts, DMXProfiles, CRIs,
Connectors (obsolete since 1.2: use WiringObject), Properties.
"""
from dataclasses import dataclass, field
from typing import NamedTuple

from gdtf_kit.xml_kit import fmt, sub


class Measurement(NamedTuple):
    physical: float               # % of the emitter / filter output (0-100)
    intensity: float | None = None    # LuminousIntensity (emitters), candela
    transmission: float | None = None  # Transmission (filters), 0-1
    interpolation: str = "Linear"      # Linear / Step / Log
    points: list = ()                  # [(wavelength nm, energy)]


@dataclass
class Emitter:
    name: str
    color: str | None = None          # ColorCIE "x,y,Y"
    dominant: float | None = None     # DominantWaveLength, nm (monochromatic emitters)
    diode: str | None = None          # DiodePart
    measurements: list = field(default_factory=list)


@dataclass
class Filter:
    name: str
    color: str | None = None
    measurements: list = field(default_factory=list)


class ColorSpace(NamedTuple):
    name: str
    mode: str = "sRGB"                # Custom / sRGB / ProPhoto / ANSI
    red: str | None = None            # ColorCIE, Custom mode only
    green: str | None = None
    blue: str | None = None
    white: str | None = None


class DMXProfile(NamedTuple):
    name: str
    points: list                      # [(DMXPercentage, CFC0, CFC1, CFC2, CFC3)]


class CRIGroup(NamedTuple):
    cct: float
    values: dict                      # {"CES01": 98, ...} TM-30 colour evaluation samples


@dataclass
class Physical:
    emitters: list = field(default_factory=list)
    filters: list = field(default_factory=list)
    color_space: ColorSpace | None = None
    additional_color_spaces: list = field(default_factory=list)
    gamuts: list = field(default_factory=list)          # [(name, "x,y,Y|x,y,Y|...")]
    dmx_profiles: list = field(default_factory=list)
    cris: list = field(default_factory=list)
    operating_temperature: tuple | None = None          # (low, high) degrees C, None = default
    weight: float | None = None                         # kg
    leg_height: float | None = None                     # m


def number(raw):
    return None if raw is None else fmt(raw) if isinstance(raw, float) else raw


def measurements(node, items):
    for m in items:
        element = sub(node, "Measurement", Physical=number(m.physical),
                      LuminousIntensity=number(m.intensity), Transmission=number(m.transmission),
                      InterpolationTo=m.interpolation)
        for wavelength, energy in m.points:
            sub(element, "MeasurementPoint", WaveLength=number(wavelength), Energy=number(energy))


def color_space(parent, cs):
    sub(parent, "ColorSpace", Name=cs.name, Mode=cs.mode, Red=cs.red, Green=cs.green,
        Blue=cs.blue, WhitePoint=cs.white)


def colour_parts(physical, data):
    if data.emitters:
        node = sub(physical, "Emitters")
        for e in data.emitters:
            measurements(sub(node, "Emitter", Name=e.name, Color=e.color,
                             DominantWaveLength=number(e.dominant), DiodePart=e.diode), e.measurements)
    if data.filters:
        node = sub(physical, "Filters")
        for f in data.filters:
            measurements(sub(node, "Filter", Name=f.name, Color=f.color), f.measurements)
    if data.color_space:
        color_space(physical, data.color_space)
    if data.additional_color_spaces:
        node = sub(physical, "AdditionalColorSpaces")
        for cs in data.additional_color_spaces:
            color_space(node, cs)


def profiles_and_cris(physical, data):
    if data.gamuts:
        node = sub(physical, "Gamuts")
        for name, points in data.gamuts:
            sub(node, "Gamut", Name=name, Points=points)
    if data.dmx_profiles:
        node = sub(physical, "DMXProfiles")
        for profile in data.dmx_profiles:
            element = sub(node, "DMXProfile", Name=profile.name)
            for percent, *cfc in profile.points:
                sub(element, "Point", DMXPercentage=number(percent),
                    **{f"CFC{k}": number(c) for k, c in enumerate(cfc)})
    if data.cris:
        node = sub(physical, "CRIs")
        for group in data.cris:
            element = sub(node, "CRIGroup", ColorTemperature=number(group.cct))
            for ces, value in group.values.items():
                sub(element, "CRI", CES=ces, ColorRenderingIndex=value)


def properties(physical, data):
    if data.operating_temperature is None and data.weight is None and data.leg_height is None:
        return
    node = sub(physical, "Properties")
    if data.operating_temperature:
        low, high = data.operating_temperature
        sub(node, "OperatingTemperature", Low=number(low), High=number(high))
    if data.weight is not None:
        sub(node, "Weight", Value=number(data.weight))
    if data.leg_height is not None:
        sub(node, "LegHeight", Value=number(data.leg_height))


def physical_descriptions(fixture, data):
    physical = sub(fixture, "PhysicalDescriptions")
    colour_parts(physical, data)
    profiles_and_cris(physical, data)
    properties(physical, data)
