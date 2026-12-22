"""Geometry tree: Body > Pixel 1..n (references to the top-level Beam "Pixel"), brackets,
connectors on the end caps; clamp points.

Multi-instance (spec Listing 1): one top-level Beam, one GeometryReference per pixel with
one Break per DMX break: the DMXOffset of that pixel's channels in the pixel mode.
"""
from fixture import colours, layout as L, panel
from gdtf_kit import geometry as g, photometry
from gdtf_kit.xml_kit import fmt

PIXEL_CHANNELS = 4                      # RGBW per pixel in the pixel mode (modes.py)
PIXEL_BREAK_OFFSETS = {1: lambda n: 1 + PIXEL_CHANNELS * (n - 1)}
# TODO manual photometry: lux at a distance for the whole bar, beam angle of one pixel
LUX, DISTANCE_M, BEAM_ANGLE_DEG = 1500, 3.0, 25.0


def pixel_beam():
    i0 = photometry.intensity_cd(LUX, DISTANCE_M)
    flux = photometry.flux_from_intensity(i0, BEAM_ANGLE_DEG) / L.PIXEL_COUNT
    return g.beam("Pixel", "Pixel", LampType="LED", PowerConsumption=round(panel.WATTS / L.PIXEL_COUNT),
                  LuminousFlux=round(flux), ColorTemperature=colours.white_cct(), BeamAngle=BEAM_ANGLE_DEG,
                  FieldAngle=fmt(photometry.field_from_beam(BEAM_ANGLE_DEG), 1),
                  BeamRadius=fmt(min(L.PIXEL.get("half_y", 1), L.PIXEL.get("radius", 1)), 4), BeamType="Wash")


def pixel_references():
    refs = []
    for n in range(1, L.PIXEL_COUNT + 1):
        x, y = L.pixel_position(n)
        breaks = [(b, offset(n)) for b, offset in PIXEL_BREAK_OFFSETS.items()]
        refs.append(g.reference(f"Pixel {n}", "Pixel", at=(x, y, L.PIXEL_Z), breaks=breaks))
    return refs


def connectors():
    parts = {name: (model, *L.end_cap_point(face, y, z)) for name, (model, face, y, z) in L.PANEL_PARTS.items()}
    return g.panel(parts, panel.WIRING, panel.THROUGH_LINKS)


def brackets():
    if not L.OMEGA:
        return []
    nodes = [g.geometry(f"Bracket {n}", "Omega bracket", at=(x, y, 0.0))
             for n, (x, y, _z) in enumerate(L.CLAMP_POINTS, start=1)]
    return nodes + [g.magnet(f"Clamp point {n}", at=point) for n, point in enumerate(L.CLAMP_POINTS, start=1)]


body = g.geometry("Body", "Body", children=[*pixel_references(), *connectors(), *brackets()])
TREE = [body, pixel_beam()]
