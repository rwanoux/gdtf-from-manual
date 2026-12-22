# 3D models: from drawings and photos to the three levels of detail

## Contents

- Rules every mesh follows
- Coordinates and origins
- Workflow: dimensions → layout.py → parts → check
- Reading dimensions off drawings and photos
- Going beyond the family parts
- Connector library
- Pictures produced and how to check them

## Rules every mesh follows

- **Three levels**: `low` (far away, about 30 % of default), `default` (≤ 1200 vertices
  for the whole device, every instance counted), `high` (details: vents, screws, grips,
  Fresnel rings; no hard limit, keep it reasonable).
- **Same bounding box at every level**: GDTF scales each file to the Model size. An
  extreme must be a surface present at all three levels; a high-level detail that
  sticks out (screw head, knob grip) sits on a surface lowered by its height, or exists
  as a plain block at the lower levels. Circles use a multiple of 4 segments starting
  on +X so their extremes fall on vertices.
- **One model per moving or repeated part**: Base, Yoke, Head, Lens / Pixel / Cell,
  brackets. Each mesh is built in its own geometry frame.
- **Materials**: plain colours from `scripts/blender/palette.py` (no texture); override or
  add colours with `PALETTE` in `fixture/parts.py` (white housings, blue powerCON).
- `gdtf.py check` enforces the budget, the bounding boxes and the glTF rules.

## Coordinates and origins

GDTF axes, metres: +Z up, the fixture drawn **hanging** with the beam toward -Z, +Y toward
the rear (connector side of a moving head base). Each family fixes its origins (see
families.md): moving head = centre of the base plate; fixed fixtures = top of the stirrup
crossbar; bar = centre of the top face. Each child geometry is placed relative to its
parent (`at`, `rot` in geometry.py); its mesh is built around its own origin:
the Yoke from the pan axis, the Head from the tilt axis, a Lens from its emitting face.

`layout.py` is the single source of dimensions: geometry.py reads it for positions and
the Blender parts read it for shapes, so the XML and the meshes cannot drift apart.
Standing pictures (thumbnail, previews) flip the hanging fixture with `standing=True`.

## Workflow

1. Collect every dimension: overall size (specs), dimension drawing (PDF page at 400 dpi,
   DXF views in `drawing.md`), lens diameter, connector positions (rear panel photo).
2. Fill `layout.py`: replace the family's generic values, one comment per value with its
   source (page, drawing view, photo + scale reference, or "hypothesis").
3. `gdtf.py models <project> --no-renders` (a few seconds): read the GDTF_BUILD_REPORT,
   every model's bounds, then `gdtf.py describe` + `gdtf.py check`.
4. `gdtf.py models <project>` with renders (one to two minutes): look at
   `previews/front.png`, `rear.png`, `side.png` and `package/thumbnail.png` next to the
   photos. Proportions first, details second.
5. Iterate on layout.py (and parts.py when the family shape is not enough).
6. Check every one-sided part (display, connector panel, lock lever, handle) against two
   documents, a photo and a drawing view, and render the thumbnail from the photo's
   viewpoint (THUMBNAIL `direction`; the sign of x picks the side) to compare them side by
   side: a part on the mirrored face is the commonest modelling error. A fixed fixture on
   feet (Fresnel / PC with a control box): `fixed.thumbnail(L, pose="feet")`.

## Reading dimensions

- **Drawing in a PDF**: raster the page at 400 dpi (`intake.pdf.raster_page`), read the
  dimension texts; when a part has no dimension, measure it in pixels against a dimensioned
  one on the same view (state "measured on p.N, ±5 mm" in NOTES.md).
- **DXF / DWG**: `drawing.md` lists the dimension values and the view clusters with their
  sizes in drawing units; check `$INSUNITS` against one known dimension.
- **Photos only**: scale from one known dimension (overall height from the specs, lens
  diameter); prefer straight front / side shots; perspective shrinks the far side.
- **Which pose**: drawings often show a moving head with the head horizontal: its height
  then includes the head diameter, not its length.

## Going beyond the family parts

`fixture/parts.py` starts as `PARTS = family.parts(L)`. Replace one entry with a builder of
your own when the photos show a shape the family part cannot follow:

```python
from families import shapes, details
from mesh_kit import box, lathe, loft, rounded_slab, placed

def head(bm, lod):
    shapes.drum(bm, L.HEAD, lod, (0, 1, 2), 3)
    ...                                   # extra volumes, recesses at lod == "high"

PARTS["Head"] = (head, ("front", "body", "panel", "vent", "metal"))
```

Building blocks:

| Module | Parts |
|---|---|
| `families/shapes.py` | `block` (rounded box), `drum` (revolved housing with bezel, rear cone, vents), `u_bracket` (yoke / stirrup), `lens` (round + Fresnel rings, hex, rect), `cup` (reflector) |
| `families/details.py` | `feet`, `side_handles`, `pivot_discs` (hubs, knobs), `bearing`, `omega`, `face_slots` (recessed vents) |
| `mesh_kit.py` | `box`, `cylinder`, `loft`, `lathe`, `rounded_slab` (outline extruded with rounded edges), `extrude_xz`, `tube_along`, `recess_region` / `recess_faces`, `screw_head`, `placed` |

`examples/infinity-iw-1240/fixture/parts.py` is a fully custom set (drafted base faces,
louvres, honeycomb, hexagonal pixels): read it for patterns such as "cut the recesses
before adding parts that touch the same face".

## Connector library

Generic models, shared between fixtures (no fixture prefix in the file names), detailed at
the high level and a bounding block at the lower ones. Each faces -Y with its top toward
+Z; `gdtf_kit.geometry.FACE_ROT[face]` turns it to face out of a fixture face.

XLR3 / XLR4 / XLR5 male and female, etherCON RJ45, RJ45 socket, powerCON TRUE1 inlet / outlet,
powerCON NAC3 inlet (blue) / outlet (grey), IEC C14 inlet / C13 outlet, cable gland, USB A,
fuse holder, rocker switch (`gdtf_kit/library.py` LIBRARY_MODELS). A connector the
library lacks: add a builder to `scripts/blender/connectors.py` and its name to
LIBRARY_MODELS.

## Pictures and checks

| File | Made by | Use |
|---|---|---|
| `package/thumbnail.png` (1024 px, transparent) + `.svg` | `gdtf.py models` | the picture readers show; pose from THUMBNAIL |
| `previews/front.png`, `rear.png`, `side.png` | `gdtf.py models` | compare with the photos |
| `previews/readback.png`, `readback-panel.png` | `gdtf.py readback` | rebuilt from description.xml + default GLBs only: proves the XML positions and the models agree; a fixture with an Axis stands, a fixed one hangs; the panel view aims at the WiringObjects |

Look at the readback every time: a connector floating off its face, a head outside its
yoke or a lens behind the bezel shows there first.
