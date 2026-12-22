"""Structure checks: DataVersion, child order, Name characters (Annex C), attributes
known by the spec tables, enumerated values."""
from gdtf_kit import spec_nodes

SECTION_ORDER = ["AttributeDefinitions", "Wheels", "PhysicalDescriptions", "Models",
                 "Geometries", "DMXModes", "Revisions", "FTPresets", "Protocols"]
PHYSICAL_ORDER = ["Emitters", "Filters", "ColorSpace", "AdditionalColorSpaces", "Gamuts",
                  "DMXProfiles", "CRIs", "Connectors", "Properties"]
FORBIDDEN_IN_NAME = set(".,!$&?[\\]^{|}~")     # Annex C: not allowed in a Name
ENUMS = {
    ("FixtureType", "CanHaveChildren"): {"Yes", "No"},
    ("Attribute", "PhysicalUnit"): {
        "None", "Percent", "Length", "Mass", "Time", "Temperature", "LuminousIntensity",
        "Angle", "Force", "Frequency", "Current", "Voltage", "Power", "Energy", "Area",
        "Volume", "Speed", "Acceleration", "AngularSpeed", "AngularAccc", "WaveLength",
        "ColorComponent"},
    ("Beam", "LampType"): {"Discharge", "Tungsten", "Halogen", "LED"},
    ("Beam", "BeamType"): {"Wash", "Spot", "None", "Rectangle", "PC", "Fresnel", "Glow"},
    ("Model", "PrimitiveType"): {"Undefined", "Cube", "Cylinder", "Sphere", "Base", "Yoke",
                                 "Head", "Scanner", "Conventional", "Pigtail", "Base1_1",
                                 "Scanner1_1", "Conventional1_1"},
    ("WiringObject", "ComponentType"): {"Input", "Output", "PowerSource", "Consumer", "Fuse",
                                        "NetworkProvider", "NetworkInput", "NetworkOutput",
                                        "NetworkInOut"},
    ("WiringObject", "FuseRating"): {"B", "C", "D", "K", "Z"},
    ("WiringObject", "Orientation"): {"Left", "Right", "Top", "Bottom"},
    ("LogicalChannel", "Snap"): {"Yes", "No", "On", "Off"},
    ("LogicalChannel", "Master"): {"None", "Grand", "Group"},
    ("Relation", "Type"): {"Multiply", "Override"},
    ("Measurement", "InterpolationTo"): {"Linear", "Step", "Log"},
    ("ColorSpace", "Mode"): {"Custom", "sRGB", "ProPhoto", "ANSI"},
}


def child_order(report, parent, order, what):
    if parent is None:
        return
    tags = [child.tag for child in parent]
    unknown = [t for t in tags if t not in order]
    report.check(not unknown, f"unknown {what} children {unknown}")
    known = [t for t in tags if t in order]
    report.check(known == sorted(known, key=order.index), f"{what} order {tags}")


def check_names(report, root):
    for el in root.iter():
        name = el.get("Name")
        if name and FORBIDDEN_IN_NAME & set(name):
            report.errors.append(f"forbidden character in Name '{name}' ({el.tag}, Annex C)")


def check_attributes(report, root):
    for el in root.iter():
        names = spec_nodes.allowed(el.tag)
        if names is None:
            report.warnings.append(f"<{el.tag}> is not a GDTF 1.2 node")
            continue
        unknown = set(el.attrib) - set(names)
        report.check(not unknown, f"<{el.tag} Name='{el.get('Name')}'> unknown attributes {sorted(unknown)}")
        for attr, value in el.attrib.items():
            allowed_values = ENUMS.get((el.tag, attr))
            report.check(allowed_values is None or value in allowed_values,
                         f"<{el.tag} Name='{el.get('Name')}'> {attr}='{value}' not in {sorted(allowed_values or [])}")


def check_structure(report, root):
    fixture = root.find("FixtureType")
    report.check(root.get("DataVersion") == "1.2", f"DataVersion {root.get('DataVersion')}")
    report.check(fixture is not None, "no FixtureType")
    if fixture is None:
        return None
    child_order(report, fixture, SECTION_ORDER, "FixtureType")
    child_order(report, fixture.find("PhysicalDescriptions"), PHYSICAL_ORDER, "PhysicalDescriptions")
    for mandatory in ("AttributeDefinitions", "PhysicalDescriptions", "Models", "Geometries", "DMXModes"):
        report.check(fixture.find(mandatory) is not None, f"missing <{mandatory}>")
    check_names(report, root)
    check_attributes(report, root)
    return fixture
