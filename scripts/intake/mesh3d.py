"""Manufacturer 3D files (STL, OBJ, PLY, FBX, glTF, 3DS, DAE, 3MF, STEP...): size along
the file's own axes and preview renders (scripts/blender/preview_mesh.py).

Blender reads STL / OBJ / PLY / FBX / glTF itself; assimp converts the others to OBJ
(coordinates untouched). STEP / IGES need a CAD kernel: assimp's STEP reader handles
few files. When it fails, ask the user for an STL or OBJ export (any CAD viewer does it).
"""
import re
from pathlib import Path

from intake import tools

BLENDER_SCRIPT = Path(__file__).resolve().parent.parent / "blender" / "preview_mesh.py"
BLENDER_NATIVE = {".stl", ".obj", ".ply", ".fbx", ".glb", ".gltf"}


def assimp_facts(source):
    info = tools.output(["assimp", "info", source], timeout=300)
    facts = {}
    for key in ("Meshes", "Vertices", "Faces"):
        match = re.search(rf"^{key}:\s*(\d+)", info, re.M)
        if match:
            facts[key.lower()] = int(match.group(1))
    return facts


def readable_copy(source, folder):
    """The file Blender imports: the original, or an OBJ written by assimp."""
    if source.suffix.lower() in BLENDER_NATIVE:
        return source
    converted = folder / "model.obj"
    tools.run(["assimp", "export", source, converted], timeout=600)
    return converted if converted.exists() else None


def convert(source, folder, kind):
    facts = assimp_facts(source) if source.suffix.lower() not in BLENDER_NATIVE else {}
    model = readable_copy(source, folder)
    if model is None:
        return dict(facts=facts, outputs=[], notes=["no conversion: ask for an STL / OBJ / glTF export of the model"])
    outputs = [] if model == source else [model.name]
    code, out, err = tools.run(["blender", "-b", "--factory-startup", "--python", BLENDER_SCRIPT, "--",
                                model, folder / "preview.png"], timeout=900)
    match = re.search(r"GDTF_MESH_BOX (.+)", out)
    notes = ["check the units (STL has none: a 300 mm fixture reads 300 or 0.3) and which file "
             "axis is up before measuring; GDTF: X width, Y depth (toward the back), Z up"]
    if match:
        facts["bounding_box"] = match.group(1)
        outputs += ["preview.png", "preview-side.png"]
    else:
        notes.insert(0, f"preview failed: {(err or out).strip()[-200:]}")
    return dict(facts=facts, outputs=outputs, notes=notes)
