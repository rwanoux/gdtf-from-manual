"""Rebuild the device from the package alone (description.xml + default GLBs) and render
it: if it matches the previews, the description places every model where it was drawn.

    blender -b --factory-startup --python scripts/blender/readback.py -- <package> <out.png> [--hanging | --standing]

Only the archive content is used: Geometry tree, Position matrices, Model -> File.
Axis geometries are posed like a reader would show them at rest (no rotation).
Pose: a fixture with an Axis stands on its base, a fixed one hangs as drawn (unless forced).
Two renders: <out.png> (front three-quarter) and <out>-panel.png, the camera aimed at the
connectors (WiringObjects), wherever the panel is (rear face, side of a control box...).
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import render_views  # noqa: E402

SCENE = "GDTF readback"
GEOMETRY_TAGS = {"Geometry", "Axis", "FilterBeam", "FilterColor", "FilterGobo", "FilterShaper",
                 "Beam", "MediaServerLayer", "MediaServerCamera", "MediaServerMaster", "Display",
                 "Laser", "WiringObject", "Inventory", "Structure", "Support", "Magnet"}


def parse_matrix(text):
    rows = re.findall(r"\{([^}]*)\}", text or "{1,0,0,0}{0,1,0,0}{0,0,1,0}{0,0,0,1}")
    return Matrix([[float(v) for v in row.split(",")] for row in rows])


def fresh_scene():
    scene = render_views.use_scene(SCENE)
    for obj in list(scene.collection.objects):
        bpy.data.objects.remove(obj)
    return scene


def mesh_of(model, ctx):
    """Import the GLB of a Model once; later uses share its mesh data."""
    if model not in ctx["cache"]:
        before = set(bpy.data.objects)
        path = ctx["package"] / "models" / "gltf" / f"{ctx['models'][model]}.glb"
        bpy.ops.import_scene.gltf(filepath=str(path))
        imported = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
        ctx["cache"][model] = imported[0].data
        for obj in [o for o in bpy.data.objects if o not in before]:
            bpy.data.objects.remove(obj)
    return ctx["cache"][model]


def instance(scene, el, world, ctx, name=None):
    if el.get("Model") and ctx["models"].get(el.get("Model")):
        obj = bpy.data.objects.new(name or el.get("Name"), mesh_of(el.get("Model"), ctx))
        scene.collection.objects.link(obj)
        obj.matrix_world = world
    walk(scene, el, world, ctx)


def walk(scene, node, parent_world, ctx):
    """A GeometryReference puts the referenced top-level geometry at its own Position."""
    for el in node:
        world = parent_world @ parse_matrix(el.get("Position"))
        if el.tag == "WiringObject":
            ctx["wiring"].append(world.to_translation())
        if el.tag == "GeometryReference":
            instance(scene, ctx["top"][el.get("Geometry")], world, ctx, name=el.get("Name"))
        elif el.tag in GEOMETRY_TAGS:
            instance(scene, el, world, ctx)


REAR_DIRECTION = (-0.9, 1.1, 0.6)     # no WiringObject: look at the back


def panel_direction(objects, wiring_points):
    """Camera direction from the device centre toward the mean connector position, raised and
    turned a little so the panel is seen three-quarter, not flat."""
    if not wiring_points:
        return REAR_DIRECTION
    corners = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    centre = sum(corners, Vector()) / len(corners)
    outward = sum(wiring_points, Vector()) / len(wiring_points) - centre
    if outward.length < 1e-6:
        return REAR_DIRECTION
    outward.normalize()
    if abs(outward.z) > 0.8:    # panel on the top or bottom face: tilt the view, or the bracket hides it
        return tuple(outward + Vector((0.6, -0.8, 0)))
    side = outward.cross(Vector((0, 0, 1))).normalized()
    return tuple(outward + 0.3 * side + Vector((0, 0, 0.35)))


def readback(package, out_png, standing=None, leg_height=0.0):
    package = Path(package)
    fixture = ET.parse(package / "description.xml").getroot().find("FixtureType")
    geometries = fixture.find("Geometries")
    if standing is None:
        standing = any(el.tag == "Axis" for el in geometries.iter())
    referenced = {r.get("Geometry") for r in geometries.iter("GeometryReference")}
    ctx = dict(package=package, cache={}, wiring=[], top={g.get("Name"): g for g in geometries},
               models={m.get("Name"): m.get("File") for m in fixture.iter("Model")})
    scene = fresh_scene()
    root = Matrix.Translation((0, 0, leg_height)) @ Matrix.Rotation(math.pi, 4, "Y") if standing else Matrix()
    walk(scene, [g for g in geometries if g.get("Name") not in referenced], root, ctx)
    objects = list(scene.collection.objects)
    # hanging: seen from below, like a fixture on a truss, so the lens / emitters show
    render_views.render(out_png, objects, (0.9, -1.1, 0.7) if standing else (0.7, -0.9, -1.2))
    render_views.render(str(out_png).replace(".png", "-panel.png"), objects, panel_direction(objects, ctx["wiring"]))
    print(f"GDTF_READBACK {len(objects)} objects, models {sorted(ctx['cache'])}, "
          f"{'standing' if standing else 'hanging'}, {len(ctx['wiring'])} wiring objects")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(argv) < 2:
        sys.exit("usage: blender -b --python readback.py -- <package> <out.png> [--hanging | --standing]")
    forced = True if "--standing" in argv else False if "--hanging" in argv else None
    readback(argv[0], argv[1], standing=forced)
