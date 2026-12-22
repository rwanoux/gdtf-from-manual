"""Geometry tree: Bracket (stirrup) > Body (at the pivot) > Cell 1..n (references to the
top-level Beam "Cell"), rear panel; clamp point.

Multi-instance (spec Listing 1): one top-level Beam, one GeometryReference per cell with
one Break per DMX break: the DMXOffset of that cell's channels (modes.py, per-cell mode).
"""
from fixture import colours, layout as L, panel
from gdtf_kit import geometry as g, photometry
from gdtf_kit.xml_kit import fmt

CELL_COUNT = L.COLUMNS * L.ROWS
CELL_CHANNELS = 1                       # channels per cell in the per-cell mode (dimmer)
CELL_BREAK_OFFSETS = {1: lambda n: 1 + CELL_CHANNELS * (n - 1)}
# TODO manual photometry: lux at a distance for the whole fixture, beam angle of one cell
LUX, DISTANCE_M, BEAM_ANGLE_DEG = 3000, 5.0, 40.0


def cell_beam():
    """Top-level Beam instanced by the references: one cell's share of the flux."""
    i0 = photometry.intensity_cd(LUX, DISTANCE_M)
    flux = photometry.flux_from_intensity(i0, BEAM_ANGLE_DEG) / CELL_COUNT
    return g.beam("Cell", "Cell", LampType=L.LAMP_TYPE, PowerConsumption=round(panel.WATTS / CELL_COUNT),
                  LuminousFlux=round(flux), ColorTemperature=colours.white_cct(), BeamAngle=BEAM_ANGLE_DEG,
                  FieldAngle=fmt(photometry.field_from_beam(BEAM_ANGLE_DEG), 1),
                  BeamRadius=fmt(L.CELL["radius"], 4), BeamType="Wash")


def cell_references():
    refs = []
    for n in range(1, CELL_COUNT + 1):
        x, y = L.cell_position(n)
        breaks = [(b, offset(n)) for b, offset in CELL_BREAK_OFFSETS.items()]
        refs.append(g.reference(f"Cell {n}", "Cell", at=(x, y, L.FRONT_Z), breaks=breaks))
    return refs


def rear_panel():
    parts = {name: (model, *L.rear_panel_point(x, y)) for name, (model, x, y) in L.PANEL_PARTS.items()}
    return g.panel(parts, panel.WIRING, panel.THROUGH_LINKS)


body = g.geometry("Body", "Body", at=(0, 0, L.STIRRUP["pivot_z"]), children=[*cell_references(), *rear_panel()])
bracket = g.geometry("Bracket", "Bracket", children=[body, g.magnet("Clamp point", at=L.CLAMP_POINT)])
TREE = [bracket, cell_beam()]
