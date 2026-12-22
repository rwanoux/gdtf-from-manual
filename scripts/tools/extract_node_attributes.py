"""Extract the XML attribute tables of the GDTF spec into gdtf_kit/data/node_attributes.json.

Usage: python3 extract_node_attributes.py ../../references/gdtf-spec.md ../gdtf_kit/data/node_attributes.json
Output: {xml tag: {"table": n, "attributes": [{"name", "type", "default"}]}}, in table order.
The tag of each table is set in TABLE_TAGS below (the spec names tables, not tags).
"""
import json
import re
import sys
from pathlib import Path

TABLE_HEADING = re.compile(r"^#### Table (\d+)\.? \*(.+)\*")
LINK_TEXT = re.compile(r"\[([^\]]+)\]\([^)]*\)")
DEFAULT = re.compile(r"Default(?: value)?:?\s*(?:is\s*)?[\"“]?([^\";.”]+)", re.IGNORECASE)

TABLE_TAGS = {
    2: "GDTF", 3: "FixtureType", 6: "ActivationGroup", 7: "FeatureGroup", 8: "Feature",
    9: "Attribute", 10: "SubPhysicalUnit", 11: "Wheel", 12: "Slot", 13: "Facet",
    14: "AnimationSystem", 16: "Emitter", 17: "Filter", 18: "Measurement",
    19: "MeasurementPoint", 20: "ColorSpace", 22: "Gamut", 23: "DMXProfile", 24: "Point",
    25: "CRIGroup", 26: "CRI", 27: "Connector", 29: "OperatingTemperature", 30: "Weight",
    31: "LegHeight", 32: "Model", 35: "Geometry", 36: "Axis", 37: "FilterBeam",
    38: "FilterColor", 39: "FilterGobo", 40: "FilterShaper", 41: "Beam",
    42: "MediaServerLayer", 43: "MediaServerCamera", 44: "MediaServerMaster", 45: "Display",
    46: "Laser", 47: "Protocol", 48: "GeometryReference", 49: "Break", 50: "WiringObject",
    51: "PinPatch", 52: "Inventory", 53: "Structure", 54: "Support", 55: "Magnet",
    56: "DMXMode", 58: "DMXChannel", 59: "LogicalChannel", 60: "ChannelFunction",
    61: "ChannelSet", 62: "SubChannelSet", 63: "Relation", 64: "FTMacro",
    66: "MacroDMXStep", 67: "MacroDMXValue", 68: "Revision", 70: "FTRDM",
    71: "SoftwareVersionID", 72: "DMXPersonality", 73: "Map",
}


def cells(line):
    return [LINK_TEXT.sub(r"\1", c).strip() for c in line.strip().strip("|").split("|")]


def attribute_row(line):
    name, value_type, *rest = cells(line)
    name = re.sub(r"<[^>]+>", "", name).strip()
    default = DEFAULT.search(" ".join(rest))
    return {"name": name, "type": value_type,
            "default": default.group(1).strip() if default else None}


def tables(lines):
    """{table number: (title, [attribute rows])} of every 'XML Attribute Name' table."""
    found, current = {}, None
    for line in lines:
        heading = TABLE_HEADING.match(line)
        if heading:
            current = int(heading.group(1))
            found[current] = (heading.group(2), [])
        elif current and line.startswith("|") and "XML Attribute Name" not in line and "|----" not in line:
            name = cells(line)[0]
            if name and re.match(r"^[A-Za-z]", name):
                found[current][1].append(attribute_row(line))
        elif current and line.startswith("#"):
            current = None
    return found


def main(spec, out):
    found = tables(Path(spec).read_text(encoding="utf-8").splitlines())
    result = {tag: {"table": n, "title": found[n][0], "attributes": found[n][1]}
              for n, tag in TABLE_TAGS.items() if n in found}
    Path(out).write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    for tag, entry in result.items():
        print(f"{entry['table']:3} {tag:18} {', '.join(a['name'] for a in entry['attributes'])}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
