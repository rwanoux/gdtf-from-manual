# Reader quirks and spec gaps

What the standard leaves open or what readers (the GDTF Builder of gdtf-share.com first)
demand beyond it. The kit already applies every point below; this page says why, so a
deviation is a choice, not an accident.

## GDTF Builder (gdtf-share.com)

**WiringObject attributes it treats as mandatory** (the spec gives them no default):

- always: `ConnectorType`, `PinCount`, `Orientation`, `WireGroup`;
- Fuse: `FuseCurrent`, `FuseRating`;
- Consumer: `ElectricalPayLoad`, `VoltageRangeMin/Max`, `FrequencyRangeMin/Max`, `CosPhi`.

`geometry.wiring()` fills `Orientation="Left"` and `WireGroup=""` (the Builder's own
defaults) and `validate/wiring.py` checks the rest. Missing ones show up in the Builder as
"Mandatory XML attribute missing".

**How the Builder writes a fixture's power and data** (read from Builder exports, used
as habits, never as data):

- the power inlet itself is the `Consumer` (it carries the load), no invented internal
  power supply object;
- DMX ports are `NetworkInput` / `NetworkOutput` (the spec also allows Input / Output);
- Ethernet is `NetworkInOut`, SignalType `Protocol`.

**Values with no published source**: `CosPhi` = 1 (neutral; a PFC supply is about
0.95-0.98); `FuseRating` only knows breaker curves B / C / D / K / Z: a time-lag "T" fuse
maps to `C`, the "T" stays in Description. A fuse has no connector: `ConnectorType=""`,
`PinCount=2`.

**DMXProfile points**: the spec does not give the scale. The Builder help ("DMX Profile
Properties") uses x = DMX from 0 to 1, `DMXPercentage` in %, output in %:
`Point(DMXPercentage=0, CFC0=0, CFC1=100, ...)` = linear. Square = CFC2 100; inverse
square = CFC1 200, CFC2 -100.

## Spec details that trip writers

- **Facet Rotation** is a 3×3 matrix (2D affine), not the 4×4 Matrix type.
- **ThumbnailOffsetX/Y** are Int in the units of thumbnail.svg (the kit draws it 1:1 in
  mm): the fixture origin inside the picture.
- **One DMX offset per break per GeometryReference**: two modes whose per-pixel channels
  start at different addresses on the same break cannot share references. Either put the
  second mode on another break (as Art-Net modes often are), or add a second top-level
  Beam with its own references.
- **ModeMaster takes one master**: a manual condition on two channels keeps the main one;
  write the others in NOTES.md.
- **WheelSlotIndex** "shall" be set on wheel functions: a crossfade between two slots has
  no slot of its own and stays without index (accepted deviation, note it).
- **Channel names** are `<Geometry>_<Attribute of the first logical channel>`; links use
  `channel.logical.function` names.
- **Names**: Annex C characters are forbidden in every Name (see node-map.md).
- **`Properties/PowerConsumption`**: listed by some readers, no attribute table in the
  spec: not written.
- **Archive name**: `<Manufacturer>@<Name>@<label>.gdtf`, description.xml at the root,
  models in `models/gltf`, `gltf_low`, `gltf_high`, `svg`, `svg_front`, `svg_side`.

## Meshes

- GDTF scales every mesh file to the Model Length / Width / Height: the three levels of
  detail need the same bounding box, or one of them is stretched.
- glTF: one scene, one node, no extension, float attributes, +Y up in the file (= GDTF
  +Z); the Blender exporter settings in `build_models.py` give that.
- Budget: 1200 vertices for the whole device at the default level, instances included;
  low level about 30 % of default.
