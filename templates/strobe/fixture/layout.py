"""Shared dimensions (metres) of the strobe, read by geometry.py (GDTF positions) and by
the Blender parts (scripts/blender/families/strobe.py).

GDTF hanging coordinates: +Z up, the beam toward -Z, +Y toward the rear. Origin = top of
the stirrup crossbar; the body hangs from the pivot, its emitting plate facing down.
Write the source of every value next to it; the starting values are a generic LED strobe
with one emitting plate (segments: see geometry.py).
"""
import math

from gdtf_kit.geometry import FACE_ROT

LAMP_TYPE = "LED"                            # LED or Discharge (xenon tube)

# ------------------------------------------------------- stirrup (root geometry)
STIRRUP = dict(outer_x=0.215, arm=0.022, half_y=0.020, top=0.006, pivot_z=-0.110, below=0.025, corner=0.012)
KNOB = dict(radius=0.020, length=0.022)
LEG_HEIGHT = 0.0

# ------------------------------------------------------------- body (from the pivot)
BODY = dict(half_x=0.185, half_y=0.070, z0=-0.045, z1=0.055, radius=0.010)
EMITTER_MODEL = "Lens"                      # "Segment" when the plate is split into segments
EMITTER = dict(half_x=0.165, half_y=0.055, depth=0.004)   # emitting plate (front at z = 0)
EMITTER_Z = BODY["z0"] - 0.0005

_INNER_X = STIRRUP["outer_x"] - STIRRUP["arm"]
assert BODY["half_x"] < _INNER_X - 0.003, "body wider than the stirrup opening"
assert math.hypot(BODY["half_y"], max(-BODY["z0"], BODY["z1"])) < -STIRRUP["pivot_z"] - STIRRUP["top"], \
    "body hits the stirrup crossbar when it tilts"

# ------------------------------------------------------------ rear panel (+Z face)
PANEL_PARTS = {
    "Power In": ("powerCON TRUE1 inlet", -0.120, 0.000),
    "Power Out": ("powerCON TRUE1 outlet", -0.082, 0.000),
    "DMX In": ("XLR3 male", 0.085, 0.000),
    "DMX Out": ("XLR3 female", 0.118, 0.000),
}


def rear_panel_point(x, y):
    return (x, y, BODY["z1"]), FACE_ROT["+z"]


CLAMP_POINT = (0.0, 0.0, 0.0)
