"""PhysicalDescriptions: emitters, DMX profiles, properties.

Not written, nothing to fill them from: Filters (no subtractive mixing), ColorSpace and
Gamuts (no measurement), CRIs (no TM-30 data), Connectors (obsolete: WiringObject).
"""
from fixture import colours
from gdtf_kit.physical import DMXProfile, Emitter, Physical

DIODE_PART = "OSRAM OSTAR RGBW 4-in-1"   # manual wording; exact part number not published

# Dimmer curves of the Functions channel (manual: names only). Usual meanings, GDTF
# Builder scale (help "DMX Profile Properties"): x = DMX 0..1, DMXPercentage 0..100,
# output 0..100 %. Point = (DMXPercentage, CFC0, CFC1, CFC2, CFC3)
DMX_PROFILES = [
    DMXProfile("Linear", [(0, 0, 100, 0, 0)]),                            # 100 x
    DMXProfile("Square", [(0, 0, 0, 100, 0)]),                            # 100 x^2
    DMXProfile("Inverse square", [(0, 0, 200, -100, 0)]),                 # 100 (1 - (1 - x)^2)
    DMXProfile("S-curve", [(0, 0, 0, 200, 0), (50, 50, 200, -200, 0)]),   # GDTF Builder example
]

PHYSICAL = Physical(
    emitters=[Emitter(name, colours.emitter_colours()[name], colours.LED_DOMINANT.get(name), DIODE_PART)
              for name in colours.EMITTERS],
    dmx_profiles=DMX_PROFILES,
    operating_temperature=(None, 40),   # manual p.50: max ambient ta 40 C
    weight=16.2,                        # manual p.50
    leg_height=0.015,                   # measured on p.53
)
