"""Package files: model files in the 6 folders, thumbnail, wheel media, colour formats,
DMX profile points."""
import re

MODEL_FOLDERS = {"gltf_low": "glb", "gltf": "glb", "gltf_high": "glb",
                 "svg": "svg", "svg_front": "svg", "svg_side": "svg"}
OPTIONAL_FOLDERS = {"gltf_low", "gltf_high", "svg", "svg_front", "svg_side"}
COLOR_CIE = re.compile(r"^0?\.\d+,0?\.\d+,\d+(\.\d+)?$")


def check_model_files(report, fixture, package):
    for model in fixture.iter("Model"):
        if model.get("File") is None:
            report.check(model.get("PrimitiveType", "Undefined") != "Undefined",
                         f"model {model.get('Name')}: no File and no PrimitiveType")
            continue
        for folder, extension in MODEL_FOLDERS.items():
            path = package / "models" / folder / f"{model.get('File')}.{extension}"
            if folder in OPTIONAL_FOLDERS:
                report.warn(path.exists(), f"missing optional {path.relative_to(package)}")
            else:
                report.check(path.exists(), f"missing {path.relative_to(package)}")


def check_media(report, fixture, package):
    thumbnail = fixture.get("Thumbnail")
    if thumbnail:
        report.check((package / f"{thumbnail}.png").exists(), f"missing {thumbnail}.png")
        report.warn((package / f"{thumbnail}.svg").exists(), f"missing optional {thumbnail}.svg")
    for slot in fixture.iter("Slot"):
        media = slot.get("MediaFileName")
        if media:
            report.check((package / "wheels" / f"{media}.png").exists(), f"missing wheels/{media}.png")


def check_values(report, fixture):
    for el in [*fixture.iter("Emitter"), *fixture.iter("Filter"), *fixture.iter("Slot")]:
        report.check(el.get("Color") is None or COLOR_CIE.match(el.get("Color")),
                     f"ColorCIE '{el.get('Color')}' of {el.tag} {el.get('Name')}")
    for attribute in fixture.iter("Attribute"):
        report.check(attribute.get("Color") is None or COLOR_CIE.match(attribute.get("Color")),
                     f"ColorCIE of attribute {attribute.get('Name')}")
    for profile in fixture.iter("DMXProfile"):
        percents = [float(p.get("DMXPercentage", 0)) for p in profile]
        report.check(percents == sorted(percents) and 0 <= percents[0] and percents[-1] <= 100,
                     f"DMXProfile {profile.get('Name')} points")
