"""Minimal DXF reader (ASCII DXF, no dependency): units, extents, layers, texts,
dimension values and the drawable entities, which is what a GDTF needs from a
manufacturer drawing.

DXF = pairs of lines (group code, value). Codes used: 0 entity type, 1 / 3 text,
2 name, 8 layer, 10-31 points, 40-42 sizes, 50-51 angles, 70 flags / units.
"""
import math
import re

INSUNITS = {0: "unitless", 1: "inch", 2: "foot", 4: "mm", 5: "cm", 6: "m"}
MTEXT_CODES = re.compile(r"\\[PpNn]|\\[A-Za-z][^;\\{}]*;|[{}]")
DRAWABLE = {"LINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "ARC", "ELLIPSE", "SPLINE", "INSERT", "SOLID"}


def pairs(text):
    lines = text.splitlines()
    for i in range(0, len(lines) - 1, 2):
        code = lines[i].strip()
        if code.lstrip("-").isdigit():
            yield int(code), lines[i + 1].strip()


def records(text):
    """[(type, {code: [values]})]; header variables appear as ("$NAME", codes)."""
    found, current = [], None
    for code, value in pairs(text):
        if code in (0, 9):
            current = (value, {})
            found.append(current)
        elif current is not None:
            current[1].setdefault(code, []).append(value)
    return found


def merge_polylines(items):
    """Old-style POLYLINE + VERTEX ... SEQEND -> one LWPOLYLINE-like record."""
    merged, polyline = [], None
    for kind, codes in items:
        if kind == "POLYLINE":
            polyline = ("LWPOLYLINE", {8: codes.get(8, [""]), 70: codes.get(70, ["0"]), 10: [], 20: []})
            merged.append(polyline)
        elif kind == "VERTEX" and polyline:
            polyline[1][10] += codes.get(10, [])
            polyline[1][20] += codes.get(20, [])
        elif kind == "SEQEND":
            polyline = None
        else:
            merged.append((kind, codes))
    return merged


def structure(found):
    """{'header': {var: codes}, 'blocks': {name: [records]}, 'block_bases': {name: (x, y)},
    'entities': [records], 'tables': [records]}"""
    result = dict(header={}, blocks={}, block_bases={}, entities=[], tables=[])
    section, block = None, None
    for kind, codes in found:
        if kind.startswith("$"):
            result["header"][kind] = codes
        elif kind == "SECTION":
            section = codes.get(2, [""])[0]
        elif kind == "BLOCK":
            block = codes.get(2, [""])[0]
            result["blocks"][block] = []
            result["block_bases"][block] = (float(codes.get(10, ["0"])[0]), float(codes.get(20, ["0"])[0]))
        elif kind == "ENDBLK":
            block = None
        elif section == "BLOCKS" and block is not None:
            result["blocks"][block].append((kind, codes))
        elif section == "ENTITIES":
            result["entities"].append((kind, codes))
        elif section == "TABLES":
            result["tables"].append((kind, codes))
    result["entities"] = merge_polylines(result["entities"])
    result["blocks"] = {name: merge_polylines(items) for name, items in result["blocks"].items()}
    return result


def text_of(codes):
    raw = "".join(codes.get(3, [])) + "".join(codes.get(1, []))
    return MTEXT_CODES.sub(" ", raw).strip()


def texts_and_dimensions(items):
    texts, dimensions = [], []
    for kind, codes in items:
        if kind in ("TEXT", "MTEXT", "ATTRIB", "ATTDEF") and text_of(codes):
            texts.append(text_of(codes))
        elif kind == "DIMENSION":
            measured = codes.get(42, [None])[0]
            dimensions.append((float(measured) if measured else None, text_of(codes), codes.get(8, [""])[0]))
    return texts, dimensions


def header_extents(header):
    lo, hi = (tuple(float(header.get(v, {}).get(c, ["nan"])[0]) for c in (10, 20)) for v in ("$EXTMIN", "$EXTMAX"))
    finite = all(math.isfinite(x) for x in lo + hi)
    return (lo, hi) if finite and hi[0] > lo[0] and hi[1] > lo[1] else None


def read(path):
    data = structure(records(path.read_text(errors="replace")))
    units = data["header"].get("$INSUNITS", {}).get(70, ["0"])[0]
    every = data["entities"] + [r for items in data["blocks"].values() for r in items]
    texts, dimensions = texts_and_dimensions(every)
    counts = {}
    for kind, _codes in every:   # model space, paper space and blocks
        counts[kind] = counts.get(kind, 0) + 1
    layers = sorted({codes.get(2, [""])[0] for kind, codes in data["tables"] if kind == "LAYER"} - {""})
    return dict(units=INSUNITS.get(int(units), f"code {units}"), extents=header_extents(data["header"]),
                layers=layers, texts=list(dict.fromkeys(texts)), dimensions=dimensions,
                entity_counts=counts, structure=data)
