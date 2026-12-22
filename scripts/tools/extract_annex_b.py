"""Extract the GDTF Annex B attribute listing from references/gdtf-spec.md into JSON.

Usage: python3 extract_annex_b.py <gdtf-spec.md> <annex_b.json>
Output: {"activation_groups": [...], "feature_groups": {group: {"pretty": str, "features": [..]}},
         "attributes": {name: {Pretty, ActivationGroup, Feature, MainAttribute, PhysicalUnit, Color}}}
Names keep the (n) / (m) wildcards of the spec; gdtf_kit.annex_b expands them.
"""
import json
import re
import sys

ATTRIBUTE_FIELDS = ("Pretty", "ActivationGroup", "Feature", "MainAttribute", "PhysicalUnit", "Color")


# Typos of the published listing, repaired before parsing: (wrong text, right text)
SPEC_TYPOS = [('Name="BladeSoft(n)A Pretty="BladeS(n)A" "Feature=',
               'Name="BladeSoft(n)A" Pretty="BladeS(n)A" Feature=')]


def annex_b_block(text):
    """The listing only: the annex ends with an enumeration example (Gobo1, Gobo2).
    Non-breaking spaces of the markdown export become plain spaces."""
    start = text.index("## Annex B (normative) Attribute Listing")
    end = text.index("</AttributeDefinitions>", start)
    block = text[start:end].replace("\u00a0", " ")
    for wrong, right in SPEC_TYPOS:
        block = block.replace(wrong, right)
    return block


def attributes_of(tag_text):
    return dict(re.findall(r'(\w+)="([^"]*)"', tag_text))


def feature_groups(block):
    groups = {}
    for match in re.finditer(r"<FeatureGroup\s+([^>]*)>(.*?)</FeatureGroup>", block, re.S):
        head = attributes_of(match.group(1))
        features = re.findall(r'<Feature\s+Name="([^"]*)"', match.group(2))
        groups[head["Name"]] = {"pretty": head.get("Pretty", head["Name"]), "features": features}
    return groups


def main(spec_path, out_path):
    block = annex_b_block(open(spec_path, encoding="utf-8").read())
    attributes = {}
    for tag in re.findall(r"<Attribute\s+([^>]*?)/?>", block):
        fields = attributes_of(tag)
        attributes[fields.pop("Name")] = {k: fields.get(k) for k in ATTRIBUTE_FIELDS}
    data = {"activation_groups": re.findall(r'<ActivationGroup\s+Name="([^"]*)"', block),
            "feature_groups": feature_groups(block), "attributes": attributes}
    with open(out_path, "w", encoding="utf-8") as out:
        json.dump(data, out, indent=1, ensure_ascii=False)
    print(f"{len(attributes)} attributes, {len(data['feature_groups'])} feature groups -> {out_path}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
