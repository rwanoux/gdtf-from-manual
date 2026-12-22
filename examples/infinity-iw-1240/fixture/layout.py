"""Shared dimensions of the iW-1240 GDTF (metres, GDTF hanging coordinates).

Single source of truth for build_models.py (Blender) and make_description.py.
Measured on manual 41527_MANUAL_F_V2 p.53 (dimensions) and p.41 (pixel map).
"""
import math

# Geometry tree offsets (GDTF Geometry Position, relative to the parent)
YOKE_OFFSET_Z = -0.100   # base body 92 mm + pan bearing 8 mm under the base plate
HEAD_OFFSET_Z = -0.2425  # tilt axis 357.5 mm above the floor when standing
PIXEL_FACE_Z = -0.0802   # lens front face, 0.2 mm in front of the head front plate

INNER_RING_R = 0.037     # LEDs 1-3
OUTER_RING_R = 0.092     # LEDs 4-12
# LED number -> angle in degrees, CCW from +X, head-local, hanging (beam toward -Z)
PIXEL_ANGLES = {1: 270, 2: 30, 3: 150, 4: 170, 5: 210, 6: 250, 7: 290,
                8: 330, 9: 10, 10: 50, 11: 90, 12: 130}
PIXEL_COUNT = 12


def pixel_position(n):
    """(x, y, phi) of LED n on the head front, phi in radians."""
    radius = INNER_RING_R if n <= 3 else OUTER_RING_R
    phi = math.radians(PIXEL_ANGLES[n])
    return radius * math.cos(phi), radius * math.sin(phi), phi

# ------------------------------------------------------------ base details
# Truncated pyramid (p.53 rear and side views): 265 x 275 mm at the plate, faces leaning
# inward toward the top (standing), top edge rounded. The front and rear plates lie on
# the drafted faces, so the panel parts are tilted by the same angle.
BASE_HALF_AT_PLATE = (0.1325, 0.1375)      # half X, half Y at z = 0
BASE_DRAFT_DEG = (10.0, 8.0)               # side faces (X), front and rear faces (Y)
BASE_FLAT_TO_Z = -0.078                    # planar faces from the plate down to here
BASE_TOP_ROUND = [(-0.086, 0.0015), (-0.090, 0.004), (-0.092, 0.008)]  # (z, extra inset)


def base_face_half(z, axis):
    """Half size on the drafted faces at height z (z <= 0): axis 0 = X, 1 = Y."""
    return BASE_HALF_AT_PLATE[axis] + z * math.tan(math.radians(BASE_DRAFT_DEG[axis]))


BASE_LEVELS = ([(0.0, *BASE_HALF_AT_PLATE),
                (BASE_FLAT_TO_Z, base_face_half(BASE_FLAT_TO_Z, 0), base_face_half(BASE_FLAT_TO_Z, 1))]
               + [(z, base_face_half(z, 0) - d, base_face_half(z, 1) - d) for z, d in BASE_TOP_ROUND])
BASE_TOP_Z = -0.092
BEARING = (0.040, -0.092, -0.100)          # radius, from z, to z (neck ~70-88 mm wide on p.53)
PLATE_PROUD = 0.002                        # front and rear plates stand 2 mm off the face
REAR_PLATE = (0.0705, -0.006, -0.078)      # half width, z top, z bottom (hanging)
FRONT_PLATE = (0.042, -0.012, -0.078)
FEET = [(sx * 0.058, sy * 0.075) for sx in (-1, 1) for sy in (-1, 1)]
FOOT_RADIUS, LEG_HEIGHT = 0.016, 0.015
HANDLE = dict(outer_x=0.1725, inner_x=0.118, half_y=0.089, z_top=-0.0295, z_bottom=-0.059)


def rear_panel_point(x, z):
    """Point of the rear plate outer face seen at (x, z) in the rear view (p.53)."""
    t = math.radians(BASE_DRAFT_DEG[1])
    return (x, BASE_HALF_AT_PLATE[1] + z * math.tan(t) + PLATE_PROUD / math.cos(t), z)


# Rear panel parts (manual p.12 legend, positions measured on p.53 rear view): name ->
# (connector model, x, z). Models face -Y with their top toward +Z (as seen standing);
# on the hanging rear plate they face +Y upside down (180 deg about X), minus the draft.
PANEL_PART_ROT_X = 180 - BASE_DRAFT_DEG[1]
REAR_ROW_TOP, REAR_ROW_BOTTOM = -0.0615, -0.0273
PANEL_PARTS = {
    "Power switch": ("Rocker switch", -0.059, REAR_ROW_TOP),
    "Fuse": ("Fuse holder", -0.032, REAR_ROW_TOP),
    "Ethernet": ("etherCON RJ45", -0.002, REAR_ROW_TOP),
    "DMX In 3-pin": ("XLR3 male", 0.026, REAR_ROW_TOP),
    "DMX Out 3-pin": ("XLR3 female", 0.056, REAR_ROW_TOP),
    "Power In": ("powerCON TRUE1 inlet", -0.056, REAR_ROW_BOTTOM),
    "Power Out": ("powerCON TRUE1 outlet", -0.022, REAR_ROW_BOTTOM),
    "DMX In 5-pin": ("XLR5 male", 0.026, REAR_ROW_BOTTOM),
    "DMX Out 5-pin": ("XLR5 female", 0.056, REAR_ROW_BOTTOM),
}

# Omega brackets (box contents) on the feet, clamp points on their centres (manual p.6)
BRACKET_X = 0.058
BRACKET_HEIGHT = 0.022
BRACKET_HALF_LENGTH, BRACKET_HALF_WIDTH = 0.095, 0.0225
CLAMP_POINTS = [(-BRACKET_X, 0.0, LEG_HEIGHT + BRACKET_HEIGHT), (BRACKET_X, 0.0, LEG_HEIGHT + BRACKET_HEIGHT)]

# Louvres of the base (p.53): rear face beside the connector plate, sides above/below the handles
REAR_LOUVRE_X = (0.073, 0.092)             # |x| range, on both sides of the plate
REAR_LOUVRE_Z = (-0.076, -0.008)
SIDE_LOUVRE_HALF_Y = 0.050
SIDE_LOUVRE_Z = [(-0.077, -0.0605), (-0.0275, -0.004)]
BASE_SCREWS_REAR = [(sx * 0.100, z) for sx in (-1, 1) for z in (-0.0115, -0.0735)]   # (x, z), front too
BASE_SCREWS_SIDE = [(sy * 0.075, z) for sy in (-1, 1) for z in (-0.013, -0.074)]     # (y, z), both sides

# ----------------------------------------------------------------- yoke (p.53)
# Inner contour = arc centred on the tilt axis (R 169 mm), clearing the head corners
# (sqrt(137.5^2 + 83^2) = 160.6 mm) at any tilt.
YOKE = dict(outer_x=0.1875, inner_x=0.1475, half_y=0.056, height=0.281,
            outer_radius=0.055, u_radius=0.169)
YOKE_VENTS = dict(count=10, pitch=0.006, width=0.003, from_tip=(0.0065, 0.0165))  # arm outer faces
YOKE_SCREWS_FACE = [(0.0, -0.0575), (-0.074, -0.0325), (0.074, -0.0325), (-0.137, -0.1255), (0.137, -0.1255)]
YOKE_SCREWS_ARM = [(sy * 0.041, z) for sy in (-1, 1) for z in (-0.251, -0.060)]      # (y, z)

# ----------------------------------------------------------------- head (p.53)
HEAD = dict(radius=0.1375, plate_z=-0.080, front_z=-0.083, bezel_r=0.124, rear_z=0.083,
            rear_round=(0.1225, 0.058, 0.015, 70),   # centre r, centre z, radius, end angle
            cone_end_r=0.089, grille_r=0.057, hub_r=0.023, hub_x=(0.134, 0.1475))
# Vent slots on the side: z bands, and angle ranges from the tilt axis (mirrored in 4 quadrants)
HEAD_VENT_BANDS = [(0.007, 0.012), (0.0165, 0.0215), (0.026, 0.031)]
HEAD_VENT_ARCS = [(39.375, 78.75), (16.875, 22.5)]   # multiples of 360/64 (high mesh segments)
HEAD_REAR_SCREWS = [(sx * 0.070, sy * 0.070) for sx in (-1, 1) for sy in (-1, 1)]
PIXEL_LENS_R, PIXEL_DEPTH = 0.029, 0.004
