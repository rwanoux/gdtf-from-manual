"""Generic bmesh building blocks for GDTF fixture models (metres, Z up, GDTF axes).

Every builder appends geometry to a bmesh and returns nothing; material slots are
plain indices resolved by the caller. No dependency on a given fixture: reusable.
"""
import math

import bmesh
from mathutils import Matrix, Vector


def quad_strip(bm, ring_a, ring_b, mat, closed=True):
    count = len(ring_a)
    for i in range(count if closed else count - 1):
        j = (i + 1) % count
        bm.faces.new((ring_a[i], ring_a[j], ring_b[j], ring_b[i])).material_index = mat


def cap(bm, ring, mat, flip=False):
    face = bm.faces.new(list(reversed(ring)) if flip else ring)
    face.material_index = mat
    return face


def circle_points(radius, segments, start=0.0):
    return [(radius * math.cos(start + 2 * math.pi * s / segments),
             radius * math.sin(start + 2 * math.pi * s / segments)) for s in range(segments)]


def rounded_rect_points(hx, hy, radius, corner_steps):
    """Closed outline of a rectangle (half sizes hx, hy) with rounded corners, CCW."""
    radius = min(radius, hx, hy)
    if radius <= 0 or corner_steps == 0:
        return [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    pts = []
    centres = ((hx - radius, -hy + radius, -90), (hx - radius, hy - radius, 0),
               (-hx + radius, hy - radius, 90), (-hx + radius, -hy + radius, 180))
    for cx, cy, a0 in centres:
        for k in range(corner_steps + 1):
            a = math.radians(a0 + 90 * k / corner_steps)
            pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    return pts


def loft(bm, sections, mat, cap_first=True, cap_last=True, transform=None):
    """sections = [(z, [(x, y), ...]), ...] same point count each; rings joined by quads."""
    rings = []
    for z, pts in sections:
        rings.append([bm.verts.new(_apply(transform, (x, y, z))) for x, y in pts])
    for a, b in zip(rings, rings[1:]):
        quad_strip(bm, a, b, mat)
    if cap_first:
        cap(bm, rings[0], mat, flip=True)
    if cap_last:
        cap(bm, rings[-1], mat)
    return rings


def lathe(bm, profile, segments, mats, transform=None):
    """Revolve (r, z) points around Z; r == 0 ends become fans. mats[k] = band k material."""
    rings = []
    for r, z in profile:
        if r == 0:
            rings.append(bm.verts.new(_apply(transform, (0.0, 0.0, z))))
        else:
            rings.append([bm.verts.new(_apply(transform, (x, y, z)))
                          for x, y in circle_points(r, segments)])
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        if isinstance(a, list) and isinstance(b, list):
            quad_strip(bm, a, b, mats[k])
            continue
        centre, ring = (a, b) if not isinstance(a, list) else (b, a)
        for i in range(segments):
            j = (i + 1) % segments
            tri = (centre, ring[j], ring[i]) if not isinstance(a, list) else (centre, ring[i], ring[j])
            bm.faces.new(tri).material_index = mats[k]


def box(bm, lo, hi, mat, transform=None, skip=()):
    """Axis-aligned box from corner lo to hi; skip = face names among -x +x -y +y -z +z."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    v = [bm.verts.new(_apply(transform, p)) for p in
         ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
          (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    faces = {"-z": (0, 3, 2, 1), "+z": (4, 5, 6, 7), "-y": (0, 1, 5, 4),
             "+y": (2, 3, 7, 6), "-x": (3, 0, 4, 7), "+x": (1, 2, 6, 5)}
    for name, idx in faces.items():
        if name not in skip:
            bm.faces.new([v[i] for i in idx]).material_index = mat


def cylinder(bm, radius, z0, z1, segments, mat, transform=None, caps=(True, True)):
    pts = circle_points(radius, segments)
    loft(bm, [(z0, pts), (z1, pts)], mat, caps[0], caps[1], transform)


def extrude_xz(bm, outline, y0, y1, mat, transform=None):
    """Closed polygon in the XZ plane extruded along Y (ngon caps)."""
    front = [bm.verts.new(_apply(transform, (x, y0, z))) for x, z in outline]
    back = [bm.verts.new(_apply(transform, (x, y1, z))) for x, z in outline]
    quad_strip(bm, front, back, mat)
    cap(bm, front, mat)
    cap(bm, back, mat, flip=True)


def tube_along(bm, path, radius, segments, mat, transform=None):
    """Sweep a circle along an open polyline path [(x, y, z), ...] (handles, cables)."""
    rings = []
    for i, p in enumerate(path):
        p = Vector(p)
        prev_p = Vector(path[max(i - 1, 0)])
        next_p = Vector(path[min(i + 1, len(path) - 1)])
        tangent = (next_p - prev_p).normalized()
        side = tangent.orthogonal().normalized()
        up = tangent.cross(side)
        ring = []
        for x, y in circle_points(radius, segments):
            ring.append(bm.verts.new(_apply(transform, tuple(p + side * x + up * y))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        quad_strip(bm, a, b, mat)
    cap(bm, rings[0], mat, flip=True)
    cap(bm, rings[-1], mat)


def arc(cx, cy, radius, a0, a1, steps):
    return [(cx + radius * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
             cy + radius * math.sin(math.radians(a0 + (a1 - a0) * i / steps)))
            for i in range(steps + 1)]


def placed(x=0.0, y=0.0, z=0.0, rot_x=0.0, rot_y=0.0, rot_z=0.0):
    """Transform matrix: rotations in degrees (X, then Y, then Z), then translation."""
    rot = (Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Rotation(math.radians(rot_y), 4, "Y")
           @ Matrix.Rotation(math.radians(rot_x), 4, "X"))
    return Matrix.Translation((x, y, z)) @ rot


def _apply(transform, point):
    return tuple(transform @ Vector(point)) if transform is not None else point


# ------------------------------------------------------------ outlines and slabs
def signed_area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def offset_outline(pts, inset):
    """Closed 2D outline moved inward by `inset` (mitred corners, mitre capped at 3x inset)."""
    ccw = signed_area(pts) > 0
    count = len(pts)
    moved = []
    for i in range(count):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % count])
        n1, n2 = _inward(p1 - p0, ccw), _inward(p2 - p1, ccw)
        mitre = n1 + n2 if (n1 + n2).length > 1e-9 else n1
        mitre.normalize()
        scale = min(1.0 / max(mitre.dot(n1), 1e-6), 3.0)
        moved.append(tuple(p1 + mitre * inset * scale))
    return moved


def _inward(direction, ccw):
    d = direction.normalized()
    return Vector((-d.y, d.x)) if ccw else Vector((d.y, -d.x))


def rounded_slab(bm, outline_xz, y0, y1, mat, radius=0.0, steps=0, rounded=(True, True), transform=None):
    """Closed XZ outline extruded from y0 to y1. Faces flagged in `rounded` get every edge
    rounded (quarter circle of `radius`, `steps` segments). Returns the rings of vertices."""
    sign = 1.0 if y1 > y0 else -1.0
    quarter = [math.radians(90 * k / steps) for k in range(steps + 1)] if radius and steps else []

    def end(y_face, direction, is_rounded):
        if not (is_rounded and quarter):
            return [(y_face, 0.0)]
        return [(y_face + direction * radius * (1 - math.cos(t)), radius * (1 - math.sin(t))) for t in quarter]

    sections = end(y0, sign, rounded[0]) + list(reversed(end(y1, -sign, rounded[1])))
    rings = []
    for y, inset in sections:
        pts = offset_outline(outline_xz, inset) if inset > 0 else outline_xz
        rings.append([bm.verts.new(_apply(transform, (x, y, z))) for x, z in pts])
    for a, b in zip(rings, rings[1:]):
        quad_strip(bm, a, b, mat)
    cap(bm, rings[0], mat)
    cap(bm, rings[-1], mat, flip=True)
    return rings


# ------------------------------------------------------- recesses (vents, slots)
def recess_faces(bm, faces, offset):
    """Push faces into the solid with side walls. offset: Vector, or function(co) -> Vector.
    Returns the recessed faces (the bottoms), for instance to give them a darker material."""
    if not faces:
        return []
    result = bmesh.ops.extrude_face_region(bm, geom=faces)
    leftovers = [f for f in faces if f.is_valid]
    if leftovers:  # the original faces would cover the recess
        bmesh.ops.delete(bm, geom=leftovers, context="FACES_ONLY")
    moved = [g for g in result["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in moved:
        v.co += offset(v.co.copy()) if callable(offset) else offset
    moved_set = set(moved)
    touched = {f for v in moved for f in v.link_faces}
    return [f for f in touched if all(u in moved_set for u in f.verts)]


def recess_region(bm, on_face, lo, hi, offset):
    """Cut the faces accepted by on_face(face) along the axis planes of the box lo..hi
    (an infinite bound skips that plane), then recess the faces whose centre is inside."""
    for axis in range(3):
        for value in (lo[axis], hi[axis]):
            if not math.isinf(value):
                _bisect(bm, on_face, axis, value)
    bm.normal_update()
    inside = [f for f in bm.faces if on_face(f) and _in_box(f.calc_center_median(), lo, hi)]
    return recess_faces(bm, inside, offset)


def _bisect(bm, on_face, axis, value):
    bm.normal_update()
    faces = [f for f in bm.faces if on_face(f)]
    edges = {e for f in faces for e in f.edges}
    verts = {v for f in faces for v in f.verts}
    plane_co, plane_no = Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.0, 0.0))
    plane_co[axis], plane_no[axis] = value, 1.0
    bmesh.ops.bisect_plane(bm, geom=faces + list(edges) + list(verts), plane_co=plane_co,
                           plane_no=plane_no, dist=1e-7)


def _in_box(co, lo, hi):
    return all(lo[i] < co[i] < hi[i] for i in range(3))


# ------------------------------------------------------------------ small parts
SCREW_HEAD_H = 0.0006  # button head height above the surface


def screw_head(bm, transform, mat, radius=0.003, segments=12):
    """Button head along local +Z, base sunk 0.3 mm into the surface at z = 0."""
    profile = [(radius, -0.0003), (radius, 0.0002), (radius * 0.8, SCREW_HEAD_H), (0, SCREW_HEAD_H)]
    lathe(bm, profile, segments, [mat] * 3, transform=transform)


def finish(bm, merge=1e-6):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
