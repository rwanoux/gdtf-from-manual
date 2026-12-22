"""Check the mesh files of a package against the GDTF "Models" rules (spec Table 33).

For every model of the tree:
  - one file per level (gltf_low, gltf, gltf_high), one scene, one node, no extension,
    every vertex attribute GL_FLOAT;
  - the same bounding box at every level (GDTF scales each file to the Model size);
  - default level: all instances of the device combined <= 1200 vertices; low ~30 %.
"""
from gdtf_kit.glb_info import mesh_summary
from gdtf_kit.library import LOD_FOLDERS

MAX_DEFAULT_VERTICES = 1200
BOX_TOLERANCE = 0.0002   # metres


def model_levels(project, model, errors):
    counts, boxes = {}, {}
    for lod, folder in LOD_FOLDERS.items():
        path = project.package / "models" / folder / f"{project.stem(model)}.glb"
        if not path.exists():
            errors.append(f"{model}: missing {path.relative_to(project.package)}")
            continue
        count, box, problems = mesh_summary(path)
        counts[lod], boxes[lod] = count, box
        errors += [f"{model} ({lod}): {p}" for p in problems]
    reference = boxes.get("default")
    for lod, box in boxes.items():
        if reference and any(abs(a - b) > BOX_TOLERANCE for c, d in zip(box, reference) for a, b in zip(c, d)):
            errors.append(f"{model}: {lod} bounding box {box} differs from default {reference}")
    size = tuple(round(h - l, 6) for l, h in zip(*reference)) if reference else None
    return counts, size


def check(project):
    """(errors, report lines). Every model of the tree counts, instanced or not."""
    errors, lines, totals = [], [], dict.fromkeys(LOD_FOLDERS, 0)
    instances = project.instances()
    for model in project.model_names():
        counts, size = model_levels(project, model, errors)
        n = instances.get(model, 0)
        for lod in LOD_FOLDERS:
            totals[lod] += counts.get(lod, 0) * n
        levels = " / ".join(str(counts.get(lod, "-")) for lod in LOD_FOLDERS)
        lines.append(f"{model:26} x{n:<3} vertices low/default/high {levels:20} size {size}")
    if totals["default"] > MAX_DEFAULT_VERTICES:
        errors.append(f"default level: {totals['default']} vertices for the device, max {MAX_DEFAULT_VERTICES}")
    ratio = totals["low"] / totals["default"] if totals["default"] else 0
    lines.append(f"device totals: low {totals['low']} ({ratio:.0%} of default, target ~30 %), "
                 f"default {totals['default']} (max {MAX_DEFAULT_VERTICES}), high {totals['high']}")
    return errors, lines
