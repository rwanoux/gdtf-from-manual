"""Small XML helpers for description.xml (GDTF value types of Table 1)."""
import math
import xml.etree.ElementTree as ET

from gdtf_kit import spec_nodes


def sub(parent, tag, **attrs):
    """Child element: attributes checked against the spec table of the tag and written in
    table order; None values are left out (the GDTF default applies)."""
    kept = {k: str(val) for k, val in attrs.items() if val is not None}
    return ET.SubElement(parent, tag, spec_nodes.ordered(tag, kept))


def fmt(x, digits=6):
    """Float: '.' separator, no trailing zeros, no '-0'."""
    text = f"{round(x, digits):.{digits}f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def rotation_rows(rot_deg):
    """3x3 rotation Rz @ Ry @ Rx (X first), degrees: same order as mesh_kit.placed()."""
    rx, ry, rz = (math.radians(a) for a in rot_deg)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return [(cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx),
            (sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx),
            (-sy, cy * sx, cy * cx)]


def matrix(at=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
    """GDTF Matrix {a,b,c,tx}{d,e,f,ty}{g,h,i,tz}{0,0,0,1}: metres, rotations in degrees."""
    rows = [(*row, t) for row, t in zip(rotation_rows(rot), at)] + [(0, 0, 0, 1)]
    return "".join("{" + ",".join(fmt(val, 9) for val in row) + "}" for row in rows)


def write(root, path):
    """XML declaration with double quotes (ElementTree writes single quotes)."""
    ET.indent(root, space="  ")
    body = ET.tostring(root, encoding="unicode")
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + body + "\n", encoding="utf-8")
