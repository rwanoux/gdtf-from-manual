"""Geometry tree: Bracket (stirrup) > Body (at the pivot) > Beam, rear panel; clamp point.

GDTF hanging coordinates (metres), shared with the Blender parts through layout.py. The
body tilt is set by hand: a plain Geometry, no Axis. Manual shutters and a manual zoom
are not DMX: their ranges go into NOTES.md. A hard-edged profile has a field angle close
to its beam angle: use the manual's figures rather than the Gaussian estimate.
"""
from fixture import colours, layout as L, panel
from gdtf_kit import geometry as g, photometry
from gdtf_kit.xml_kit import fmt

# TODO manual photometry: lux at a distance (or the flux), beam angle
LUX, DISTANCE_M, BEAM_ANGLE_DEG = 3000, 5.0, 25.0   # narrowest zoom
FIELD_ANGLE_DEG = 28.0                               # hard edge: field just past the beam


def beam():
    i0 = photometry.intensity_cd(LUX, DISTANCE_M)
    return g.beam("Beam", "Lens", at=(0, 0, L.LENS_Z), LampType=L.LAMP_TYPE, PowerConsumption=panel.WATTS,
                  LuminousFlux=round(photometry.flux_from_intensity(i0, BEAM_ANGLE_DEG)),
                  ColorTemperature=colours.white_cct(), BeamAngle=BEAM_ANGLE_DEG,
                  FieldAngle=FIELD_ANGLE_DEG,
                  BeamRadius=fmt(L.LENS["radius"], 4), BeamType=L.BEAM_TYPE)


def rear_panel():
    parts = {name: (model, *L.rear_panel_point(x, y)) for name, (model, x, y) in L.PANEL_PARTS.items()}
    return g.panel(parts, panel.WIRING, panel.THROUGH_LINKS)


body = g.geometry("Body", "Body", at=(0, 0, L.STIRRUP["pivot_z"]), children=[beam(), *rear_panel()])
bracket = g.geometry("Bracket", "Bracket", children=[body, g.magnet("Clamp point", at=L.CLAMP_POINT)])
TREE = [bracket]
