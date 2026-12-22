"""Small parts shared by the families: feet, side handles, pivot knobs and hubs, bearing,
omega (truss clamp) bracket, recessed vent slots. Same rules as shapes.py: plain dict
specs from fixture/layout.py, the same bounding box at every level of detail.
"""
import math

from mesh_kit import box, cylinder, lathe, placed, recess_region, rounded_slab
from mathutils import Vector

INF = math.inf
SMALL_ROUND = {"low": 4, "default": 8, "high": 24}
FOOT_ROUND = {"default": 8, "high": 24}


def feet(bm, spec, lod, mat=0):
    """Rubber feet on the base plate, z from 0 to spec height (+Z: the floor side when
    the fixture stands). spec: points [(x, y)], radius, height. Low: one slab over all."""
    r, h = spec["radius"], spec["height"]
    if lod == "low":
        fx = max(abs(x) for x, _ in spec["points"]) + r
        fy = max(abs(y) for _, y in spec["points"]) + r
        box(bm, (-fx, -fy, 0.0), (fx, fy, h), mat, skip=("-z",))
        return
    for x, y in spec["points"]:
        if lod == "default":
            cylinder(bm, r, 0.0, h, FOOT_ROUND[lod], mat, transform=placed(x, y), caps=(False, True))
            continue
        profile = [(r, 0.0), (r, h - 0.002), (r - 0.002, h), (0, h)]
        lathe(bm, profile, FOOT_ROUND[lod], [mat] * 3, transform=placed(x, y))


def side_handles(bm, spec, lod, mat=0):
    """A grip on each side (+/-X): one block per side below the high level, a bar on two
    posts at the high level. spec: outer_x, inner_x, half_y, z_top, z_bottom."""
    bar_t, post_w = min(0.012, (spec["outer_x"] - spec["inner_x"]) / 3), 0.018
    z = (spec["z_bottom"], spec["z_top"])
    for sx in (-1, 1):
        if lod != "high":
            _side_box(bm, sx, (spec["inner_x"], spec["outer_x"]), (-spec["half_y"], spec["half_y"]), z, mat)
            continue
        _side_box(bm, sx, (spec["outer_x"] - bar_t, spec["outer_x"]), (-spec["half_y"], spec["half_y"]), z, mat)
        for y0, y1 in ((-spec["half_y"], -spec["half_y"] + post_w), (spec["half_y"] - post_w, spec["half_y"])):
            _side_box(bm, sx, (spec["inner_x"], spec["outer_x"] - bar_t), (y0, y1), z, mat)


def _side_box(bm, sx, x_range, y_range, z_range, mat):
    x0, x1 = sorted(sx * v for v in x_range)
    box(bm, (x0, y_range[0], z_range[0]), (x1, y_range[1], z_range[1]), mat, skip=(("-x",) if sx > 0 else ("+x",)))


def pivot_discs(bm, x_from, x_to, z, radius, lod, mat=0, grip=False):
    """A disc on each side, along X from |x_from| to |x_to| at height z: tilt hubs of a
    moving head, tilt lock knobs of a stirrup (grip = knurled cap at the high level)."""
    segments = SMALL_ROUND[lod] if radius < 0.02 else {"low": 4, "default": 12, "high": 32}[lod]
    for sx in (-1, 1):
        x0, x1 = sorted((sx * x_from, sx * x_to))
        if lod == "high" and grip:
            outer = x1 if sx > 0 else x0
            inner = x0 if sx > 0 else x1
            profile = [(radius * 0.6, inner), (radius, inner + sx * 0.004), (radius, outer - sx * 0.002),
                       (radius - 0.002, outer), (0, outer)]
            lathe(bm, profile, segments, [mat] * 4, transform=placed(0, 0, z, rot_y=90))
            continue
        cylinder(bm, radius, x0, x1, segments, mat, transform=placed(0, 0, z, rot_y=90), caps=(sx < 0, sx > 0))


def bearing(bm, spec, lod, mat=0):
    """Pan bearing neck under the base: spec radius, z_top, z_bottom (z_bottom < z_top)."""
    segments = {"low": 8, "default": 12, "high": 48}[lod]
    cylinder(bm, spec["radius"], spec["z_bottom"], spec["z_top"], segments, mat, caps=(True, False))


def omega(bm, spec, lod, mat=0):
    """Omega bracket (truss clamp adapter): length along Y, contact plane at z = 0,
    raised centre toward +Z where the clamp bolts. spec: half_length, half_width, height."""
    h, half_l, half_w, t = spec["height"], spec["half_length"], spec["half_width"], 0.004
    if lod == "low":
        box(bm, (-half_w, -half_l, 0.0), (half_w, half_l, h), mat)
        return
    mid = min(0.045, half_l / 2)
    if lod == "default":
        outline = [(-half_l, 0), (half_l, 0), (half_l, t), (mid, t), (mid, h), (-mid, h), (-mid, t), (-half_l, t)]
    else:
        foot = mid + 0.008
        outline = [(-half_l, 0), (-foot, 0), (-mid + 0.003, h - t), (mid - 0.003, h - t), (foot, 0), (half_l, 0),
                   (half_l, t), (foot + 0.003, t), (mid, h), (-mid, h), (-foot - 0.003, t), (-half_l, t)]
    rounded_slab(bm, outline, -half_w, half_w, mat, transform=placed(rot_z=90))


def face_slots(bm, axis, sign, plane, lo, hi, count, along, mat, depth=0.003, fill=0.5):
    """`count` recessed slots on the flat face whose outward normal is +/-axis (sign) at
    coordinate `plane`, spread along axis `along` inside lo..hi (high level vents).
    Call it right after the volume it cuts, before parts that touch that face."""
    def on_face(f):
        return f.normal[axis] * sign > 0.99 and abs(f.calc_center_median()[axis] - plane) < 5e-4

    offset = Vector((0.0, 0.0, 0.0))
    offset[axis] = -sign * depth
    pitch = (hi[along] - lo[along]) / count
    for k in range(count):
        slot_lo, slot_hi = list(lo), list(hi)
        slot_lo[axis], slot_hi[axis] = -INF, INF
        slot_lo[along] = lo[along] + pitch * (k + (1 - fill) / 2)
        slot_hi[along] = slot_lo[along] + pitch * fill
        for f in recess_region(bm, on_face, slot_lo, slot_hi, offset):
            f.material_index = mat
