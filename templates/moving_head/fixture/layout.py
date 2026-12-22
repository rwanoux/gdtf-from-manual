"""Shared dimensions (metres) of the moving head, read by geometry.py (GDTF positions) and
by the Blender parts (scripts/blender/families/moving_head.py).

GDTF hanging coordinates: +Z up, the beam toward -Z, +Y toward the rear panel. Origin =
centre of the base plate (the face the omega brackets bolt to); the base body hangs
below it. Write the source of every value next to it (manual page, photo, hypothesis);
the starting values are a generic 30 kg-class wash, to be replaced.
"""
import math

from gdtf_kit.geometry import FACE_ROT

# ------------------------------------------------------------------- base
BASE = dict(half_x=0.150, half_y=0.120, height=0.110, radius=0.020)   # TODO manual dimension drawing
FEET = dict(points=[(sx * 0.095, sy * 0.075) for sx in (-1, 1) for sy in (-1, 1)], radius=0.016, height=0.012)
LEG_HEIGHT = FEET["height"]
HANDLES = dict(outer_x=0.175, inner_x=0.150, half_y=0.070, z_top=-0.025, z_bottom=-0.070)   # None: no handles
BEARING = dict(radius=0.050, z_top=-BASE["height"], z_bottom=-BASE["height"] - 0.010)

# --------------------------------------------------------- yoke (pan axis)
YOKE_OFFSET_Z = BEARING["z_bottom"]          # pan axis = bottom of the bearing
YOKE = dict(outer_x=0.180, arm=0.040, half_y=0.065, top=0.050,
            pivot_z=-0.260, below=0.055, corner=0.030)   # pivot_z: tilt axis under the yoke top
HUB = dict(radius=0.045, proud=0.006)        # motor covers on the outer faces of the arms

# --------------------------------------------------------- head (tilt axis)
HEAD_OFFSET_Z = YOKE["pivot_z"]
HEAD = dict(radius=0.130, front_z=-0.150, rear_z=0.110, bezel_r=0.118, recess=0.004,
            rear_r=0.085, taper=0.040, hub_r=0.030,
            vents=[(0.000, 0.012), (0.020, 0.032), (0.040, 0.052)], vent_arcs=[(20, 70)])
LENS = dict(shape="round", radius=0.110, depth=0.006)   # front lens; "hex" / "rect" for LED cells
LENS_Z = HEAD["front_z"] + HEAD["recess"] - 0.0005       # emitting face, 0.5 mm in front of the plate

# The head turns inside the yoke: its corners must clear the arms and the crossbar
_INNER_X = YOKE["outer_x"] - YOKE["arm"]
assert HEAD["radius"] < _INNER_X - 0.004, "head wider than the yoke opening"
assert math.hypot(HEAD["radius"], max(-HEAD["front_z"], HEAD["rear_z"])) < -HEAD_OFFSET_Z - YOKE["top"], \
    "head hits the yoke crossbar when it tilts"

# ------------------------------------------------- rear panel of the base (+Y)
# name -> (connector model of gdtf_kit.library, x, z) on the rear face, seen from behind
PANEL_PARTS = {
    "Power In": ("powerCON TRUE1 inlet", -0.090, -0.075),
    "Power Out": ("powerCON TRUE1 outlet", -0.045, -0.075),
    "DMX In": ("XLR3 male", 0.045, -0.075),
    "DMX Out": ("XLR3 female", 0.090, -0.075),
}


def rear_panel_point(x, z):
    return (x, BASE["half_y"], z), FACE_ROT["+y"]


# --------------------------------------------- box contents and rigging points
OMEGA = dict(half_length=0.095, half_width=0.0225, height=0.022)   # None: no omega bracket
OMEGA_X = 0.095                                                     # under the feet pairs
CLAMP_POINTS = [(sx * OMEGA_X, 0.0, LEG_HEIGHT + OMEGA["height"]) for sx in (-1, 1)]
