"""Shared dimensions (metres) of the profile (ellipsoidal spot), read by geometry.py (GDTF
positions) and by the Blender parts (scripts/blender/families/profile.py).

GDTF hanging coordinates: +Z up, the beam toward -Z, +Y toward the rear. Origin = top of
the stirrup crossbar; the body hangs from the pivot (balance point), pointing down:
lens tube below, gate with the shutters, lamp house above. Write the source of every
value next to it; the starting values are a generic 25-50 degree LED profile.
"""
from gdtf_kit.geometry import FACE_ROT

BEAM_TYPE = "Spot"
LAMP_TYPE = "LED"

# ------------------------------------------------------- stirrup (root geometry)
STIRRUP = dict(outer_x=0.165, arm=0.028, half_y=0.022, top=0.006, pivot_z=-0.250, below=0.035, corner=0.014)
KNOB = dict(radius=0.022, length=0.025)
LEG_HEIGHT = 0.0

# ------------------------------------------------------------- body (from the pivot)
TUBE = dict(radius=0.075, front_z=-0.330, rear_z=-0.060, bezel_r=0.068, recess=0.004)   # lens tube
GATE = dict(half=0.085, z0=-0.065, z1=0.005)                 # gate block, shutters on its four sides
SHUTTERS = dict(length=0.040, width=0.014, thickness=0.004, z_offsets=(-0.020, -0.007, 0.007, 0.020))
HOUSING = dict(half_x=0.115, half_y=0.130, z0=0.000, z1=0.220, radius=0.020)   # lamp house
LENS = dict(shape="round", radius=0.066, depth=0.008)
LENS_Z = TUBE["front_z"] + TUBE["recess"] - 0.0005

_INNER_X = STIRRUP["outer_x"] - STIRRUP["arm"]
assert max(HOUSING["half_x"], GATE["half"] + SHUTTERS["length"]) < _INNER_X - 0.003, "body wider than the stirrup"
assert HOUSING["z1"] < -STIRRUP["pivot_z"] - STIRRUP["top"], "lamp house hits the crossbar pointing down"

# ------------------------------------------- rear panel (top of the lamp house, +Z)
PANEL_PARTS = {
    "Power In": ("powerCON TRUE1 inlet", -0.060, 0.060),
    "Power Out": ("powerCON TRUE1 outlet", -0.022, 0.060),
    "DMX In": ("XLR3 male", 0.022, 0.060),
    "DMX Out": ("XLR3 female", 0.056, 0.060),
}


def rear_panel_point(x, y):
    return (x, y, HOUSING["z1"]), FACE_ROT["+z"]


CLAMP_POINT = (0.0, 0.0, 0.0)
