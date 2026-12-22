"""Geometry tree of a fixture (GDTF Tables 34-55): what fixture/geometry.py declares.

Positions are GDTF coordinates in metres, relative to the parent: +Z up, the fixture
hanging (beam toward -Z), +Y toward the back, rotations in degrees (Rz @ Ry @ Rx).
The same tree feeds description.xml, the Blender assembly and the model instance counts,
so the 3D preview and the XML cannot drift apart.
"""
from dataclasses import dataclass, field

# GDTF Builder (gdtf-share.com) reads Orientation and WireGroup as mandatory on every
# WiringObject and writes these values when nothing is known (see references/reader-quirks.md)
WIRING_READER_DEFAULTS = dict(Orientation="Left", WireGroup="")


@dataclass
class Node:
    tag: str
    name: str
    model: str | None = None
    at: tuple = (0.0, 0.0, 0.0)
    rot: tuple = (0.0, 0.0, 0.0)
    attrs: dict = field(default_factory=dict)       # other attributes of the tag's table
    children: list = field(default_factory=list)
    breaks: list = field(default_factory=list)      # GeometryReference: [(DMXBreak, DMXOffset)]
    pins: list = field(default_factory=list)        # WiringObject: [(ToWiringObject, FromPin, ToPin)]

    def add(self, *children):
        self.children.extend(children)
        return self


def geometry(name, model=None, at=(0, 0, 0), rot=(0, 0, 0), children=(), tag="Geometry", **attrs):
    return Node(tag, name, model, tuple(at), tuple(rot), attrs, list(children))


def axis(name, model=None, at=(0, 0, 0), rot=(0, 0, 0), children=()):
    return geometry(name, model, at, rot, children, tag="Axis")


def beam(name, model=None, at=(0, 0, 0), rot=(0, 0, 0), children=(), **photometry):
    """photometry: Table 41 attributes (LampType, LuminousFlux, BeamAngle, BeamType...)."""
    return geometry(name, model, at, rot, children, tag="Beam", **photometry)


def reference(name, target, at=(0, 0, 0), rot=(0, 0, 0), breaks=(), model=None):
    """GeometryReference to a top-level geometry; breaks = [(DMXBreak, DMXOffset)]."""
    node = geometry(name, model, at, rot, tag="GeometryReference", Geometry=target)
    node.breaks = list(breaks)
    return node


def wiring(name, model=None, at=(0, 0, 0), rot=(0, 0, 0), **electrical):
    """WiringObject: Table 50 attributes; the GDTF Builder defaults fill what is unknown."""
    return geometry(name, model, at, rot, tag="WiringObject", **(WIRING_READER_DEFAULTS | electrical))


def loop_through(source, target):
    """Pin n of source on pin n of target (usual for XLR / powerCON / etherCON through ports)."""
    pin_count = int(source.attrs["PinCount"])
    source.pins += [(target.name, pin, pin) for pin in range(1, pin_count + 1)]


# Rotation of a library connector model (it faces -Y, top toward +Z) so it faces out of
# a face of the fixture drawn hanging, upright once the fixture stands on the floor.
# Key = outward normal of the face, in the frame of the geometry that carries the panel.
FACE_ROT = {"+y": (180, 0, 0), "-y": (180, 0, 180), "+x": (180, 0, -90), "-x": (180, 0, 90),
            "+z": (-90, 0, 0), "-z": (90, 0, 0)}


def panel(parts, wiring_data, through_links=None):
    """parts: {name: (model, at, rot)}. A name found in wiring_data becomes a WiringObject
    with that electrical data, any other a plain Geometry (power switch, display); then
    the loop-through pins: {input name: output name}, for the pairs both on the panel
    (wiring_data may describe more parts than a given fixture carries)."""
    nodes = {}
    for name, (model, at, rot) in parts.items():
        if name in wiring_data:
            nodes[name] = wiring(name, model, at, rot, **wiring_data[name])
        else:
            nodes[name] = geometry(name, model, at, rot)
    for source, target in (through_links or {}).items():
        if source in nodes and target in nodes:
            loop_through(nodes[source], nodes[target])
    return list(nodes.values())


def inventory(name, model=None, at=(0, 0, 0), rot=(0, 0, 0), count=1):
    return geometry(name, model, at, rot, tag="Inventory", Count=count)


def magnet(name, at=(0, 0, 0), rot=(0, 0, 0), model=None):
    return geometry(name, model, at, rot, tag="Magnet")


def walk(nodes, parents=()):
    """(node, parents) for every node of the tree, depth first."""
    for node in nodes:
        yield node, parents
        yield from walk(node.children, parents + (node,))


def top_level(tree, name):
    for node in tree:
        if node.name == name:
            return node
    raise KeyError(f"no top-level geometry '{name}'")


def model_instances(tree, root_name=None):
    """{model: count} of the device: walk from the mode geometry (default: the first one),
    a GeometryReference adds one more instance of every model under its target."""
    counts = {}

    def visit(nodes):
        for node in nodes:
            if node.model:
                counts[node.model] = counts.get(node.model, 0) + 1
            if node.tag == "GeometryReference":
                visit([top_level(tree, node.attrs["Geometry"])])
            visit(node.children)

    visit([top_level(tree, root_name) if root_name else tree[0]])
    return counts
