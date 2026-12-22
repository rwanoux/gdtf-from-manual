"""Node links: attributes / features / groups, models, geometries, references, function
links (emitter, filter, wheel, slot, profile, colour space, gamut)."""
from gdtf_kit import annex_b

GEOMETRY_TAGS = {"Geometry", "Axis", "FilterBeam", "FilterColor", "FilterGobo", "FilterShaper",
                 "Beam", "MediaServerLayer", "MediaServerCamera", "MediaServerMaster", "Display",
                 "Laser", "GeometryReference", "WiringObject", "Inventory", "Structure",
                 "Support", "Magnet"}


def names(fixture, tag):
    return {el.get("Name") for el in fixture.iter(tag)}


def walk_geometries(report, node, top_level, found):
    for el in node:
        if el.tag in GEOMETRY_TAGS:
            report.check(el.get("Name") not in found, f"geometry name '{el.get('Name')}' used twice")
            found[el.get("Name")] = (el, top_level)
            walk_geometries(report, el, False, found)


def check_attribute_definitions(report, fixture):
    attrs = names(fixture, "Attribute")
    features = {f"{g.get('Name')}.{f.get('Name')}" for g in fixture.iter("FeatureGroup") for f in g}
    groups = names(fixture, "ActivationGroup")
    for a in fixture.iter("Attribute"):
        name = a.get("Name")
        report.check(a.get("Feature") in features, f"feature {a.get('Feature')} of {name}")
        report.check(a.get("ActivationGroup") in groups | {None}, f"activation group of {name}")
        report.check(a.get("MainAttribute") in attrs | {None}, f"main attribute of {name}")
        report.warn(annex_b.lookup(name) is not None,
                    f"attribute {name} is not in Annex B: consoles will not map it")
    return attrs


def check_geometries(report, fixture):
    models = names(fixture, "Model")
    geos = {}
    walk_geometries(report, fixture.find("Geometries"), True, geos)
    for name, (el, _) in geos.items():
        report.check(el.get("Model") in models | {None}, f"model {el.get('Model')} of {name}")
        if el.tag == "GeometryReference":
            target = geos.get(el.get("Geometry"))
            report.check(target is not None and target[1], f"reference {name} to a non top-level geometry")
        if el.tag == "Beam" and el.get("EmitterSpectrum"):
            report.check(el.get("EmitterSpectrum") in names(fixture, "Emitter"), f"EmitterSpectrum of {name}")
    for model in fixture.iter("Model"):
        used = any(el.get("Model") == model.get("Name") for el, _ in geos.values())
        report.warn(used, f"model {model.get('Name')} used by no geometry")
    return geos


def check_function_links(report, fixture, attrs):
    wheels = {w.get("Name"): len(w.findall("Slot")) for w in fixture.iter("Wheel")}
    targets = {key: names(fixture, key) for key in ("Emitter", "Filter", "DMXProfile", "ColorSpace", "Gamut")}
    for lc in fixture.iter("LogicalChannel"):
        report.check(lc.get("Attribute") in attrs, f"attribute {lc.get('Attribute')} of a logical channel")
    for fn in fixture.iter("ChannelFunction"):
        where = fn.get("Name")
        report.check(fn.get("Attribute") in attrs | {None}, f"attribute {fn.get('Attribute')} of {where}")
        for key, known in targets.items():
            report.check(fn.get(key) in known | {None}, f"{key} {fn.get(key)} of {where}")
        report.check(fn.get("Wheel") in set(wheels) | {None}, f"wheel {fn.get('Wheel')} of {where}")
        slots = wheels.get(fn.get("Wheel"), 0)
        for channel_set in fn.iter("ChannelSet"):
            index = channel_set.get("WheelSlotIndex")
            report.check(index is None or 1 <= int(index) <= slots,
                         f"WheelSlotIndex {index} of {where}/{channel_set.get('Name')}")
    for slot in fixture.iter("Slot"):
        report.check(slot.get("Filter") in targets["Filter"] | {None}, f"filter of slot {slot.get('Name')}")
