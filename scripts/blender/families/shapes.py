"""Main volumes shared by the families: rounded block, drum (revolved housing), U bracket
(yoke or stirrup), lenses and reflector cups.

Every builder appends to a bmesh, takes a plain dict `spec` from fixture/layout.py and a
level of detail ("low" / "default" / "high"), and keeps the SAME bounding box at every
level: GDTF scales each mesh file to the Model size, so an extreme must be a surface
present at all three levels. Circles use multiples of 4 segments starting on +X, so
their extremes fall on vertices.
"""
import math

from mesh_kit import arc, circle_points, lathe, loft, recess_faces, rounded_rect_points, rounded_slab
from mathutils import Vector

ROUND = {"low": 8, "default": 16, "high": 48}
LENS_ROUND = {"low": 4, "default": 12, "high": 48}
CORNER_STEPS = {"low": 0, "default": 2, "high": 5}
ARC_STEPS = {"low": 2, "default": 4, "high": 12}     # even: the middle point is an extreme
EDGE_ROUND = 0.003                                    # rounded slab edges, high level only
VENT_DEPTH = 0.003


# ---------------------------------------------------------------- rounded block
def block(bm, half_x, half_y, z0, z1, mat, radius=0.0, lod="default"):
    """Box from z0 to z1 (z0 < z1) with its vertical edges rounded (plan view)."""
    steps = CORNER_STEPS[lod] if radius else 0
    pts = rounded_rect_points(half_x, half_y, radius, steps)
    loft(bm, [(z0, pts), (z1, pts)], mat)


# ------------------------------------------------------------------------ drum
def _drum_front(spec, lod):
    r, zf = spec["radius"], spec["front_z"]
    if lod == "low":
        return [(0, zf), (r, zf)]
    bezel, recess = spec.get("bezel_r", 0.9 * r), spec.get("recess", 0.003)
    return [(0, zf + recess), (bezel, zf + recess), (bezel, zf), (r, zf)]


def _drum_rear(spec):
    r, zr = spec["radius"], spec["rear_z"]
    rear_r, taper = spec.get("rear_r", r), spec.get("taper", 0.0)
    if not taper:
        return [(r, zr), (0, zr)]
    return [(r, zr - taper), (rear_r, zr), (0, zr)]


def drum_profile(spec, lod):
    """(r, z) points front centre -> rear centre, and the material of each band:
    front (0), side (1), rear (2). High level: one point per vent band edge."""
    front, rear = _drum_front(spec, lod), _drum_rear(spec)
    side = [(spec["radius"], z) for band in spec.get("vents", ()) for z in band] if lod == "high" else []
    profile = front + side + rear
    mats = [0] * (len(front) - 1) + [1] * (len(side) + 1) + [2] * (len(rear) - 1)
    return profile, mats


def drum(bm, spec, lod, mats=(0, 1, 2), vent_mat=None):
    """Revolved housing along Z: front at spec front_z (toward -Z), rear at rear_z.
    spec: radius, front_z, rear_z; optional bezel_r, recess (lens plate set back),
    rear_r + taper (rear cone), vents [(z0, z1)] + vent_arcs [(a0, a1)] degrees from +X,
    mirrored in the four quadrants (high level, recessed by VENT_DEPTH)."""
    profile, bands = drum_profile(spec, lod)
    lathe(bm, profile, ROUND[lod], [mats[b] for b in bands])
    if lod == "high" and spec.get("vents") and vent_mat is not None:
        _drum_vents(bm, spec, vent_mat)


def _drum_vents(bm, spec, mat):
    radius, arcs = spec["radius"], spec.get("vent_arcs", [(15, 75)])

    def is_vent(f):
        c = f.calc_center_median()
        if math.hypot(c.x, c.y) < radius - 0.001 or not any(z0 < c.z < z1 for z0, z1 in spec["vents"]):
            return False
        a = math.degrees(math.atan2(c.y, c.x)) % 180
        return any(a0 < min(a, 180 - a) < a1 for a0, a1 in arcs)

    bm.normal_update()
    inward = lambda co: -Vector((co.x, co.y, 0.0)).normalized() * VENT_DEPTH  # noqa: E731
    for f in recess_faces(bm, [f for f in bm.faces if is_vent(f)], inward):
        f.material_index = mat


# ------------------------------------------------------------------- U bracket
def u_outline(spec, lod):
    """XZ outline, counter-clockwise: right arm tip, top corners, left arm tip, crossbar."""
    outer, arm, top = spec["outer_x"], spec["arm"], spec["top"]
    bottom, corner = spec["pivot_z"] - spec["below"], spec.get("corner", 0.0)
    steps = 0 if lod == "low" else ARC_STEPS[lod]
    centre = outer - arm / 2
    right = arc(centre, bottom + arm / 2, arm / 2, 180, 360, steps) if steps else [(outer - arm, bottom), (outer, bottom)]
    left = arc(-centre, bottom + arm / 2, arm / 2, 180, 360, steps) if steps else [(-outer, bottom), (-outer + arm, bottom)]
    if steps and corner:
        top_side = arc(outer - corner, -corner, corner, 0, 90, steps) + arc(-outer + corner, -corner, corner, 90, 180, steps)
    else:
        top_side = [(outer, 0.0), (-outer, 0.0)]
    return right + top_side + left + [(-outer + arm, -top), (outer - arm, -top)]


def u_bracket(bm, spec, lod, mat=0):
    """Yoke of a moving head or stirrup of a fixed fixture: crossbar on top (z 0 to -top),
    two arms down past the pivot. spec: outer_x, arm (arm width along X), half_y,
    top, pivot_z (< 0), below (arm length under the pivot), optional corner radius."""
    radius = min(EDGE_ROUND, spec["arm"] / 4, spec["half_y"] / 2) if lod == "high" else 0.0
    rounded_slab(bm, u_outline(spec, lod), -spec["half_y"], spec["half_y"], mat, radius, 3 if radius else 0)


# ----------------------------------------------------------------------- lenses
def lens(bm, spec, lod, mat=0):
    """Emitting face at z = 0 (beam toward -Z), body toward +Z up to spec depth.
    spec shape: "round" (radius, optional fresnel ring count), "hex" (radius, corners on
    +/-Y) or "rect" (half_x, half_y)."""
    {"round": _round_lens, "hex": _hex_lens, "rect": _rect_lens}[spec.get("shape", "round")](bm, spec, lod, mat)


def _diamond(bm, half_x, half_y, depth, mat):
    """Lowest level of a lens: front diamond on the axes and an apex behind (5 vertices)."""
    front = [bm.verts.new(p) for p in ((half_x, 0, 0), (0, half_y, 0), (-half_x, 0, 0), (0, -half_y, 0))]
    apex = bm.verts.new((0, 0, depth))
    bm.faces.new(front).material_index = mat
    for i in range(4):
        bm.faces.new((front[i], apex, front[i - 1])).material_index = mat


def _fresnel_front(radius, rings, step):
    """Sawtooth rings set back by `step`: the front plane z = 0 stays the extreme."""
    pts = [(0, 0.0)]
    for k in range(1, rings + 1):
        r = radius * k / (rings + 1)
        pts += [(r, step), (r, 0.0)]
    return pts + [(radius, step)]


def _round_lens(bm, spec, lod, mat):
    r, depth = spec["radius"], spec.get("depth", 0.004)
    if lod == "low":
        _diamond(bm, r, r, depth, mat)
        return
    if lod == "high" and spec.get("fresnel"):
        front = _fresnel_front(r, spec["fresnel"], min(0.0015, depth / 2))
    elif lod == "high":
        front = [(0, 0.0), (r - 0.0015, 0.0), (r, 0.0015)]
    else:
        front = [(0, 0.0), (r, 0.0)]
    profile = front + [(r, depth)]
    segments = (spec.get("segments") or LENS_ROUND)[lod]   # e.g. {"default": 8, "high": 24} for many pixels
    lathe(bm, profile, segments, [mat] * (len(profile) - 1))


def _hex_lens(bm, spec, lod, mat):
    r, depth = spec["radius"], spec.get("depth", 0.004)
    if lod == "low":
        _diamond(bm, r * math.cos(math.radians(30)), r, depth, mat)
        return
    hexagon = circle_points(r, 6, math.radians(30))
    sections = [(0.0, hexagon), (depth, hexagon)]
    if lod == "high":
        sections = [(0.0, circle_points(r - 0.0015, 6, math.radians(30))), (0.0015, hexagon), (depth, hexagon)]
    loft(bm, sections, mat, cap_first=True, cap_last=False)


def _rect_lens(bm, spec, lod, mat):
    hx, hy, depth = spec["half_x"], spec["half_y"], spec.get("depth", 0.004)
    outline = rounded_rect_points(hx, hy, 0.0, 0)
    sections = [(0.0, outline), (depth, outline)]
    if lod == "high":
        inset = min(0.0015, hx / 4, hy / 4)
        sections = [(0.0, rounded_rect_points(hx - inset, hy - inset, 0.0, 0)), (inset, outline), (depth, outline)]
    loft(bm, sections, mat, cap_first=True, cap_last=False)


def cup(bm, spec, lod, mats=(0, 1)):
    """Reflector cup (blinder / PAR cell): rim at z = 0, cone to the lamp at spec depth.
    mats: reflector, lamp. High level: a lamp dome inside the cup."""
    r, depth, lamp = spec["radius"], spec.get("depth", 0.04), spec.get("lamp_r", 0.3 * spec["radius"])
    if lod == "low":
        _diamond(bm, r, r, depth, mats[0])
        return
    lathe(bm, [(r, 0.0), (lamp, depth), (0, depth)], ROUND[lod], [mats[0], mats[1]])
    if lod == "high":   # lamp dome, inside the cup
        dome_r = 0.9 * lamp
        dome = [(0, depth - dome_r)] + arc(0, depth, dome_r, -90, 0, 6)[1:]
        lathe(bm, dome, 24, [mats[1]] * (len(dome) - 1))
