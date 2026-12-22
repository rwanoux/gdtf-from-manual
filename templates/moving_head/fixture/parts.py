"""Meshes of the fixture parts at three levels of detail (Blender only: loaded by
scripts/blender/build_models.py).

Starts from the moving head family: every part is built from fixture/layout.py. To
follow the photos more closely, replace a builder with your own (bm, lod) function using
scripts/blender/mesh_kit.py and families/shapes.py / details.py, keeping the same
bounding box at the three levels (examples/infinity-iw-1240/fixture/parts.py does this
for every part).
"""
from families import moving_head as family
from fixture import layout as L

PARTS = family.parts(L)          # GDTF Model name -> (builder(bm, lod), material names)
THUMBNAIL = family.thumbnail(L)  # pose and camera of thumbnail.png and previews/
# PALETTE = {"body": ((0.70, 0.70, 0.68), 0.45, 0.0)}      # white housing: linear RGB, roughness, metallic
# SHARP_OVERRIDES = {("Lens", "default"): 61.0}            # smooth more edges at one level
