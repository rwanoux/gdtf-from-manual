"""Materials of the GDTF meshes: plain Principled BSDF, no texture, IOR 1.5 and
specular 0.5 so the glTF export needs no extension (spec: "Do not use extension").

A fixture overrides or adds colours with PALETTE in fixture/parts.py (white housings,
coloured powerCON...): name -> (linear RGB, roughness, metallic).
"""
import bpy

PALETTE = {
    "body": ((0.030, 0.031, 0.034), 0.55, 0.0),
    "body white": ((0.70, 0.70, 0.68), 0.45, 0.0),
    "front": ((0.008, 0.008, 0.009), 0.40, 0.0),
    "grille": ((0.004, 0.004, 0.004), 0.90, 0.0),
    "panel": ((0.010, 0.010, 0.010), 0.70, 0.0),
    "vent": ((0.002, 0.002, 0.002), 0.95, 0.0),
    "lens": ((0.80, 0.80, 0.76), 0.20, 0.0),
    "reflector": ((0.75, 0.75, 0.75), 0.15, 1.0),
    "led": ((0.90, 0.88, 0.70), 0.30, 0.0),
    "display": ((0.03, 0.08, 0.14), 0.15, 0.0),
    "rubber": ((0.020, 0.020, 0.020), 0.85, 0.0),
    "metal": ((0.40, 0.41, 0.43), 0.35, 1.0),
    "connector housing": ((0.06, 0.06, 0.065), 0.40, 1.0),
    "connector insert": ((0.012, 0.012, 0.012), 0.60, 0.0),
    "contact": ((0.85, 0.68, 0.32), 0.30, 1.0),
    "powercon blue": ((0.010, 0.060, 0.330), 0.45, 0.0),
    "powercon grey": ((0.250, 0.250, 0.260), 0.45, 0.0),
}


def material(name, palette=PALETTE):
    rgb, roughness, metallic = palette[name]
    mat_name = "GDTF " + name
    mat = bpy.data.materials.get(mat_name) or bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["IOR"].default_value = 1.5
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    mat.diffuse_color = (*rgb, 1.0)
    return mat
