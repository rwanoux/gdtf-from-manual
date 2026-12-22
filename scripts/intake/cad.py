"""DWG / DXF drawings: values (dxf.py) and a readable preview (dxf_svg.py).

DWG -> LibreDWG dwg2dxf -> drawing.dxf. Then drawing.md (units, extents, layers,
dimension values, texts, entity counts), drawing.svg (1 unit = 1 SVG unit) and
preview.png. Drawings whose content is an embedded OLE object (OLE2FRAME) or proxy
entities carry no readable geometry: ask for a PDF export.
"""
from intake import dxf, dxf_svg, dxf_views, tools

UNREADABLE = ("OLE2FRAME", "ACAD_PROXY_ENTITY")
FEW_SHAPES = 100   # below this, a drawing with an OLE object holds its content in the OLE


def report(drawing, extents, view_boxes, folder):
    lines = [f"units: {drawing['units']}", f"extents (header): {drawing['extents']}",
             f"extents (drawn): {extents}", f"layers: {', '.join(drawing['layers'])}",
             f"entities: {drawing['entity_counts']}", "",
             "## views (groups of geometry, largest first): width x height, box (x0, y0, x1, y1)"]
    lines += [f"- {w} x {h} {drawing['units']}, box {box}" for w, h, box in view_boxes]
    lines += ["", "## dimensions (measured value, text, layer)"]
    lines += [f"- {value} | {text} | {layer}" for value, text, layer in drawing["dimensions"]]
    lines += ["", "## texts"] + [f"- {t}" for t in drawing["texts"]]
    (folder / "drawing.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def preview(drawing, folder):
    """drawing.svg + preview.png; returns (drawn extents, views, shape count)."""
    lines, _texts = dxf_svg.world(drawing["structure"])
    document, extents = dxf_svg.svg(drawing["structure"])
    (folder / "drawing.svg").write_text(document, encoding="utf-8")
    tools.run(["magick", "-density", "96", f"svg:{folder / 'drawing.svg'}", "-resize", "3000x3000",
               "-background", "white", "-flatten", f"png:{folder / 'preview.png'}"], timeout=300)
    return extents, dxf_views.views(lines, extents) if lines else [], len(lines)


def convert(source, folder, kind):
    if kind == "dwg":
        tools.run(["dwg2dxf", "-y", "-o", folder / "drawing.dxf", source], timeout=300)
    else:
        (folder / "drawing.dxf").write_bytes(source.read_bytes())
    if not (folder / "drawing.dxf").exists():
        return dict(facts={}, outputs=[], notes=["DWG not readable by LibreDWG: ask for a DXF or PDF export"])
    drawing = dxf.read(folder / "drawing.dxf")
    extents, view_boxes, shapes = preview(drawing, folder)
    report(drawing, extents, view_boxes, folder)
    notes = [f"{len(drawing['dimensions'])} dimensions, {len(drawing['texts'])} texts, units {drawing['units']}"]
    hidden = [k for k in UNREADABLE if k in drawing["entity_counts"]]
    if hidden and shapes < FEW_SHAPES:
        notes.append(f"content embedded as {hidden}: geometry not readable, ask for a PDF / DXF export")
    notes.append(f"{len(view_boxes)} views: " + "; ".join(f"{w} x {h}" for w, h, _ in view_boxes[:6]))
    if not drawing["dimensions"]:
        notes.append("no DIMENSION entity: measure on the geometry (drawing.svg, 1 unit = 1 "
                     f"{drawing['units']}) or on the sheet scale")
    outputs = ["drawing.dxf", "drawing.md", "drawing.svg"] + (["preview.png"] if (folder / "preview.png").exists() else [])
    return dict(facts=dict(units=drawing["units"], extents=extents), outputs=outputs, notes=notes)
