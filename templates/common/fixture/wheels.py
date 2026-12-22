"""Wheels (GDTF Tables 9-14): colour and gobo wheels, animation wheels, prisms, and the
"virtual" wheel of colour macros (lets the macro ChannelSets point to a slot colour).

Empty until the manual lists wheel slots. Example:
    from gdtf_kit.wheels import Facet, Slot, Wheel
    WHEELS = [Wheel("Colour Wheel 1", [Slot("Open", "0.3127,0.3290,100"), Slot("Red", "0.6800,0.3100,18")]),
              Wheel("Gobo Wheel 1", [Slot("Open"), Slot("Gobo 1", media="gobo1")]),
              Wheel("Prism", [Slot("3-facet", facets=[Facet(0, 0.1, 0), Facet(120, 0.1, 0), Facet(240, 0.1, 0)])])]
Slot media: package/wheels/<media>.png, named without extension (made from the manual's gobo pictures, never copied
from a third-party GDTF).
"""
WHEELS = []
