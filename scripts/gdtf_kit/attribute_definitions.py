"""<AttributeDefinitions>: the attributes the DMX modes use plus their main attributes,
with the activation groups and feature groups they need, in Annex B order.

Attributes come from Annex B (gdtf_kit.annex_b, wildcards resolved). A fixture may add
custom ones (CUSTOM_ATTRIBUTES in fixture/modes.py) only when no Annex B attribute fits:
consoles map Annex B names to their own encoders, a custom name stays unmapped.
"""
from gdtf_kit import annex_b
from gdtf_kit.xml_kit import sub

FIELDS = ("Pretty", "ActivationGroup", "Feature", "MainAttribute", "PhysicalUnit", "Color")


def mode_attributes(modes):
    names = set()
    for mode in modes:
        for row in mode.rows:
            names.add(row.channel.attr)
            names.update(fn.attr for fn in row.channel.functions)
    return names


def resolve(names, custom):
    """{name: fields} with every main attribute added (recursively)."""
    table, todo = {}, list(names)
    while todo:
        name = todo.pop()
        if name in table:
            continue
        fields = custom.get(name) or annex_b.lookup(name)
        if fields is None:
            raise ValueError(f"attribute '{name}' is not in Annex B: pick an Annex B one, or "
                             f"declare it in CUSTOM_ATTRIBUTES with {FIELDS}")
        table[name] = {k: fields.get(k) for k in FIELDS}
        if fields.get("MainAttribute"):
            todo.append(fields["MainAttribute"])
    return dict(sorted(table.items(), key=lambda item: annex_b.sort_key(item[0])))


def feature_groups(defs, table):
    features = {}
    for fields in table.values():
        group, feature = fields["Feature"].split(".")
        features.setdefault(group, set()).add(feature)
    node = sub(defs, "FeatureGroups")
    for group in sorted(features, key=list(annex_b.data()["feature_groups"]).index):
        group_node = sub(node, "FeatureGroup", Name=group, Pretty=annex_b.feature_group_pretty(group))
        for feature in sorted(features[group]):
            sub(group_node, "Feature", Name=feature)


def attribute_definitions(fixture, modes, custom=None):
    table = resolve(mode_attributes(modes), custom or {})
    defs = sub(fixture, "AttributeDefinitions")
    groups = sorted({f["ActivationGroup"] for f in table.values() if f["ActivationGroup"]})
    if groups:
        group_node = sub(defs, "ActivationGroups")
        for group in groups:
            sub(group_node, "ActivationGroup", Name=group)
    feature_groups(defs, table)
    attrs = sub(defs, "Attributes")
    for name, fields in table.items():
        sub(attrs, "Attribute", Name=name, **fields)
    return table
