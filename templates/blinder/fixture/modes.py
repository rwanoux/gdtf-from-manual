"""DMX modes, transcribed from the manual's DMX chart (TODO pages).

Whole-fixture channels sit on "Body"; per-cell channels on the referenced Beam "Cell"
with offsets 1..CELL_CHANNELS: the GeometryReference Breaks (geometry.py) move each cell
to its address. GDTF gives each reference ONE offset per DMX break: two modes whose cell
channels start at different addresses need a second top-level Beam and its own references.
"""
from fixture.geometry import CELL_COUNT
from gdtf_kit import channel_kit as k
from gdtf_kit.dmx import Mode, rows

MODES = [
    Mode("1ch", "All cells", rows(("1", k.dimmer("Body"))), geometry="Bracket"),
    Mode(f"{CELL_COUNT}ch", "One dimmer per cell", rows(("1", k.dimmer("Cell"))), geometry="Bracket"),
]
