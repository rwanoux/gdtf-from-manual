"""PhysicalDescriptions (GDTF Tables 15-31): emitters, DMX profiles, properties.

Write only what the documents support. Usually left out: Filters (no subtractive
mixing), ColorSpace / Gamuts (no measurement), CRIs (no TM-30 table), Connectors
(obsolete since GDTF 1.2: the WiringObject geometries of geometry.py replace them).
"""
from fixture import colours, layout as L
from gdtf_kit.physical import Emitter, Physical

DIODE_PART = None   # the manual's or datasheet's wording of the LED part, e.g. "OSRAM OSTAR RGBW"

PHYSICAL = Physical(
    emitters=[Emitter(name, colours.emitter_colours()[name], colours.dominant(name), DIODE_PART)
              for name in colours.EMITTERS],
    # Point = (DMXPercentage, CFC0, CFC1, CFC2, CFC3), x = DMX 0..1, output 0..100 %:
    # DMXProfile("Square", [(0, 0, 0, 100, 0)]) when the manual names dimmer curves
    dmx_profiles=[],
    operating_temperature=(None, 40),   # TODO manual: (min, max) ambient degrees C
    weight=None,                        # TODO manual: kg
    leg_height=L.LEG_HEIGHT,            # feet / bracket under the fixture standing on the floor, m
)
