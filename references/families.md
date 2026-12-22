# Fixture families: which template, what it builds

`gdtf.py new <project> --family <name> ...` copies templates/common plus the family's
fixture/layout.py, geometry.py, modes.py, parts.py (and colours.py for white-light
families). Every template builds a valid GDTF as is (generic values): replace the values,
keep the structure, extend it where the manual asks.

## Contents

- Choosing a family
- moving_head, par, bar, profile, pc_fresnel, blinder, strobe
- Multi-instance (pixels, cells, segments)
- Hybrids and cases no template covers

## Choosing a family

| The fixture | Family | Also look at |
|---|---|---|
| Moving head: wash, spot, beam, hybrid, pixel wash | `moving_head` | examples/infinity-iw-1240 (pixel wash: 12 referenced beams) |
| LED PAR, fixed wash, fixed spot with a round body | `par` | |
| LED bar, batten, pixel bar, linear wash | `bar` | |
| Profile / ellipsoidal / leko (LED or tungsten) | `profile` | |
| PC, Fresnel (LED or tungsten) | `pc_fresnel` | |
| Blinder, audience blinder, molefay, DWE cells | `blinder` | |
| Strobe (xenon or LED), strobe-wash with segments | `strobe` | blinder for the segment pattern |
| Moving bar, moving matrix | `moving_head` (yoke + head) with the bar's pixel references in the head | |
| Followspot, cyc light, LED panel, matrix | the closest body + multi-instance; describe the choice in NOTES.md | |

## moving_head

Tree: `Base` (Geometry) > `Yoke` (Axis, pan) > `Head` (Axis, tilt) > `Beam` (model Lens);
rear panel WiringObjects on the base; omega brackets as Inventory, clamp points as Magnet.
Origin: centre of the base plate. Layout keys: BASE, FEET, HANDLES, BEARING, YOKE, HUB,
HEAD (drum: radius, front_z, rear_z, bezel, rear cone, vent bands), LENS, PANEL_PARTS,
OMEGA. The layout asserts that the head clears the yoke arms and crossbar when it tilts.
Modes start with pan / tilt 16 bit, P/T speed, dimmer, shutter, RGBW, zoom, control.
Spot / profile moving heads: add wheels.py (colour, gobo, prism), Focus, Iris, Frost,
Blade channels; a long box-shaped head: replace the Head builder with a `rounded_slab` or
`block` part (modelling.md).

## par

Tree: `Bracket` (stirrup, root) > `Body` (Geometry at the pivot) > `Beam` (model Lens);
connectors on the rear (+Z) face; one Magnet at the clamp bolt. Origin: top of the
stirrup crossbar. Layout: STIRRUP, KNOB, BODY (drum), LENS, PANEL_PARTS. The tilt of a
stirrup is set by hand: no Axis, the user rotates the fixture in the visualiser. Modes:
6ch dimmer + RGBW + strobe, 4ch RGBW. Several LED cells with separate control: blinder
pattern (references with breaks).

## bar

Tree: `Body` (root) > `Pixel n` (GeometryReference to the top-level Beam `Pixel`, one
Break per DMX break), connectors on the end caps, omega brackets + Magnets on top.
Origin: centre of the top face; length along X; pixels face -Z. Layout: BODY, END_CAP,
PIXEL_COUNT, PIXEL (rect / round / hex lens), PANEL_PARTS (face "+x" / "-x"), OMEGA.
Modes: whole-bar 6ch on Body, per-pixel RGBW on the referenced Pixel (offsets 1-4,
PIXEL_BREAK_OFFSETS in geometry.py). Many pixels: keep each Pixel model small (rect lens:
8 vertices at default; round lens: `segments={"default": 8, "high": 24}`).

## profile

Tree: `Bracket` > `Body` (lens tube, gate block with four shutter handles, lamp house) >
`Beam` (BeamType Spot). Origin: top of the stirrup. Layout: STIRRUP, KNOB, TUBE, GATE,
SHUTTERS, HOUSING, LENS. A hard-edged beam: FieldAngle close to BeamAngle (write the
manual's figures, not the Gaussian estimate). Manual zoom and shutters are not DMX: their
ranges go into Description and NOTES.md. Gobo slot, iris slot: high-level recesses on the
gate if the photos show them.

## pc_fresnel

Tree: `Bracket` > `Body` (drum + optional REAR lamp house drum) > `Beam` (BeamType Fresnel
or PC, layout BEAM_TYPE). LENS fresnel = ring count at the high level, 0 for a PC lens.
Bicolour LED: two white emitters and a CTC channel (colours.py CCT_RANGE). Motorised zoom
→ Zoom channel; manual zoom → Description + NOTES.md. Barndoors are an accessory: leave
them out unless they ship with the fixture (then an Inventory and a model of your own).

## blinder

Tree: `Bracket` > `Body` (block behind the cells) > `Cell n` (references to the top-level
Beam `Cell`: square bezel, reflector cup, lamp). Grid COLUMNS × ROWS, CELL size, FRONT_Z.
Modes: 1ch on Body, one dimmer per cell on Cell (CELL_BREAK_OFFSETS). Tungsten-look LED or
DWE lamps: LampType, warm white emitter (colours.py).

## strobe

Tree: `Bracket` > `Body` (block, side vents) > `Beam` (model Lens: rectangular emitting
plate, BeamType Rectangle). Modes: intensity, flash duration, flash rate. Segmented / pixel
strobes: EMITTER_MODEL = "Segment" + references with breaks, as the blinder cells.
Xenon: LampType Discharge.

## Multi-instance (pixels, cells, segments)

The standard way (spec Listing 1), used by bar, blinder and the iW-1240 example:

1. one top-level Beam (second element of TREE), its model the emitter (Pixel / Cell);
2. one GeometryReference per emitter under the body, at the emitter's position, with
   `breaks=[(DMXBreak, DMXOffset)]`;
3. in modes.py, the per-emitter channels sit on the top-level Beam's name with offsets
   1..k: the reference of emitter n moves them to DMXOffset(n).

The check counts every instance in the vertex budget and validates the address coverage of
each mode (gaps and overlaps).

## Hybrids and cases no template covers

Start from the closest family and change geometry.py / parts.py: the kit is plain Python.
Keep the conventions (hanging axes, origins, one model per moving or repeated part,
layout.py as the single source of dimensions) and write the reasoning in NOTES.md.
