"""Build every model of a fixture project at three levels of detail and export them.

    blender -b --factory-startup --python scripts/blender/build_models.py -- <project> [--no-renders]

Reads <project>/fixture (gdtf_kit.project) and fixture/parts.py:
  PARTS = {model: (builder(bm, lod), material names)}   lod in "low" / "default" / "high"
  optional PALETTE (extra colours), SHARP_OVERRIDES {(model, lod): degrees},
  THUMBNAIL = dict(axes={"Head": ("X", -90)}, standing=True, leg_height=0.0,
                   direction=(0.35, -1, 0.25))   pose and camera of thumbnail + previews
Writes package/models/{gltf_low,gltf,gltf_high,svg,svg_front,svg_side}, thumbnail.png /
.svg / .json, previews/*.png and prints a JSON report (vertices, bounding boxes).
Models are built in place (GDTF axes, metres): the objects stay at identity.
"""
import importlib
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _path in (HERE.parent, HERE):              # scripts/ (gdtf_kit) and scripts/blender/
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
for _name in [m for m in sys.modules if m.split(".")[0] in
              ("mesh_kit", "connectors", "palette", "assembly", "render_views", "svg_views", "families")]:
    sys.modules.pop(_name)   # Blender keeps modules between runs: re-import edited files

import bmesh  # noqa: E402
import bpy  # noqa: E402

import assembly  # noqa: E402
import connectors  # noqa: E402
import mesh_kit  # noqa: E402
import palette  # noqa: E402
import render_views  # noqa: E402
import svg_views  # noqa: E402
from gdtf_kit import library, project as project_loader  # noqa: E402

SCENE_NAME = "GDTF build"
MODELS_COLLECTION = "GDTF models"
ASSEMBLY_COLLECTION = "GDTF assembly (preview)"
LODS = ("low", "default", "high")
SHARP_ANGLE = 35.0
SMOOTH_ALL = 180.0  # low level: no sharp edge, so no vertex split (far away, ~30 % of default)
DEFAULT_THUMBNAIL = dict(axes={}, standing=False, leg_height=0.0, direction=(0.45, -1.0, 0.35))


def build_mesh(name, fill, material_names, sharp_deg, colours):
    mesh = bpy.data.meshes.get(name) or bpy.data.meshes.new(name)  # reuse: no "Base.001" on re-runs
    mesh.materials.clear()  # before to_mesh: clearing the slots resets the face material indices
    for mat_name in material_names:
        mesh.materials.append(palette.material(mat_name, colours))
    bm = bmesh.new()
    fill(bm)
    mesh_kit.finish(bm)
    bm.to_mesh(mesh)
    bm.free()
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(sharp_deg))
    return mesh


def bounds(mesh):
    cos = [v.co for v in mesh.vertices]
    return (tuple(min(c[i] for c in cos) for i in range(3)), tuple(max(c[i] for c in cos) for i in range(3)))


def fixture_meshes(parts, models, colours):
    meshes = {}
    overrides = getattr(parts, "SHARP_OVERRIDES", {})
    for model in models:
        builder, mats = parts.PARTS[model]
        for lod in LODS:
            sharp = SMOOTH_ALL if lod == "low" else overrides.get((model, lod), SHARP_ANGLE)
            fill = lambda bm, b=builder, l=lod: b(bm, l)  # noqa: E731
            meshes[(model, lod)] = build_mesh(f"{model} ({lod})", fill, mats, sharp, colours)
    return meshes


def library_meshes(models, colours):
    """Detailed part at "high"; lower levels = its bounding box, back face on the panel."""
    meshes = {}
    for model in models:
        builder, mats = connectors.CONNECTORS[model]
        high = build_mesh(f"{model} (high)", builder, mats, SHARP_ANGLE, colours)
        lo, hi = bounds(high)
        for lod, sharp in (("default", SHARP_ANGLE), ("low", SMOOTH_ALL)):
            fill = lambda bm, lo=lo, hi=hi: mesh_kit.box(bm, lo, hi, 0, skip=("+y",))  # noqa: E731
            meshes[(model, lod)] = build_mesh(f"{model} ({lod})", fill, mats, sharp, colours)
        meshes[(model, "high")] = high
    return meshes


def check_builders(project, parts):
    missing = [m for m in project.model_names() if m not in parts.PARTS and m not in connectors.CONNECTORS]
    drift = set(library.LIBRARY_MODELS) ^ set(connectors.CONNECTORS)
    if drift:
        raise RuntimeError(f"library.LIBRARY_MODELS and connectors.CONNECTORS differ: {sorted(drift)}")
    if missing:
        raise RuntimeError(f"no builder for models {missing}: add them to fixture/parts.py PARTS")


def ensure_scene():
    scene = render_views.use_scene(SCENE_NAME)
    scene.unit_settings.system, scene.unit_settings.scale_length = "METRIC", 1.0
    for name in (MODELS_COLLECTION, ASSEMBLY_COLLECTION):
        col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
        if col.name not in scene.collection.children:
            scene.collection.children.link(col)
    return scene


def model_objects(meshes):
    col = bpy.data.collections[MODELS_COLLECTION]
    assembly.clear(col)
    for mesh in meshes.values():
        col.objects.link(bpy.data.objects.new(mesh.name, mesh))
    col.hide_render = True
    return col


def export_glb(obj, path):
    view_layer = bpy.context.view_layer
    for other in view_layer.objects:
        other.select_set(False)
    obj.select_set(True)
    view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True, use_active_scene=True,  # not the startup Cube
        export_yup=True, export_apply=False, export_texcoords=False, export_normals=True,
        export_materials="EXPORT", export_cameras=False, export_lights=False,
        export_animations=False, export_extras=False, export_skins=False, export_morph=False)


def export_models(project, meshes):
    """GLB per model and level, glTF +Y up = GDTF +Z; SVG views of the high level, 1:1 mm."""
    written = []
    for (model, lod), mesh in meshes.items():
        path = project.package / "models" / library.LOD_FOLDERS[lod] / f"{project.stem(model)}.glb"
        path.parent.mkdir(parents=True, exist_ok=True)
        export_glb(bpy.data.objects[mesh.name], path)
        written.append(str(path.relative_to(project.package)))
    for model in dict.fromkeys(model for model, _ in meshes):
        paths = {view: str(project.package / "models" / folder / f"{project.stem(model)}.svg")
                 for view, folder in library.SVG_FOLDERS.items()}
        svg_views.write_views([bpy.data.objects[f"{model} (high)"]], paths)
    return written


def thumbnail(project, meshes, settings):
    """thumbnail.svg (front view, mm) + thumbnail.json (origin in it) + thumbnail.png."""
    col = bpy.data.collections[ASSEMBLY_COLLECTION]
    root = assembly.build(col, project.tree, meshes, "default", project.modes[0].geometry)
    render_views.pose(settings["axes"], settings["standing"], settings["leg_height"])
    bpy.context.view_layer.update()
    parts = [o for o in col.objects if o.type == "MESH"]
    offset_x, offset_y = svg_views.write_views(parts, {"front": str(project.package / "thumbnail.svg")})["front"]
    x, y, _depth = svg_views.project(root.matrix_world.translation, "front")   # fixture origin
    (project.package / "thumbnail.json").write_text(json.dumps({"x": round(x + offset_x), "y": round(y + offset_y)}))
    assembly.build(col, project.tree, meshes, "high", project.modes[0].geometry)   # nicer picture
    render_views.pose(settings["axes"], settings["standing"], settings["leg_height"])
    bpy.context.view_layer.update()
    parts = [o for o in col.objects if o.type == "MESH"]
    render_views.render(project.package / "thumbnail.png", parts, settings["direction"], (1024, 1024), transparent=True)


def previews(project, meshes, settings):
    col = bpy.data.collections[ASSEMBLY_COLLECTION]
    assembly.build(col, project.tree, meshes, "high", project.modes[0].geometry)
    render_views.pose(settings["axes"], settings["standing"], settings["leg_height"])
    bpy.context.view_layer.update()
    parts = [o for o in col.objects if o.type == "MESH"]
    out = project.root / "previews"
    out.mkdir(exist_ok=True)
    for name, direction in (("front", (0.9, -1.1, 0.7)), ("rear", (-0.9, 1.1, 0.6)), ("side", (1, 0, 0.15))):
        render_views.render(out / f"{name}.png", parts, direction)


def main(root, renders=True):
    project = project_loader.load(root)
    parts = importlib.import_module("fixture.parts")
    check_builders(project, parts)
    colours = palette.PALETTE | getattr(parts, "PALETTE", {})
    ensure_scene()
    used = project.model_names()
    meshes = fixture_meshes(parts, [m for m in used if m in parts.PARTS], colours)
    meshes |= library_meshes([m for m in used if m not in parts.PARTS], colours)
    model_objects(meshes)
    written = export_models(project, meshes)
    if renders:
        settings = DEFAULT_THUMBNAIL | getattr(parts, "THUMBNAIL", {})
        thumbnail(project, meshes, settings)
        previews(project, meshes, settings)
    report = {f"{model} ({lod})": {"verts": len(m.vertices), "bounds": [[round(c, 5) for c in corner] for corner in bounds(m)]}
              for (model, lod), m in meshes.items()}
    print("GDTF_BUILD_REPORT " + json.dumps({"files": len(written), "meshes": report}))
    return report


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        sys.exit("usage: blender -b --python build_models.py -- <project> [--no-renders]")
    main(argv[0], renders="--no-renders" not in argv)
