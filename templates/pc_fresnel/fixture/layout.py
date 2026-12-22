"""Shared dimensions (metres) of the PC / Fresnel, read by geometry.py (GDTF positions) and
by the Blender parts (scripts/blender/families/pc_fresnel.py).

GDTF hanging coordinates: +Z up, the beam toward -Z, +Y toward the rear. Origin = top of
the stirrup crossbar; the body hangs from the pivot, pointing down. Write the source of
every value next to it; the starting values are a generic 200 W LED Fresnel.
"""
import math

from gdtf_kit.geometry import FACE_ROT

BEAM_TYPE = "Fresnel"                        # "Fresnel" or "PC" (Table 41)
LAMP_TYPE = "LED"                            # LED, Tungsten, Halogen, Discharge...

# ------------------------------------------------------- stirrup (root geometry)
STIRRUP = dict(outer_x=0.170, arm=0.028, half_y=0.022, top=0.006, pivot_z=-0.235, below=0.030, corner=0.014)
KNOB = dict(radius=0.022, length=0.025)
LEG_HEIGHT = 0.0

# ------------------------------------------------------------- body (from the pivot)
BODY = dict(radius=0.125, front_z=-0.120, rear_z=0.100, bezel_r=0.112, recess=0.006,
            vents=[(-0.060, -0.045), (-0.035, -0.020), (0.040, 0.055), (0.065, 0.080)], vent_arcs=[(10, 80)])
REAR = dict(radius=0.095, front_z=0.090, rear_z=0.180, taper=0.030, rear_r=0.070)   # lamp house; None: no rear part
LENS = dict(shape="round", radius=0.105, depth=0.010, fresnel=7)   # fresnel=0: PC (plano-convex) lens
LENS_Z = BODY["front_z"] + BODY["recess"] - 0.0005

_INNER_X = STIRRUP["outer_x"] - STIRRUP["arm"]
_REAR_Z = max(BODY["rear_z"], REAR["rear_z"] if REAR else 0.0)
assert BODY["radius"] < _INNER_X - 0.003, "body wider than the stirrup opening"
assert math.hypot(BODY["radius"], max(-BODY["front_z"], _REAR_Z)) < -STIRRUP["pivot_z"] - STIRRUP["top"], \
    "body hits the stirrup crossbar when it tilts"

# ---------------------------------------- rear panel (rear of the lamp house, +Z)
PANEL_PARTS = {
    "Power In": ("powerCON TRUE1 inlet", -0.035, 0.000),
    "DMX In": ("XLR3 male", 0.000, 0.000),
    "DMX Out": ("XLR3 female", 0.032, 0.000),
}


def rear_panel_point(x, y):
    return (x, y, REAR["rear_z"] if REAR else BODY["rear_z"]), FACE_ROT["+z"]


CLAMP_POINT = (0.0, 0.0, 0.0)
