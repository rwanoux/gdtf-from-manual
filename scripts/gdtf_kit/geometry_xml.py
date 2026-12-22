"""<Geometries>: writes the Node tree of gdtf_kit.geometry."""
from gdtf_kit.xml_kit import fmt, matrix, sub


def value(raw):
    return fmt(raw) if isinstance(raw, float) else raw


def write_node(parent, node):
    attrs = {k: value(v) for k, v in node.attrs.items()}
    element = sub(parent, node.tag, Name=node.name, Model=node.model,
                  Position=matrix(node.at, node.rot), **attrs)
    for dmx_break, offset in node.breaks:
        sub(element, "Break", DMXOffset=offset, DMXBreak=dmx_break)
    for target, from_pin, to_pin in node.pins:
        sub(element, "PinPatch", ToWiringObject=target, FromPin=from_pin, ToPin=to_pin)
    for child in node.children:
        write_node(element, child)


def geometries(fixture, tree):
    node = sub(fixture, "Geometries")
    for top in tree:
        write_node(node, top)
