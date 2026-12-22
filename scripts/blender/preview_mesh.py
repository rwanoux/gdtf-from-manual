"""Render a manufacturer 3D file and print its bounding box in the FILE's own axes:
blender -b --factory-startup --python preview_mesh.py -- <model file> <out.png>

STL / OBJ / PLY are imported without axis conversion (forward Y, up Z): the size is
reported along the file's X, Y, Z. glTF is Y-up by definition (imported as Z-up),
FBX carries its own axes. Other formats come here as OBJ written by assimp.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402

import render_views  # noqa: E402

IMPORTERS = {
    ".stl": lambda p: bpy.ops.wm.stl_import(filepath=p, forward_axis="Y", up_axis="Z"),
    ".obj": lambda p: bpy.ops.wm.obj_import(filepath=p, forward_axis="Y", up_axis="Z"),
    ".ply": lambda p: bpy.ops.wm.ply_import(filepath=p, forward_axis="Y", up_axis="Z"),
    ".glb": lambda p: bpy.ops.import_scene.gltf(filepath=p),
    ".gltf": lambda p: bpy.ops.import_scene.gltf(filepath=p),
    ".fbx": lambda p: bpy.ops.import_scene.fbx(filepath=p),
}


def main(model, out_png):
    render_views.use_scene("Mesh preview")
    IMPORTERS[Path(model).suffix.lower()](str(model))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.context.view_layer.update()
    points = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    lo = [round(min(p[i] for p in points), 4) for i in range(3)]
    hi = [round(max(p[i] for p in points), 4) for i in range(3)]
    size = [round(h - l, 4) for l, h in zip(lo, hi)]
    print(f"GDTF_MESH_BOX size x y z {size} (file units), min {lo}, max {hi}, {len(points)} vertices")
    render_views.render(out_png, meshes, (0.9, -1.1, 0.7))
    render_views.render(str(out_png).replace(".png", "-side.png"), meshes, (1.0, 0.0, 0.1))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], args[1])
