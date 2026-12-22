"""Geometry tree: Bracket (stirrup) > Body (at the pivot) > Beam (emitting plate), rear
panel; clamp point.

Segmented strobe (pixel strobe): set layout EMITTER_MODEL = "Segment", make the Beam a
top-level "Segment" geometry and give the Body one GeometryReference per segment with
its DMX Breaks, as templates/blinder/fixture/geometry.py does for the cells.
"""
from fixture import colours, layout as L, panel
from gdtf_kit import geometry as g, photometry
from gdtf_kit.xml_kit import fmt

# TODO manual photometry: lux at a distance (or the flux), beam angle
LUX, DISTANCE_M, BEAM_ANGLE_DEG = 6000, 5.0, 60.0


def beam():
    i0 = photometry.intensity_cd(LUX, DISTANCE_M)
    return g.beam("Beam", L.EMITTER_MODEL, at=(0, 0, L.EMITTER_Z), LampType=L.LAMP_TYPE,
                  PowerConsumption=panel.WATTS, LuminousFlux=round(photometry.flux_from_intensity(i0, BEAM_ANGLE_DEG)),
                  ColorTemperature=colours.white_cct(), BeamAngle=BEAM_ANGLE_DEG,
                  FieldAngle=fmt(photometry.field_from_beam(BEAM_ANGLE_DEG), 1),
                  BeamRadius=fmt(L.EMITTER["half_y"], 4), BeamType="Rectangle")


def rear_panel():
    parts = {name: (model, *L.rear_panel_point(x, y)) for name, (model, x, y) in L.PANEL_PARTS.items()}
    return g.panel(parts, panel.WIRING, panel.THROUGH_LINKS)


body = g.geometry("Body", "Body", at=(0, 0, L.STIRRUP["pivot_z"]), children=[beam(), *rear_panel()])
bracket = g.geometry("Bracket", "Bracket", children=[body, g.magnet("Clamp point", at=L.CLAMP_POINT)])
TREE = [bracket]
