"""Connectors and electrical parts (GDTF WiringObject, Table 50): electrical data here,
connector models and positions in layout.PANEL_PARTS.

Sources: TODO manual pages (rear panel legend, specifications). ConnectorType: an Annex D
name (scripts/gdtf_kit/data/connector_types.json). A part missing from WIRING (power
switch, display) becomes a plain Geometry. SignalLayer: wiring objects of the same layer
are connected inside the device. GDTF Builder habits (references/reader-quirks.md):
Consumer on the power inlet, NetworkInput / NetworkOutput on the DMX ports, CosPhi 1 when
the manual does not publish it.
"""
POWER, DMX = 1, 2
WATTS = 100                    # TODO manual: maximum power consumption, W
VOLTS, HERTZ = (100, 240), (50, 60)   # TODO manual: input voltage and frequency ranges

WIRING = {
    "Power In": dict(ConnectorType="PowerconTRUE1", ComponentType="Consumer", SignalType="Power",
                     PinCount=3, ElectricalPayLoad=WATTS, VoltageRangeMin=VOLTS[0], VoltageRangeMax=VOLTS[1],
                     FrequencyRangeMin=HERTZ[0], FrequencyRangeMax=HERTZ[1], SignalLayer=POWER, CosPhi=1),
    "Power Out": dict(ConnectorType="PowerconTRUE1", ComponentType="Output", SignalType="Power",
                      PinCount=3, SignalLayer=POWER),
    "DMX In": dict(ConnectorType="XLR3", ComponentType="NetworkInput", SignalType="DMX512",
                   PinCount=3, SignalLayer=DMX),
    "DMX Out": dict(ConnectorType="XLR3", ComponentType="NetworkOutput", SignalType="DMX512",
                    PinCount=3, SignalLayer=DMX),
}
# Other usual parts: 5-pin XLR (XLR5, PinCount 5), etherCON / RJ45 (ConnectorType "RJ45",
# ComponentType "NetworkInOut", SignalType "Protocol", PinCount 8), fuse (ConnectorType "",
# ComponentType "Fuse", PinCount 2, FuseCurrent in A, FuseRating "B"/"C"/"D"/"K"/"Z").

# Loop-through: pin n of the input on pin n of the output (usual for powerCON and XLR)
THROUGH_LINKS = {"Power In": "Power Out", "DMX In": "DMX Out"}
