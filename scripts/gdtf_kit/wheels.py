"""<Wheels> (GDTF Tables 11-14): colour, gobo, prism, animation wheels, or a virtual
wheel that gives colour macros a colour (no physical wheel needed).

Slot media (gobo images) are PNG files in package/wheels/, named without extension in
MediaFileName; intake/ crops them from the manual (see references/inputs.md).
"""
import math
from dataclasses import dataclass, field
from typing import NamedTuple

from gdtf_kit.xml_kit import fmt, sub


class Facet(NamedTuple):
    """Prism facet: 2D placement of its image in the beam, as a 3x3 Rotation (Table 13):
    {s cos a, -s sin a, x}{s sin a, s cos a, y}{0, 0, 1} (beam radius = 1)."""
    angle: float = 0.0                  # degrees, about the beam axis
    x: float = 0.0
    y: float = 0.0
    scale: float = 1.0
    color: str | None = None            # ColorCIE "x,y,Y"


@dataclass
class Slot:
    name: str
    color: str | None = None             # ColorCIE "x,y,Y" (Y in % of the open beam)
    filter: str | None = None            # link to a physical Filter
    media: str | None = None             # MediaFileName (file in package/wheels/, no extension)
    facets: list = field(default_factory=list)
    animation: tuple | None = None       # AnimationSystem (P1, P2, P3, Radius) as strings


@dataclass
class Wheel:
    name: str
    slots: list


def slot_index(wheel, slot_name):
    return [s.name for s in wheel.slots].index(slot_name) + 1


def facet_rotation(facet):
    a, k = math.radians(facet.angle), facet.scale
    rows = ((k * math.cos(a), -k * math.sin(a), facet.x), (k * math.sin(a), k * math.cos(a), facet.y), (0, 0, 1))
    return "".join("{" + ",".join(fmt(value, 6) for value in row) + "}" for row in rows)


def write_slot(wheel_node, slot):
    node = sub(wheel_node, "Slot", Name=slot.name, Color=slot.color, Filter=slot.filter,
               MediaFileName=slot.media)
    for facet in slot.facets:
        sub(node, "Facet", Color=facet.color, Rotation=facet_rotation(facet))
    if slot.animation:
        p1, p2, p3, radius = slot.animation
        sub(node, "AnimationSystem", P1=p1, P2=p2, P3=p3, Radius=fmt(radius))


def wheels(fixture, wheel_list):
    if not wheel_list:
        return
    node = sub(fixture, "Wheels")
    for wheel in wheel_list:
        wheel_node = sub(node, "Wheel", Name=wheel.name)
        for slot in wheel.slots:
            write_slot(wheel_node, slot)
