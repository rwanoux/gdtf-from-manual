"""XML attributes allowed on each GDTF node, in the order of the spec tables
(data/node_attributes.json, extracted by scripts/tools/extract_node_attributes.py).

Nodes without attributes of their own (collects such as <Geometries>, <Emitters>) are
not listed: any attribute on them is an error too.
"""
import json
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "node_attributes.json"
# Collects and containers: no XML attribute (spec tables 4, 5, 15, 28, 34, 57, 65, 69)
NO_ATTRIBUTES = {
    "AttributeDefinitions", "ActivationGroups", "FeatureGroups", "Attributes", "Wheels",
    "PhysicalDescriptions", "Emitters", "Filters", "AdditionalColorSpaces", "Gamuts",
    "DMXProfiles", "CRIs", "Connectors", "Properties", "Models", "Geometries", "DMXModes",
    "DMXChannels", "Relations", "FTMacros", "MacroDMX", "Revisions", "FTPresets", "Protocols",
    "Art-Net", "sACN", "PosiStageNet", "OpenSoundControl", "CITP",
}


@lru_cache(maxsize=1)
def tables():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def allowed(tag):
    """Attribute names of a node in table order; () for a collect; None if unknown tag."""
    if tag in tables():
        return tuple(a["name"] for a in tables()[tag]["attributes"])
    return () if tag in NO_ATTRIBUTES else None


def ordered(tag, attrs):
    """attrs in the table order of the tag; ValueError on an attribute the spec lacks."""
    names = allowed(tag)
    if names is None:
        return dict(attrs)
    unknown = sorted(set(attrs) - set(names))
    if unknown:
        raise ValueError(f"<{tag}>: not a GDTF attribute {unknown} (allowed: {', '.join(names)})")
    return {name: attrs[name] for name in names if name in attrs}


def default(tag, name):
    for attribute in tables().get(tag, {}).get("attributes", []):
        if attribute["name"] == name:
            return attribute["default"]
    return None
