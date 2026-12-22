"""Generic models shipped by the skill (scripts/blender/connectors.py builds them).

Their mesh files keep a fixture-free name (Model File = name with '_' for ' '), so the
same panel part looks the same in every GDTF made with this kit. Any other model is a
fixture part: its file gets the fixture's MODEL_PREFIX.
Keep this list in step with connectors.CONNECTORS (build_models.py checks it).
"""
LIBRARY_MODELS = (
    "XLR3 male", "XLR3 female", "XLR4 male", "XLR4 female", "XLR5 male", "XLR5 female",
    "etherCON RJ45", "RJ45 socket",
    "powerCON TRUE1 inlet", "powerCON TRUE1 outlet",
    "powerCON inlet", "powerCON outlet",          # NAC3 blue (in) / grey (out)
    "IEC C14 inlet", "IEC C13 outlet",
    "Cable gland", "Fuse holder", "Rocker switch", "USB A socket",
)

LOD_FOLDERS = {"low": "gltf_low", "default": "gltf", "high": "gltf_high"}
SVG_FOLDERS = {"top": "svg", "front": "svg_front", "side": "svg_side"}


def file_stem(model, prefix):
    stem = model.replace(" ", "_")
    return stem if model in LIBRARY_MODELS else f"{prefix}{stem}"
