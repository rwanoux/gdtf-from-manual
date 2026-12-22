"""Shared dimensions (metres) of the blinder, read by geometry.py (GDTF positions) and by
the Blender parts (scripts/blender/families/blinder.py).

GDTF hanging coordinates: +Z up, the beam toward -Z, +Y toward the rear. Origin = top of
the stirrup crossbar; the body hangs from the pivot, its cells facing down. Cells form
a grid: columns along X, rows along Y. Write the source of every value next to it; the
starting values are a generic 8-cell LED blinder.
"""
import math

from gdtf_kit.geometry import FACE_ROT

LAMP_TYPE = "LED"                            # LED or Tungsten / Halogen (DWE lamps)

# ------------------------------------------------------- stirrup (root geometry)
STIRRUP = dict(outer_x=0.275, arm=0.025, half_y=0.022, top=0.006, pivot_z=-0.175, below=0.030, corner=0.014)
KNOB = dict(radius=0.022, length=0.025)
LEG_HEIGHT = 0.0

# ----------------------------------------------------- cells and body (from the pivot)
COLUMNS, ROWS = 4, 2
CELL = dict(half=0.060, radius=0.052, depth=0.050, lamp_r=0.016)   # square bezel, reflector cup
FRONT_Z = -0.080                                                  # cell fronts
BODY = dict(half_x=COLUMNS * CELL["half"], half_y=ROWS * CELL["half"],
            z0=FRONT_Z + CELL["depth"] - 0.005, z1=0.060, radius=0.0)   # behind the cells


def cell_position(n):
    """(x, y) of cell n (1-based), row by row from -X / -Y."""
    column, row = (n - 1) % COLUMNS, (n - 1) // COLUMNS
    pitch = 2 * CELL["half"]
    return (-BODY["half_x"] + pitch * (column + 0.5), -BODY["half_y"] + pitch * (row + 0.5))


_INNER_X = STIRRUP["outer_x"] - STIRRUP["arm"]
assert BODY["half_x"] < _INNER_X - 0.003, "body wider than the stirrup opening"
assert math.hypot(BODY["half_y"], max(-FRONT_Z, BODY["z1"])) < -STIRRUP["pivot_z"] - STIRRUP["top"], \
    "body hits the stirrup crossbar when it tilts"

# ------------------------------------------------------------ rear panel (+Z face)
PANEL_PARTS = {
    "Power In": ("powerCON TRUE1 inlet", -0.120, 0.000),
    "Power Out": ("powerCON TRUE1 outlet", -0.080, 0.000),
    "DMX In": ("XLR3 male", 0.080, 0.000),
    "DMX Out": ("XLR3 female", 0.115, 0.000),
}


def rear_panel_point(x, y):
    return (x, y, BODY["z1"]), FACE_ROT["+z"]


CLAMP_POINT = (0.0, 0.0, 0.0)
