"""Shared dimensions (metres) of the LED bar, read by geometry.py (GDTF positions) and by
the Blender parts (scripts/blender/families/bar.py).

GDTF hanging coordinates: +Z up, the beam toward -Z, length along X, +Y toward the rear.
Origin = centre of the top face (where the brackets bolt); the body hangs below it,
pixels on its bottom face. Write the source of every value next to it; the starting
values are a generic 1 m bar of 12 RGBW pixels.
"""
from gdtf_kit.geometry import FACE_ROT

# --------------------------------------------------------------------- body
BODY = dict(half_x=0.500, half_y=0.045, height=0.080, radius=0.008)
END_CAP = dict(thickness=0.012, proud=0.002)

# -------------------------------------------------------------------- pixels
PIXEL_COUNT = 12
PIXEL = dict(shape="rect", half_x=0.030, half_y=0.030, depth=0.004)   # "round" / "hex": radius
PIXEL_PITCH = (2 * (BODY["half_x"] - END_CAP["thickness"])) / PIXEL_COUNT
PIXEL_Z = -BODY["height"] + END_CAP["proud"] - 0.0005               # front, just under the body


def pixel_position(n):
    """(x, y) of pixel n (1-based), from -X to +X."""
    return (-(PIXEL_COUNT - 1) / 2 * PIXEL_PITCH + (n - 1) * PIXEL_PITCH, 0.0)


# ---------------------------------------------- connectors on the end caps (+/-X)
# name -> (connector model, face "+x" / "-x", y, z) on the end cap, seen from outside
PANEL_PARTS = {
    "Power In": ("powerCON TRUE1 inlet", "-x", -0.020, -0.040),
    "DMX In": ("XLR3 male", "-x", 0.020, -0.040),
    "Power Out": ("powerCON TRUE1 outlet", "+x", 0.020, -0.040),
    "DMX Out": ("XLR3 female", "+x", -0.020, -0.040),
}


def end_cap_point(face, y, z):
    x = BODY["half_x"] if face == "+x" else -BODY["half_x"]
    return (x, y, z), FACE_ROT[face]


# --------------------------------------------- brackets on top and clamp points
OMEGA = dict(half_length=0.060, half_width=0.020, height=0.018)   # None: no bracket
OMEGA_X = 0.350
CLAMP_POINTS = [(sx * OMEGA_X, 0.0, OMEGA["height"]) for sx in (-1, 1)]
LEG_HEIGHT = OMEGA["height"]          # lying on its brackets
