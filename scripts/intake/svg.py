"""SVG drawings (manufacturer dimension drawings, symbols): units, viewBox, texts
(dimension values are often plain <text>), and a raster preview.

The XML is untrusted: parsed with ElementTree (expat refuses external entities and
caps entity expansion); the raster goes through ImageMagick's RSVG with "svg:" forced.
"""
import re
import xml.etree.ElementTree as ET

from intake import tools

UNIT = re.compile(r"^\s*([\d.]+)\s*([a-z%]*)\s*$")
MM_PER_UNIT = {"mm": 1.0, "cm": 10.0, "in": 25.4, "pt": 25.4 / 72, "pc": 25.4 / 6, "px": 25.4 / 96, "": 25.4 / 96}


def size_mm(value):
    match = UNIT.match(value or "")
    if not match or match.group(2) not in MM_PER_UNIT:
        return None
    return round(float(match.group(1)) * MM_PER_UNIT[match.group(2)], 3)


def svg_facts(root):
    facts = {key: root.get(key) for key in ("width", "height", "viewBox") if root.get(key)}
    facts["width_mm"], facts["height_mm"] = size_mm(root.get("width")), size_mm(root.get("height"))
    view_box = (root.get("viewBox") or "").replace(",", " ").split()
    if len(view_box) == 4 and facts["width_mm"]:
        facts["mm_per_user_unit"] = round(facts["width_mm"] / float(view_box[2]), 6)
    return facts


def texts(root):
    found = []
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] in ("text", "tspan", "title", "desc"):
            content = "".join(el.itertext()).strip()
            if content:
                found.append(content)
    return list(dict.fromkeys(found))


def convert(source, folder):
    try:
        root = ET.parse(source).getroot()
    except ET.ParseError as error:
        return dict(facts={}, outputs=[], notes=[f"not readable as SVG: {error}"])
    facts = svg_facts(root)
    words = texts(root)
    (folder / "texts.txt").write_text("\n".join(words) + "\n", encoding="utf-8")
    tools.run(["magick", "-density", "200", f"svg:{source}", "-background", "white", "-flatten",
               f"png:{folder / 'preview.png'}"])
    outputs = ["texts.txt"] + (["preview.png"] if (folder / "preview.png").exists() else [])
    notes = [f"{len(words)} text items (dimension values often sit here)"]
    if facts.get("mm_per_user_unit"):
        notes.append(f"scale known: 1 user unit = {facts['mm_per_user_unit']} mm")
    return dict(facts=facts, outputs=outputs, notes=notes)
