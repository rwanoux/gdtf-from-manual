"""Geometry tree: Base > Yoke (pan) > Head (tilt) > Beam, rear panel, box contents.

GDTF hanging coordinates (metres), shared with the Blender parts through layout.py.
Several emitters with their own DMX (pixels): one top-level Beam instanced by
GeometryReferences with DMX Breaks, as examples/infinity-iw-1240/fixture/geometry.py.
"""
from fixture import colours, layout as L, panel
from gdtf_kit import geometry as g, photometry
from gdtf_kit.xml_kit import fmt

# TODO manual photometry: lux at a distance (or the flux), beam angle at the narrowest zoom
LUX, DISTANCE_M, BEAM_ANGLE_DEG = 10000, 5.0, 10.0
POWER_W = panel.WATTS


def beam():
    """Gaussian beam: flux from the lux figure (gdtf_kit.photometry)."""
    i0 = photometry.intensity_cd(LUX, DISTANCE_M)
    return g.beam("Beam", "Lens", at=(0, 0, L.LENS_Z), LampType="LED", PowerConsumption=POWER_W,
                  LuminousFlux=round(photometry.flux_from_intensity(i0, BEAM_ANGLE_DEG)),
                  ColorTemperature=colours.white_cct(), BeamAngle=BEAM_ANGLE_DEG,
                  FieldAngle=fmt(photometry.field_from_beam(BEAM_ANGLE_DEG), 1),
                  BeamRadius=fmt(L.LENS["radius"], 4), BeamType="Wash")


def rear_panel():
    parts = {name: (model, *L.rear_panel_point(x, z)) for name, (model, x, z) in L.PANEL_PARTS.items()}
    return g.panel(parts, panel.WIRING, panel.THROUGH_LINKS)


def box_contents():
    """Manual "box contents": omega brackets on the feet, clamp points on their centres.
    Names cannot hold a '.' (Annex C)."""
    if not L.OMEGA:
        return []
    nodes = [g.inventory(f"Omega bracket {n}", "Omega bracket", at=(x, y, L.LEG_HEIGHT))
             for n, (x, y, _z) in enumerate(L.CLAMP_POINTS, start=1)]
    return nodes + [g.magnet(f"Clamp point {n}", at=point) for n, point in enumerate(L.CLAMP_POINTS, start=1)]


head = g.axis("Head", "Head", at=(0, 0, L.HEAD_OFFSET_Z), children=[beam()])
yoke = g.axis("Yoke", "Yoke", at=(0, 0, L.YOKE_OFFSET_Z), children=[head])
base = g.geometry("Base", "Base", children=[yoke, *rear_panel(), *box_contents()])
TREE = [base]
