"""Rear panel parts: electrical data (GDTF WiringObject, Table 50) and positions.

Sources: manual p.12 (rear panel legend), p.50 (specifications: 100-240 V AC 50/60 Hz,
460 W, fuse T6.3AL/250V, XLR 3/5-pin in / out, RJ-45, PowerCON TRUE1 in / out).
Positions and models: layout.PANEL_PARTS; a part missing from WIRING (the power switch)
has no ComponentType in GDTF and becomes a plain Geometry.
SignalLayer: wiring objects of the same layer are connected inside the device.
GDTF Builder habits followed (references/reader-quirks.md): Consumer on the power inlet,
NetworkInput / NetworkOutput for the DMX ports.
"""
POWER, DMX, NETWORK = 1, 2, 3

WIRING = {
    # CosPhi is published nowhere: 1 (no reactive part) is the neutral value
    "Power In": dict(ConnectorType="PowerconTRUE1", ComponentType="Consumer", SignalType="Power",
                     PinCount=3, ElectricalPayLoad=460, VoltageRangeMax=240, VoltageRangeMin=100,
                     FrequencyRangeMax=60, FrequencyRangeMin=50, SignalLayer=POWER, CosPhi=1),
    "Power Out": dict(ConnectorType="PowerconTRUE1", ComponentType="Output", SignalType="Power",
                      PinCount=3, SignalLayer=POWER),
    # A fuse has no connector (Table 50) and 2 terminals. FuseRating only knows breaker
    # curves B / C / D / K / Z: C is the closest to a T (time-lag) fuse.
    "Fuse": dict(ConnectorType="", ComponentType="Fuse", SignalType="Power", PinCount=2,
                 SignalLayer=POWER, FuseCurrent=6.3, FuseRating="C"),
    "DMX In 3-pin": dict(ConnectorType="XLR3", ComponentType="NetworkInput", SignalType="DMX512",
                         PinCount=3, SignalLayer=DMX),
    "DMX Out 3-pin": dict(ConnectorType="XLR3", ComponentType="NetworkOutput", SignalType="DMX512",
                          PinCount=3, SignalLayer=DMX),
    "DMX In 5-pin": dict(ConnectorType="XLR5", ComponentType="NetworkInput", SignalType="DMX512",
                         PinCount=5, SignalLayer=DMX),
    "DMX Out 5-pin": dict(ConnectorType="XLR5", ComponentType="NetworkOutput", SignalType="DMX512",
                          PinCount=5, SignalLayer=DMX),
    "Ethernet": dict(ConnectorType="RJ45", ComponentType="NetworkInOut", SignalType="Protocol",
                     PinCount=8, SignalLayer=NETWORK),
}

# Loop-through outputs: pin n of the input on pin n of the output. Usual practice for
# PowerCON TRUE1 and XLR through ports; the manual does not draw the internal wiring.
THROUGH_LINKS = {"Power In": "Power Out", "DMX In 3-pin": "DMX Out 3-pin",
                 "DMX In 5-pin": "DMX Out 5-pin"}
