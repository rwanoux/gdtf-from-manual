"""<Models>: one Model per mesh file, sizes and SVG insertion points read from the GLB.

GDTF scales each mesh to Length / Width / Height (X / Y / Z), so they must equal the
mesh bounding box. The SVG views (blender/svg_views.py) put the viewBox at the top
left of that box, in mm, so the model origin sits at:
  top   (looking -Z, right X, up Y): (-min X, max Y)
  front (looking +Y, right X, up Z): (-min X, max Z)
  side  (looking -X, right Y, up Z): (-min Y, max Z)
"""
from gdtf_kit.glb_info import mesh_summary
from gdtf_kit.library import LOD_FOLDERS
from gdtf_kit.xml_kit import fmt, sub

MM = 1000


def svg_offsets(lo, hi):
    mm = lambda value: fmt(value * MM, 2)  # noqa: E731
    return dict(SVGOffsetX=mm(-lo[0]), SVGOffsetY=mm(hi[1]),
                SVGSideOffsetX=mm(-lo[1]), SVGSideOffsetY=mm(hi[2]),
                SVGFrontOffsetX=mm(-lo[0]), SVGFrontOffsetY=mm(hi[2]))


def models(fixture, project):
    node = sub(fixture, "Models")
    for model in project.model_names():
        stem = project.stem(model)
        path = project.package / "models" / LOD_FOLDERS["default"] / f"{stem}.glb"
        if not path.exists():
            raise FileNotFoundError(f"{path} missing: run 'gdtf.py models' before 'describe'")
        _count, (lo, hi), _problems = mesh_summary(path)
        length, width, height = (fmt(h - l) for l, h in zip(lo, hi))
        sub(node, "Model", Name=model, Length=length, Width=width, Height=height,
            PrimitiveType="Undefined", File=stem, **svg_offsets(lo, hi))
