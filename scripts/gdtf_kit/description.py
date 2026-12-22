"""Build description.xml (GDTF DataVersion 1.2) from a loaded fixture project.

FixtureType children in the order of spec Table 4: AttributeDefinitions, Wheels,
PhysicalDescriptions, Models, Geometries, DMXModes, Revisions, FTPresets, Protocols.
Model sizes come from package/models/gltf/*.glb: build the meshes first.
"""
import json
import xml.etree.ElementTree as ET

from gdtf_kit.attribute_definitions import attribute_definitions
from gdtf_kit.dmx_xml import dmx_modes
from gdtf_kit.geometry_xml import geometries
from gdtf_kit.models_xml import models
from gdtf_kit.physical import physical_descriptions
from gdtf_kit.wheels import wheels
from gdtf_kit.xml_kit import sub

MODIFIED_BY = "gdtf-from-manual"
PROTOCOL_ORDER = ("FTRDM", "Art-Net", "sACN", "PosiStageNet", "OpenSoundControl", "CITP")


def thumbnail_attributes(project):
    """Thumbnail + offsets: package/thumbnail.json (written by 'gdtf.py thumbs') holds the
    insertion point of the fixture origin in the thumbnail, in pixels from the top left."""
    if not (project.package / "thumbnail.png").exists():
        return {}
    offsets = project.package / "thumbnail.json"
    data = json.loads(offsets.read_text()) if offsets.exists() else {}
    return dict(Thumbnail="thumbnail", ThumbnailOffsetX=data.get("x"), ThumbnailOffsetY=data.get("y"))


def fixture_type(root, project):
    attrs = dict(project.identity.IDENTITY)
    attrs = thumbnail_attributes(project) | attrs   # IDENTITY may force the offsets
    return sub(root, "FixtureType", **attrs)


def revisions(fixture, project, date):
    node = sub(fixture, "Revisions")
    for when, text in project.identity.REVISIONS:
        sub(node, "Revision", Text=text, Date=when or date, UserID="0", ModifiedBy=MODIFIED_BY)


def rdm(protocols, data):
    node = sub(protocols, "FTRDM", ManufacturerID=data["ManufacturerID"], DeviceModelID=data["DeviceModelID"])
    for software, personalities in data.get("software", []):
        version = sub(node, "SoftwareVersionID", Value=software)
        for value, mode in personalities:
            sub(version, "DMXPersonality", Value=value, DMXMode=mode)


def protocols(fixture, project):
    """PROTOCOLS = {"Art-Net": [(key, value)], "sACN": [...], "FTRDM": {...}}; maps only
    when the protocol values differ from DMX 1:1."""
    table = getattr(project.identity, "PROTOCOLS", {})
    if not table:
        return
    node = sub(fixture, "Protocols")
    for name in sorted(table, key=PROTOCOL_ORDER.index):
        if name == "FTRDM":
            rdm(node, table[name])
            continue
        protocol = sub(node, name)
        for key, value in table[name]:
            sub(protocol, "Map", Key=key, Value=value)


def build(project, date):
    root = ET.Element("GDTF", DataVersion="1.2")
    fixture = fixture_type(root, project)
    attribute_definitions(fixture, project.modes, project.custom_attributes)
    wheels(fixture, project.wheels)
    physical_descriptions(fixture, project.physical)
    models(fixture, project)
    geometries(fixture, project.tree)
    dmx_modes(fixture, project.modes, {w.name: w for w in project.wheels})
    revisions(fixture, project, date)
    protocols(fixture, project)
    return root
