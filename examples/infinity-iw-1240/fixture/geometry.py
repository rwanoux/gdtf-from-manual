"""Geometry tree: Base > Yoke > Head > 12 pixel references, rear panel, box contents.

GDTF hanging coordinates (metres), shared with the Blender parts through layout.py.
"""
import math

from fixture import colours, layout as L, panel
from gdtf_kit import geometry as g, photometry
from gdtf_kit.xml_kit import fmt

# Multi-instance (spec Listing 1): one Break per DMX break, offset of each LED's RGBW
PIXEL_BREAK_OFFSETS = {1: lambda n: 16 + 4 * (n - 1),   # 63ch mode, channels 16-63
                       2: lambda n: 1 + 4 * (n - 1)}    # DMX + Art-Net mode, 48ch on break 2
# Photometry (manual p.8 / p.50): 55 555 lx at 3 m, zoom narrowest (4.5 deg), all 12 LEDs
LUX_AT_3M, DISTANCE_M, BEAM_ANGLE_DEG = 55555, 3.0, 4.5


def pixel_references():
    refs = []
    for n in range(1, L.PIXEL_COUNT + 1):
        x, y, phi = L.pixel_position(n)
        breaks = [(b, offset(n)) for b, offset in PIXEL_BREAK_OFFSETS.items()]
        refs.append(g.reference(f"Pixel {n}", "Pixel", at=(x, y, L.PIXEL_FACE_Z),
                                rot=(0, 0, math.degrees(phi)), breaks=breaks))
    return refs


def rear_panel():
    """Panel parts lie on the drafted rear plate: tilted like the Blender parts."""
    nodes = {}
    for name, (model, x, z) in L.PANEL_PARTS.items():
        at, rot = L.rear_panel_point(x, z), (L.PANEL_PART_ROT_X, 0, 0)
        if name in panel.WIRING:
            nodes[name] = g.wiring(name, model, at, rot, **panel.WIRING[name])
        else:
            nodes[name] = g.geometry(name, model, at, rot)
    for source, target in panel.THROUGH_LINKS.items():
        g.loop_through(nodes[source], nodes[target])
    return list(nodes.values())


def box_contents():
    """Manual p.2: PowerCON TRUE1 cord (1.4 m) and 2 truss brackets, each under its clamp
    point. Names cannot hold a '.' (Annex C): the cord length is in cm."""
    nodes = [g.inventory(f"Mounting bracket {n}", "Omega bracket", at=(x, y, L.LEG_HEIGHT))
             for n, (x, y, _z) in enumerate(L.CLAMP_POINTS, start=1)]
    nodes.append(g.inventory("Power cord PowerCON TRUE1 140 cm"))
    nodes += [g.magnet(f"Clamp point {n}", at=point) for n, point in enumerate(L.CLAMP_POINTS, start=1)]
    return nodes


def pixel_beam():
    """Top-level beam, instanced 12 times by the references. Gaussian beam: one LED's flux
    from the lux figure (gdtf_kit.photometry). CRI unknown, left at the default."""
    i0 = photometry.intensity_cd(LUX_AT_3M, DISTANCE_M)
    flux = photometry.flux_from_intensity(i0, BEAM_ANGLE_DEG) / L.PIXEL_COUNT
    return g.beam("Pixel", "Pixel", LampType="LED", PowerConsumption=40, LuminousFlux=round(flux),
                  ColorTemperature=colours.white_cct(), BeamAngle=BEAM_ANGLE_DEG,
                  FieldAngle=fmt(photometry.field_from_beam(BEAM_ANGLE_DEG), 1),
                  BeamRadius=0.026, BeamType="Wash")


head = g.axis("Head", "Head", at=(0, 0, L.HEAD_OFFSET_Z), children=pixel_references())
yoke = g.axis("Yoke", "Yoke", at=(0, 0, L.YOKE_OFFSET_Z), children=[head])
base = g.geometry("Base", "Base", children=[yoke, *rear_panel(), *box_contents()])
TREE = [base, pixel_beam()]
