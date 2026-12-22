"""Preview assembly of the geometry tree (fixture/geometry.py TREE) with one level of
detail: one object per geometry, parented like the tree, so rotating an Axis object
("Yoke", "Head") poses everything under it. Object names = geometry names.
"""
import bpy

from mesh_kit import placed

ROOT_NAME = "Fixture root"


def clear(col):
    for obj in list(col.objects):
        bpy.data.objects.remove(obj)


def _add(col, name, mesh, parent, node):
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.parent = parent
    obj.matrix_basis = placed(*node.at, *node.rot)
    return obj


def _visit(col, nodes, parent, ctx, prefix=""):
    for node in nodes:
        mesh = ctx["meshes"].get((node.model, ctx["lod"])) if node.model else None
        obj = _add(col, prefix + node.name, mesh, parent, node)
        if node.tag == "GeometryReference":
            target = ctx["top"][node.attrs["Geometry"]]
            inner = _add(col, f"{prefix}{node.name} / {target.name}",
                         ctx["meshes"].get((target.model, ctx["lod"])), obj, target)
            inner.matrix_basis = placed()   # the reference Position replaces the target's
            _visit(col, target.children, inner, ctx, prefix=f"{prefix}{node.name} / ")
        _visit(col, node.children, obj, ctx, prefix)


def build(col, tree, meshes, lod, root_name=None):
    """meshes: {(model, lod): bpy mesh}. Builds from the mode geometry (default: TREE[0]);
    the other top-level geometries appear through their references only."""
    clear(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    col.objects.link(root)
    top = {node.name: node for node in tree}
    start = top[root_name] if root_name else tree[0]
    _visit(col, [start], root, dict(meshes=meshes, lod=lod, top=top))
    return root
