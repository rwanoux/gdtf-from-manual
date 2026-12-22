"""Infinity iW-1240 parts at three levels of detail: "low", "default", "high" (Blender only:
loaded by scripts/blender/build_models.py).

GDTF hanging axes, metres (layout.py). Every level of a part has the SAME bounding box:
GDTF scales each mesh file to the Model Length / Width / Height, so a level with other
extents would be stretched. Rule: the extremes are surfaces present at every level; a
high-level detail that protrudes (screw head) sits on a surface lowered by its height.
Sources: manual 41527_MANUAL_F_V2 p.53 (rear and side views), p.41 (pixels), photo.
"""
import math

from mathutils import Matrix, Vector

from fixture import layout as L
from mesh_kit import (SCREW_HEAD_H, arc, box, circle_points, cylinder, lathe, loft, placed, quad_strip,
                      recess_faces, recess_region, rounded_rect_points, rounded_slab, screw_head)

INF = math.inf
ROUND = {"low": 12, "default": 16, "high": 64}   # multiples of 4: extremes fall on vertices

BASE_MATERIALS = ("body", "panel", "display", "rubber", "metal", "vent")
YOKE_MATERIALS = ("body", "metal", "vent")
HEAD_MATERIALS = ("body", "front", "grille", "panel", "vent", "metal")
PIXEL_MATERIALS = ("lens",)
BRACKET_MATERIALS = ("metal",)


# ======================================================================= base
B_BODY, B_PANEL, B_DISPLAY, B_RUBBER, B_METAL, B_VENT = range(6)
PLATE_EMBED = 0.003         # plates start inside the body
LOUVRE_DEPTH = 0.004


def base(bm, lod):
    _base_body(bm, lod)
    if lod == "high":  # cut into the body before anything else touches its faces
        _base_louvres(bm)
        _base_screws(bm)
    _bearing(bm, lod)
    _handles(bm, lod)
    _feet(bm, lod)
    _plates(bm, lod)


def _base_body(bm, lod):
    levels = L.BASE_LEVELS if lod != "low" else L.BASE_LEVELS[:2] + L.BASE_LEVELS[-1:]
    radius, steps = (0.012, 4) if lod == "high" else (0.0, 0)
    loft(bm, [(z, rounded_rect_points(hx, hy, radius, steps)) for z, hx, hy in levels], B_BODY)


# The four drafted faces: axis 0 = sides (X), 1 = front / rear (Y); sign = which side
def face_normal(axis, sign):
    t = math.radians(L.BASE_DRAFT_DEG[axis])
    n = Vector((0.0, 0.0, -math.sin(t)))
    n[axis] = sign * math.cos(t)
    return n


def face_origin(axis, sign):
    o = Vector((0.0, 0.0, 0.0))
    o[axis] = sign * L.BASE_HALF_AT_PLATE[axis]
    return o


def on_face(axis, sign, offset=0.0):
    """Face test for recess_region: faces parallel to a drafted face, `offset` in front of it."""
    origin, normal = face_origin(axis, sign), face_normal(axis, sign)

    def test(f):
        distance = (f.calc_center_median() - origin).dot(normal)
        return f.normal.dot(normal) ** 2 > 0.98 and abs(distance - offset) < 0.0005
    return test


def panel_frame(sign):
    """Front (-1) or rear (+1) face frame: X across, +Y out of the face, +Z along it."""
    tilt = math.radians(L.BASE_DRAFT_DEG[1])
    frame = Matrix.Translation(face_origin(1, 1)) @ Matrix.Rotation(-tilt, 4, "X")
    return frame if sign > 0 else Matrix.Rotation(math.pi, 4, "Z") @ frame


def along_face(z, offset=0.0):
    """Panel frame coordinate along the face for a point at height z, `offset` in front."""
    t = math.radians(L.BASE_DRAFT_DEG[1])
    return (z + offset * math.sin(t)) / math.cos(t)


def _base_louvres(bm):
    """Recessed louvre pockets (dark bottom) crossed by slats, as drawn on p.53."""
    for sx in (-1, 1):
        x0, x1 = sorted(sx * v for v in L.REAR_LOUVRE_X)   # rear face, beside the connector plate
        _pocket(bm, 1, 1, (x0, -INF, L.REAR_LOUVRE_Z[0]), (x1, INF, L.REAR_LOUVRE_Z[1]))
        for z0, z1 in L.SIDE_LOUVRE_Z:                      # side faces, above and below the handle
            _pocket(bm, 0, sx, (-INF, -L.SIDE_LOUVRE_HALF_Y, z0), (INF, L.SIDE_LOUVRE_HALF_Y, z1))
    for sx in (-1, 1):
        x0, x1 = sorted(sx * v for v in L.REAR_LOUVRE_X)
        for z in _slat_heights(*L.REAR_LOUVRE_Z):
            y = L.base_face_half(z, 1)
            box(bm, (x0, y - LOUVRE_DEPTH, z - 0.0008), (x1, y - 0.0008, z + 0.0008), B_BODY)
        for z0, z1 in L.SIDE_LOUVRE_Z:
            for z in _slat_heights(z0, z1):
                x = L.base_face_half(z, 0)
                xa, xb = sorted((sx * (x - LOUVRE_DEPTH), sx * (x - 0.0008)))
                box(bm, (xa, -L.SIDE_LOUVRE_HALF_Y, z - 0.0008), (xb, L.SIDE_LOUVRE_HALF_Y, z + 0.0008), B_BODY)


def _pocket(bm, axis, sign, lo, hi):
    offset = -face_normal(axis, sign) * LOUVRE_DEPTH
    for f in recess_region(bm, on_face(axis, sign), lo, hi, offset):
        f.material_index = B_VENT


def _slat_heights(z0, z1, pitch=0.006):
    count = max(int((z1 - z0) / pitch), 1)
    return [z0 + (z1 - z0) * (k + 0.5) / count for k in range(count)]


def _base_screws(bm):
    """Screw axes along the face normals (drafted faces)."""
    tilt_y, tilt_x = 90 + L.BASE_DRAFT_DEG[1], 90 + L.BASE_DRAFT_DEG[0]
    for x, z in L.BASE_SCREWS_REAR:  # rear and front faces
        y = L.base_face_half(z, 1)
        screw_head(bm, placed(x, y, z, rot_x=-tilt_y), B_METAL)
        screw_head(bm, placed(x, -y, z, rot_x=tilt_y), B_METAL)
    for y, z in L.BASE_SCREWS_SIDE:  # both side faces
        x = L.base_face_half(z, 0)
        screw_head(bm, placed(x, y, z, rot_y=tilt_x), B_METAL)
        screw_head(bm, placed(-x, y, z, rot_y=-tilt_x), B_METAL)


def _bearing(bm, lod):
    radius, z_top, z_bottom = L.BEARING
    segments = {"low": 6, "default": 8, "high": 48}[lod]
    cylinder(bm, radius, z_bottom, z_top, segments, B_BODY, caps=(True, False))


def _handles(bm, lod):
    """Grip bar along Y on two posts; lower levels: one block per side."""
    h = L.HANDLE
    bar_t, post_w = 0.012, 0.018
    z = (h["z_bottom"], h["z_top"])
    for sx in (-1, 1):
        if lod != "high":
            _side_box(bm, sx, (h["inner_x"], h["outer_x"]), (-h["half_y"], h["half_y"]), z, skip_inner=True)
            continue
        _side_box(bm, sx, (h["outer_x"] - bar_t, h["outer_x"]), (-h["half_y"], h["half_y"]), z)
        for y0, y1 in ((-h["half_y"], -h["half_y"] + post_w), (h["half_y"] - post_w, h["half_y"])):
            _side_box(bm, sx, (h["inner_x"], h["outer_x"] - bar_t), (y0, y1), z, skip_inner=True)


def _side_box(bm, sx, x_range, y_range, z_range, skip_inner=False):
    x0, x1 = sorted(sx * v for v in x_range)
    skip = (("-x",) if sx > 0 else ("+x",)) if skip_inner else ()
    box(bm, (x0, y_range[0], z_range[0]), (x1, y_range[1], z_range[1]), B_BODY, skip=skip)


def _feet(bm, lod):
    r, h = L.FOOT_RADIUS, L.LEG_HEIGHT
    if lod == "low":  # one slab over the four feet: same top, 20 vertices
        fx = max(abs(x) for x, _ in L.FEET) + r
        fy = max(abs(y) for _, y in L.FEET) + r
        box(bm, (-fx, -fy, 0.0), (fx, fy, h), B_RUBBER, skip=("-z",))
        return
    for x, y in L.FEET:
        if lod == "default":
            cylinder(bm, r, 0.0, h, 6, B_RUBBER, transform=placed(x, y), caps=(False, True))
            continue
        # rubber pad holding the quarter-turn receptacle of the omega bracket
        profile = [(r, 0.0), (r, h - 0.0025), (r - 0.0025, h), (0.0085, h), (0.0085, h - 0.0015),
                   (0.0045, h - 0.0015), (0, h - 0.0015)]
        lathe(bm, profile, 32, [B_RUBBER] * 3 + [B_METAL] * 3, transform=placed(x, y))


def _plates(bm, lod):
    """Connector plate (rear) and display plate (front), parallel to their drafted faces."""
    high = lod == "high"
    _plate(bm, 1, L.REAR_PLATE, rounded=high)
    _plate(bm, -1, L.FRONT_PLATE, rounded=high)
    if high:
        _front_controls(bm)


def _plate(bm, sign, plate, rounded):
    half_x, top, bottom = plate
    s_top, s_bottom = along_face(top), along_face(bottom)
    centre, half_s = (s_top + s_bottom) / 2, (s_top - s_bottom) / 2
    corner = (0.004, 3) if rounded else (0.0, 0)
    outline = [(x, s + centre) for x, s in rounded_rect_points(half_x, half_s, *corner)]
    rounded_slab(bm, outline, -PLATE_EMBED, L.PLATE_PROUD, B_PANEL, transform=panel_frame(sign))


def _front_controls(bm):
    """Display window and six push buttons sunk into the front plate (photo): the plate
    face stays the -Y extreme at every level of detail."""
    plate_face, inward = on_face(1, -1, L.PLATE_PROUD), -face_normal(1, -1)
    for f in recess_region(bm, plate_face, (-0.021, -INF, -0.064), (0.021, INF, -0.026), inward * 0.0012):
        f.material_index = B_DISPLAY
    frame = panel_frame(-1)
    for z in (-0.019, -0.071):
        for x in (-0.014, 0.0, 0.014):
            recess_region(bm, plate_face, (x - 0.004, -INF, z - 0.0025), (x + 0.004, INF, z + 0.0025), inward * 0.0012)
            s = along_face(z, L.PLATE_PROUD)
            outline = [(px - x, ps + s) for px, ps in rounded_rect_points(0.0034, 0.0019, 0.0008, 2)]
            rounded_slab(bm, outline, L.PLATE_PROUD - 0.0012, L.PLATE_PROUD - 0.0003, B_RUBBER, transform=frame)


# ======================================================================= yoke
Y_BODY, Y_METAL, Y_VENT = range(3)


def yoke(bm, lod):
    y = L.YOKE
    lowered = SCREW_HEAD_H if lod == "high" else 0.0   # the screw heads restore the extremes
    outer_x, half_y = y["outer_x"] - lowered, y["half_y"] - lowered
    radius, steps = (0.004, 3) if lod == "high" else (0.0, 0)
    rounded_slab(bm, _yoke_outline(outer_x, lod), -half_y, half_y, Y_BODY, radius, steps)
    if lod == "high":
        _yoke_vents(bm, outer_x)
        _yoke_screws(bm, outer_x, half_y)


def _yoke_outline(outer_x, lod):
    """XZ contour, counter-clockwise from the right arm tip: outer faces, top corners,
    then the inner arc centred on the tilt axis."""
    y = L.YOKE
    inner_x, bottom, r_out, r_u = y["inner_x"], -y["height"], y["outer_radius"], y["u_radius"]
    arc_steps, u_steps = {"low": (1, 2), "default": (3, 8), "high": (12, 40)}[lod]
    f, fs = (0.006, 4) if lod == "high" else (0.0, 0)
    join = math.degrees(math.acos(inner_x / r_u))
    pts = _fillet(outer_x - f, bottom + f, f, -90, 0, fs)
    pts += arc(outer_x - r_out, -r_out, r_out, 0, 90, arc_steps)
    pts += arc(-outer_x + r_out, -r_out, r_out, 90, 180, arc_steps)
    pts += _fillet(-outer_x + f, bottom + f, f, 180, 270, fs)
    pts += _fillet(-inner_x - f, bottom + f, f, 270, 360, fs)
    pts += arc(0.0, L.HEAD_OFFSET_Z, r_u, 180 - join, join, u_steps)
    pts += _fillet(inner_x + f, bottom + f, f, 180, 270, fs)
    return pts


def _fillet(cx, cz, radius, a0, a1, steps):
    return arc(cx, cz, radius, a0, a1, steps) if radius else [(cx, cz)]


def _yoke_vents(bm, outer_x):
    v = L.YOKE_VENTS
    z0, z1 = (-L.YOKE["height"] + d for d in v["from_tip"])
    first = -(v["count"] - 1) * v["pitch"] / 2
    for sx in (-1, 1):
        def on_arm(f, sx=sx):
            return abs(f.normal.x) > 0.99 and f.calc_center_median().x * sx > outer_x - 0.0005
        for k in range(v["count"]):
            yc = first + k * v["pitch"]
            lo, hi = (-INF, yc - v["width"] / 2, z0), (INF, yc + v["width"] / 2, z1)
            for f in recess_region(bm, on_arm, lo, hi, Vector((-sx * 0.003, 0, 0))):
                f.material_index = Y_VENT


def _yoke_screws(bm, outer_x, half_y):
    for x, z in L.YOKE_SCREWS_FACE:  # crossbar, rear (+Y) and front (-Y) faces
        screw_head(bm, placed(x, half_y, z, rot_x=-90), Y_METAL)
        screw_head(bm, placed(x, -half_y, z, rot_x=90), Y_METAL)
    for y, z in L.YOKE_SCREWS_ARM:  # side covers of both arms
        screw_head(bm, placed(outer_x, y, z, rot_y=90), Y_METAL)
        screw_head(bm, placed(-outer_x, y, z, rot_y=-90), Y_METAL)


# ======================================================================= head
H_BODY, H_FRONT, H_GRILLE, H_PANEL, H_VENT, H_METAL = range(6)
BACK_BANDS = {"low": [H_PANEL], "default": [H_PANEL, H_GRILLE], "high": [H_PANEL, H_PANEL, H_GRILLE]}


def head(bm, lod):
    profile, mats = _head_profile(lod)
    lathe(bm, profile, ROUND[lod], mats)
    _hubs(bm, lod)
    if lod == "high":
        bm.normal_update()
        _head_vents(bm)
        _honeycomb(bm)
        _rear_grille(bm)
        for x, y in L.HEAD_REAR_SCREWS:
            _rear_screw(bm, x, y)


def _head_profile(lod):
    """(r, z) profile from the front centre to the rear centre and the material of each
    band: front plate, bezel, side, rear rounding, cone, then flat ring and fan grille."""
    h = L.HEAD
    r, front_z, plate_z, bezel = h["radius"], h["front_z"], h["plate_z"], h["bezel_r"]
    rc, zc, rr, end = h["rear_round"]
    cone_end, grille, rear_z = h["cone_end_r"], h["grille_r"], h["rear_z"]
    front = [(0, plate_z), (bezel, plate_z), (bezel, front_z)]
    if lod == "high":
        lip = [(0.130, front_z)] + arc(0.130, front_z + 0.0075, 0.0075, -90, 0, 4)[1:]
        side = [(r, z) for band in L.HEAD_VENT_BANDS for z in band]
        rear = arc(rc, zc, rr, 0, end, 6)
        back = [(cone_end, rear_z), (grille, rear_z), (grille, rear_z - 0.0025), (0, rear_z - 0.0025)]
    elif lod == "default":
        lip, side, rear = [(r, front_z + 0.0035)], [], arc(rc, zc, rr, 0, end, 2)
        back = [(cone_end, rear_z), (grille, rear_z), (0, rear_z)]
    else:
        lip, side, rear = [(r, front_z + 0.004)], [], [(r, zc)]
        back = [(cone_end, rear_z), (0, rear_z)]
    profile = front + lip + side + rear + back
    back_mats = BACK_BANDS[lod]
    mats = [H_FRONT] + [H_BODY] * (len(profile) - 2 - len(back_mats)) + back_mats
    return profile, mats


def _hubs(bm, lod):
    h = L.HEAD
    segments = {"low": 4, "default": 6, "high": 32}[lod]
    for sx in (-1, 1):
        x0, x1 = sorted(sx * v for v in h["hub_x"])
        cylinder(bm, h["hub_r"], x0, x1, segments, H_BODY, transform=placed(rot_y=90),
                 caps=(sx < 0, sx > 0))


def _head_vents(bm):
    radius = L.HEAD["radius"]

    def is_vent(f):
        c = f.calc_center_median()
        if math.hypot(c.x, c.y) < radius - 0.001:
            return False
        if not any(z0 < c.z < z1 for z0, z1 in L.HEAD_VENT_BANDS):
            return False
        a = math.degrees(math.atan2(c.y, c.x)) % 180
        a = min(a, 180 - a)  # fold the four quadrants onto 0-90 degrees from the tilt axis
        return any(a0 < a < a1 for a0, a1 in L.HEAD_VENT_ARCS)

    def inward(co):
        return -Vector((co.x, co.y, 0.0)).normalized() * 0.003

    for f in recess_faces(bm, [f for f in bm.faces if is_vent(f)], inward):
        f.material_index = H_VENT


def _honeycomb(bm):
    """Hexagonal walls (3 mm) around each lens, from the front plate to the bezel plane."""
    plate_z, front_z = L.HEAD["plate_z"], L.HEAD["front_z"]
    for n in range(1, L.PIXEL_COUNT + 1):
        x, y, phi = L.pixel_position(n)
        rings = []
        for radius, z in ((0.0318, plate_z), (0.0318, front_z), (0.0298, front_z), (0.0298, plate_z)):
            pts = circle_points(radius, 6, math.radians(30) + phi)
            rings.append([bm.verts.new((x + px, y + py, z)) for px, py in pts])
        for a, b in zip(rings, rings[1:] + rings[:1]):
            quad_strip(bm, a, b, H_PANEL)


def _rear_grille(bm):
    """Crossed bars over the recessed fan grille."""
    h = L.HEAD
    radius, z_top = h["grille_r"] - 0.001, h["rear_z"] - 0.0025
    for k in range(-9, 10):
        offset = k * 0.006
        half = math.sqrt(max(radius ** 2 - offset ** 2, 0.0))
        if half < 0.004:
            continue
        box(bm, (-half, offset - 0.0006, z_top), (half, offset + 0.0006, z_top + 0.0008), H_GRILLE)
        box(bm, (offset - 0.0006, -half, z_top + 0.0008), (offset + 0.0006, half, z_top + 0.0016), H_GRILLE)


def _rear_screw(bm, x, y):
    """Screw on the rear cone, its axis along the cone normal."""
    h = L.HEAD
    rc, zc, rr, end = h["rear_round"]
    r0 = rc + rr * math.cos(math.radians(end))
    z0 = zc + rr * math.sin(math.radians(end))
    r1, z1 = h["cone_end_r"], h["rear_z"]
    z = z0 + (math.hypot(x, y) - r0) * (z1 - z0) / (r1 - r0)
    tilt = math.degrees(math.atan2(z1 - z0, r0 - r1))
    screw_head(bm, placed(x, y, z, rot_y=tilt, rot_z=math.degrees(math.atan2(y, x))), H_METAL)


# ====================================================================== pixel
def pixel(bm, lod):
    """Hexagonal lens, front face at z = 0 (beam toward -Z), corners on +/-Y."""
    r, depth = L.PIXEL_LENS_R, L.PIXEL_DEPTH
    hexagon = circle_points(r, 6, math.radians(30))
    if lod == "low":  # front diamond and an apex behind: same extents, 5 vertices
        half_x = r * math.cos(math.radians(30))
        front = [bm.verts.new(p) for p in ((half_x, 0, 0), (0, r, 0), (-half_x, 0, 0), (0, -r, 0))]
        apex = bm.verts.new((0, 0, depth))
        bm.faces.new(front)
        for i in range(4):
            bm.faces.new((front[i], apex, front[i - 1]))
        return
    sections = [(0.0, hexagon), (depth, hexagon)]
    if lod == "high":  # chamfered front edge
        sections = [(0.0, circle_points(r - 0.0015, 6, math.radians(30))), (0.0015, hexagon), (depth, hexagon)]
    loft(bm, sections, 0, cap_first=True, cap_last=False)


# ============================================================== omega bracket
def omega_bracket(bm, lod):
    """Mounting bracket (box contents): length along Y, contact plane at z = 0,
    raised centre toward +Z where the clamp is bolted (manual p.6)."""
    h, half_l, half_w = L.BRACKET_HEIGHT, L.BRACKET_HALF_LENGTH, L.BRACKET_HALF_WIDTH
    t = 0.004  # sheet thickness
    if lod == "low":
        box(bm, (-half_w, -half_l, 0.0), (half_w, half_l, h), 0)
        return
    if lod == "default":
        outline = [(-half_l, 0), (half_l, 0), (half_l, t), (0.045, t), (0.045, h), (-0.045, h),
                   (-0.045, t), (-half_l, t)]
    else:
        outline = [(-half_l, 0), (-0.050, 0), (-0.042, h - t), (0.042, h - t), (0.050, 0), (half_l, 0),
                   (half_l, t), (0.053, t), (0.045, h), (-0.045, h), (-0.053, t), (-half_l, t)]
    along_y = placed(rot_z=90)
    rounded_slab(bm, outline, -half_w, half_w, 0, transform=along_y)
    if lod == "high":  # quarter-turn fasteners that lock into the feet
        for y in (-0.075, 0.075):
            move = along_y @ placed(y, 0, 0)
            lathe(bm, [(0.009, t - 0.0005), (0.009, t + 0.002), (0.0075, t + 0.0035), (0, t + 0.0035)],
                  24, [0, 0, 0], transform=move)
            box(bm, (-0.0015, -0.007, t + 0.0035), (0.0015, 0.007, t + 0.0075), 0, transform=move)


PARTS = {  # GDTF Model name -> (builder, material slots)
    "Base": (base, BASE_MATERIALS),
    "Yoke": (yoke, YOKE_MATERIALS),
    "Head": (head, HEAD_MATERIALS),
    "Pixel": (pixel, PIXEL_MATERIALS),
    "Omega bracket": (omega_bracket, BRACKET_MATERIALS),
}

SHARP_OVERRIDES = {("Pixel", "default"): 61.0}   # smooth hexagon sides: 18 vertices
# Thumbnail and previews: standing on its feet, head tilted to face the camera
THUMBNAIL = dict(axes={"Yoke": ("Z", 0.0), "Head": ("X", -90.0)}, standing=True,
                 leg_height=L.LEG_HEIGHT, direction=(0.35, -1.0, 0.25))
