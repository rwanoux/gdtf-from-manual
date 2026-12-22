"""Human summary of a GDTF (archive or package folder): identity, models, geometry tree,
wiring, modes with their channels. Used to review a build, and to read a third-party
GDTF handed over as documentation (data only: never copy it as a source, see SKILL.md).

Usage: python3 -I describe.py <file.gdtf | package dir>
"""
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

GEOMETRY_TAGS = {"Geometry", "Axis", "FilterBeam", "FilterColor", "FilterGobo", "FilterShaper",
                 "Beam", "MediaServerLayer", "MediaServerCamera", "MediaServerMaster", "Display",
                 "Laser", "GeometryReference", "WiringObject", "Inventory", "Structure",
                 "Support", "Magnet"}


def load_root(path):
    path = Path(path)
    if path.is_dir():
        return ET.parse(path / "description.xml").getroot(), sorted(
            p.relative_to(path).as_posix() for p in path.rglob("*") if p.is_file())
    with zipfile.ZipFile(path) as archive:
        return ET.fromstring(archive.read("description.xml")), archive.namelist()


def tree_lines(node, depth=0):
    for el in node:
        if el.tag not in GEOMETRY_TAGS:
            continue
        extra = {k: v for k, v in el.attrib.items() if k not in ("Name", "Model", "Position")}
        detail = " ".join(f"{k}={v}" for k, v in extra.items())
        yield f"{'  ' * depth}- {el.tag} '{el.get('Name')}' model={el.get('Model')} {detail}".rstrip()
        yield from tree_lines(el, depth + 1)


def mode_lines(fixture):
    for mode in fixture.iter("DMXMode"):
        yield f"mode '{mode.get('Name')}' ({mode.get('Description')})"
        for channel in mode.iter("DMXChannel"):
            lc = channel.find("LogicalChannel")
            functions = ", ".join(f"{fn.get('Name')}@{fn.get('DMXFrom')}" for fn in lc)
            yield (f"  break {channel.get('DMXBreak', '1')} offset {channel.get('Offset')} "
                   f"{channel.get('Geometry')}_{lc.get('Attribute')}: {functions}")


def describe(path):
    root, files = load_root(path)
    fixture = root.find("FixtureType")
    lines = [f"{fixture.get('Manufacturer')} {fixture.get('LongName') or fixture.get('Name')} "
             f"(GDTF {root.get('DataVersion')}), {len(files)} files"]
    lines += [f"model {m.get('Name')}: {m.get('Length')} x {m.get('Width')} x {m.get('Height')} m, "
              f"file {m.get('File')}" for m in fixture.iter("Model")]
    lines += list(tree_lines(fixture.find("Geometries")))
    lines += list(mode_lines(fixture))
    lines += [f"revision {r.get('Date')}: {r.get('Text')}" for r in fixture.iter("Revision")]
    return "\n".join(lines)


if __name__ == "__main__":
    print(describe(sys.argv[1]))
