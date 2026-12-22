"""Shared dimensions (metres) of the PAR, read by geometry.py (GDTF positions) and by the
Blender parts (scripts/blender/families/par.py).

GDTF hanging coordinates: +Z up, the beam toward -Z, +Y toward the rear. Origin = top of
the stirrup crossbar (where the clamp bolts); the body hangs from the pivot (tilt axis),
pointing down. Write the source of every value next to it (manual page, photo,
hypothesis); the starting values are a generic 18 x 10 W LED PAR, to be replaced.
"""
import math

from gdtf_kit.geometry import FACE_ROT

# ------------------------------------------------------- stirrup (root geometry)
STIRRUP = dict(outer_x=0.140, arm=0.025, half_y=0.020, top=0.006, pivot_z=-0.170, below=0.025, corner=0.012)
KNOB = dict(radius=0.018, length=0.022)      # tilt lock knobs outside the arms
LEG_HEIGHT = 0.0                             # standing on the stirrup crossbar

# ------------------------------------------------------------- body (from the pivot)
BODY = dict(radius=0.110, front_z=-0.100, rear_z=0.080, bezel_r=0.102, recess=0.004,
            rear_r=0.090, taper=0.020, vents=[(-0.020, -0.008), (0.000, 0.012), (0.020, 0.032)],
            vent_arcs=[(15, 75)])
LENS = dict(shape="round", radius=0.098, depth=0.006)   # front glass; LED cells: see bar / blinder
LENS_Z = BODY["front_z"] + BODY["recess"] - 0.0005

_INNER_X = STIRRUP["outer_x"] - STIRRUP["arm"]
assert BODY["radius"] < _INNER_X - 0.003, "body wider than the stirrup opening"
assert math.hypot(BODY["radius"], max(-BODY["front_z"], BODY["rear_z"])) < -STIRRUP["pivot_z"] - STIRRUP["top"], \
    "body hits the stirrup crossbar when it tilts"

# ------------------------------------------------------ rear panel (body, +Z face)
# name -> (connector model of gdtf_kit.library, x, y) on the rear face, top toward +Y
PANEL_PARTS = {
    "Power In": ("powerCON TRUE1 inlet", -0.055, 0.025),
    "Power Out": ("powerCON TRUE1 outlet", -0.018, 0.025),
    "DMX In": ("XLR3 male", 0.018, 0.025),
    "DMX Out": ("XLR3 female", 0.052, 0.025),
}


def rear_panel_point(x, y):
    return (x, y, BODY["rear_z"]), FACE_ROT["+z"]


CLAMP_POINT = (0.0, 0.0, 0.0)
