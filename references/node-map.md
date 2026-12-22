# Where each fact goes: GDTF 1.2 node, attribute, type

For every value read in the documents, ask two questions: which node of the standard
holds it, and with which type. This page answers both for the usual facts; the full
tables are in `gdtf-spec.md` (search "Table N."). The Python module that writes each
part is given in brackets.

## Contents

- Value types
- FixtureType and revisions
- PhysicalDescriptions
- Wheels
- Models
- Geometries (tree, beam, wiring, extras)
- DMX modes
- Protocols
- What has no node

## Value types (spec Table 1)

| Type | Form | Pitfall |
|---|---|---|
| Name | text | Annex C forbids `. , ! $ & ? [ \ ] ^ { \| } ~`: "1.4 m cord" → "140 cm cord", "LEDs 1,2" → "LEDs 1+2" |
| Float | `0.015` | dot as separator, metres / kg / degrees / lumens as the table says |
| Int | `188` | thumbnail offsets are Int |
| DMXValue | `128/1` | `value/bytes`: `32768/2` = 16 bit centre; an 8 bit chart value n is `n/1` |
| Matrix | `{a,b,c,tx}{d,e,f,ty}{g,h,i,tz}{0,0,0,1}` | 4×4 rows, metres; rotation Rz·Ry·Rx (`xml_kit.matrix`) |
| Rotation (Facet) | `{a,b,x}{c,d,y}{0,0,1}` | 3×3 2D affine, not 4×4 (`wheels.facet_rotation`) |
| ColorCIE | `x,y,Y` | Y in % of the reference (emitter: all emitters at full = 100) |
| Node | `Name.Name` | link by names along the tree: `Base_Dimmer.Dimmer.Dimmer` |
| Enum | one of the listed words | `validate/structure.py` ENUMS holds them |

## FixtureType and revisions (Tables 3-4, 68) [identity.py]

| Fact | Node / attribute |
|---|---|
| Model name, short name, long name | FixtureType `Name`, `ShortName`, `LongName` |
| Brand on the device | `Manufacturer` (the brand, not the distributor; note the distributor in NOTES.md) |
| Free text: source, optics, power, IP rating, ambient and housing temperatures, safety distances, fuse letter | `Description` (English) |
| Unique ID | `FixtureTypeID` (uuid, generated once by `gdtf.py new`, never changed) |
| Accessories mount on it (top hat, barndoor frame) | `CanHaveChildren` Yes / No |
| Picture | `Thumbnail` + `thumbnail.png` / `.svg`, `ThumbnailOffsetX/Y` (Int, SVG units) [automatic] |
| History | `Revisions/Revision` Text, Date (UTC), UserID, ModifiedBy [REVISIONS] |

## PhysicalDescriptions (Tables 15-31) [physical.py, colours.py]

| Fact | Node / attribute |
|---|---|
| LED colours (raw dies), die part | `Emitters/Emitter` Name, `Color` (ColorCIE), `DominantWaveLength` (nm, coloured dies), `DiodePart` |
| Measured spectra | `Emitter/Measurement` + `MeasurementPoint` (WaveLength, Energy) |
| Subtractive filters (CMY flags, colour wheel glass) | `Filters/Filter` Name, Color, Measurement (Transmission) |
| Colour space, gamut; calibrated primaries and white | `ColorSpace` (Mode sRGB / Custom, Red / Green / Blue / WhitePoint ColorCIE), `Gamuts/Gamut` Points |
| Named dimmer curves | `DMXProfiles/DMXProfile` + `Point` (DMXPercentage, CFC0-3; see reader-quirks.md for the scale) |
| CRI / TM-30 | `CRIs/CRIGroup` ColorTemperature + `CRI` CES, ColorRenderingIndex |
| Weight | `Properties/Weight` Value (kg) |
| Ambient temperature range | `Properties/OperatingTemperature` Low, High (°C) |
| Feet height | `Properties/LegHeight` Value (m) |

`Properties/PowerConsumption` has no attribute table in the spec: the power goes on the
inlet WiringObject (ElectricalPayLoad) and the Beam (PowerConsumption).

## Wheels (Tables 9-14) [wheels.py]

| Fact | Node / attribute |
|---|---|
| Colour wheel slot | `Wheel/Slot` Name, `Color` (ColorCIE, Y = transmission %) or `Filter` link |
| Gobo | `Slot` `MediaFileName` (PNG in `wheels/`, name without extension) |
| Prism | `Slot/Facet` Color, Rotation (3×3) |
| Animation wheel | `Slot/AnimationSystem` P1, P2, P3, Radius |
| Colour macros without a wheel | a virtual wheel: one Slot per macro, so the ChannelSets get `WheelSlotIndex` |

## Models (Table 33) [automatic: models_xml.py from the GLB files]

Length / Width / Height come from the meshes, PrimitiveType "Undefined", File = stem, the
SVG offsets from the views. See modelling.md for the mesh rules.

## Geometries (Tables 34-55) [geometry.py, layout.py, panel.py]

Positions in metres, relative to the parent, fixture drawn hanging (beam toward -Z).

| Fact | Geometry type |
|---|---|
| Static part (base, body, bracket) | `Geometry` |
| Pan / tilt / any DMX-driven rotation or movement | `Axis` (the channel's geometry) |
| Light output | `Beam`: LampType, PowerConsumption (W), LuminousFlux (lm), ColorTemperature (K), BeamAngle, FieldAngle (°), BeamRadius (m), BeamType (Wash / Spot / PC / Fresnel / Rectangle / Glow / None), ColorRenderingIndex, EmitterSpectrum |
| Several identical emitters with their own channels | one top-level Beam + `GeometryReference` per emitter with `Break` (DMXBreak, DMXOffset) |
| Connector, inlet, outlet, fuse | `WiringObject`: ConnectorType (Annex D), ComponentType, SignalType, PinCount, SignalLayer, ElectricalPayLoad, voltage / frequency ranges, CosPhi, FuseCurrent, FuseRating, Orientation, WireGroup; `PinPatch` children |
| Box contents (brackets, cords) | `Inventory` Count |
| Rigging point | `Magnet` |
| Motorised shutters / blades | `Geometry` with the Blade channels on it (Annex B Shapers) |
| Laser | `Laser` (Table 47 protocols) |
| Display, media server output | `Display`, `MediaServerLayer`... (Tables 45-46, 53-55) |

## DMX modes (Tables 56-66) [modes.py, channel_kit.py]

| Fact in the DMX chart | Node / attribute |
|---|---|
| Mode name, footprint | `DMXMode` Name, Description, Geometry (the root the mode drives) |
| One row of the chart | `DMXChannel` Offset ("1,2" coarse, fine), DMXBreak, Highlight, InitialFunction; name `<Geometry>_<Attribute>` |
| The attribute it controls | `LogicalChannel` Attribute (Annex B), Snap, Master (Grand / Group / None), MibFade |
| A value range with one meaning | `ChannelFunction` Name, Attribute, DMXFrom, Default, PhysicalFrom / PhysicalTo, OriginalAttribute (the manual's wording), Emitter / Filter / Wheel / DMXProfile links, ModeMaster + ModeFrom / ModeTo |
| A named step inside a range | `ChannelSet` Name, DMXFrom, PhysicalFrom / To, WheelSlotIndex |
| "Only active when channel X is ..." | `ChannelFunction` ModeMaster (one master only: note the other conditions in NOTES.md) |
| Two channels combined (master dimmer × pixel dimmer) | `Relations/Relation` Type Multiply / Override |
| "Hold value N for 5 s to trigger" | `FTMacros/FTMacro` + `MacroDMX` steps (`dmx.control_macros`) |
| Not an Annex B attribute | custom AttributeDefinition (CUSTOM_ATTRIBUTES in modes.py), only when nothing fits |

## Protocols (Tables 69-73) [identity.py PROTOCOLS]

RDM: `FTRDM` ManufacturerID + DeviceModelID (both required: leave FTRDM out when the
model ID is not published), `SoftwareVersionID` + `DMXPersonality`. Art-Net / sACN:
`Map` Key / Value only when not 1:1. CITP, PosiStageNet, OSC as the manual says.

## What has no node

Mechanical tilt range of a stirrup, manual zoom range, IP rating, safety distances,
fan noise, colour of the housing beyond the meshes: write them in `Description` (when
useful to a user) and in NOTES.md.
