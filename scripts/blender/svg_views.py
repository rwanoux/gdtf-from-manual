"""2D symbols of GDTF models (DIN SPEC 15800, "Models"): top, front and side views, 1:1 in mm.

Hidden lines by the painter's algorithm: front-facing polygons from far to near, each one
filled with #C8C8C8 (the colour any software may replace) and stroked on its feature edges
(silhouette, open borders, edges sharper than 35 degrees); nearer polygons cover the rest.
The viewBox starts at the top left of the bounding box; the model origin sits at the
offset returned by `view_box` (SVGOffsetX/Y, SVGFrontOffsetX/Y, SVGSideOffsetX/Y).
"""
import math
import os

import bmesh
from mathutils import Vector

FILL = "#C8C8C8"
STROKE = "#1E1E1E"
STROKE_MM = 0.25
FEATURE_ANGLE = math.radians(35)

# view -> (looking direction, screen right, screen up), GDTF axes
VIEWS = {
    "top": (Vector((0, 0, -1)), Vector((1, 0, 0)), Vector((0, 1, 0))),
    "front": (Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1))),
    "side": (Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))),
}


def project(co, view):
    """GDTF point (metres) -> SVG point (mm, y down) and depth (larger = farther)."""
    look, right, up = VIEWS[view]
    return co.dot(right) * 1000.0, -co.dot(up) * 1000.0, co.dot(look)


def collect(objects):
    """World-space bmeshes of mesh objects (assemblies included)."""
    meshes = []
    for obj in objects:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.normal_update()
        meshes.append(bm)
    return meshes


def view_box(meshes, view):
    """(min x, min y, width, height) of the projected vertices, mm."""
    pts = [project(v.co, view)[:2] for bm in meshes for v in bm.verts]
    min_x, min_y = min(p[0] for p in pts), min(p[1] for p in pts)
    return min_x, min_y, max(p[0] for p in pts) - min_x, max(p[1] for p in pts) - min_y


def _feature(edge, face, look):
    faces = edge.link_faces
    if len(faces) != 2:
        return True
    other = faces[0] if faces[1] == face else faces[1]
    if other.normal.dot(look) >= -1e-6:  # silhouette: the neighbour turns away
        return True
    return face.normal.angle(other.normal, 0.0) > FEATURE_ANGLE


def _path(points, closed):
    head, *tail = points
    d = f"M{head[0]:.2f} {head[1]:.2f}" + "".join(f"L{x:.2f} {y:.2f}" for x, y in tail)
    return d + ("Z" if closed else "")


def svg_document(meshes, view):
    look = VIEWS[view][0]
    min_x, min_y, width, height = view_box(meshes, view)

    def to_svg(co):
        x, y, _depth = project(co, view)
        return x - min_x, y - min_y

    faces = [f for bm in meshes for f in bm.faces if f.normal.dot(look) < -1e-6]
    faces.sort(key=lambda f: -project(f.calc_center_median(), view)[2])  # far to near
    body = []
    for f in faces:
        body.append(f'<path d="{_path([to_svg(v.co) for v in f.verts], True)}" stroke="{FILL}" stroke-width="0.1"/>')
        edges = [_path([to_svg(e.verts[0].co), to_svg(e.verts[1].co)], False) for e in f.edges if _feature(e, f, look)]
        if edges:
            body.append(f'<path d="{"".join(edges)}" fill="none"/>')
    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{width:.2f}mm" height="{height:.2f}mm" '
        f'viewBox="0 0 {width:.2f} {height:.2f}">',
        f'<g fill="{FILL}" stroke="{STROKE}" stroke-width="{STROKE_MM}" stroke-linejoin="round" stroke-linecap="round">',
        *body, "</g>", "</svg>", ""])


def write_views(objects, out_paths):
    """out_paths: view -> file path. Returns view -> (offset x, offset y) of the origin, mm."""
    meshes = collect(objects)
    offsets = {}
    try:
        for view, path in out_paths.items():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as svg:
                svg.write(svg_document(meshes, view))
            min_x, min_y, _w, _h = view_box(meshes, view)
            offsets[view] = (round(-min_x, 2), round(-min_y, 2))
    finally:
        for bm in meshes:
            bm.free()
    return offsets
