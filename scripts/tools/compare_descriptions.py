"""Semantic diff of two description.xml: every element as (path of names, attributes),
compared as multisets, so sibling order and formatting do not count.

Usage: python3 -I compare_descriptions.py <reference.xml> <candidate.xml> [--ignore Tag.Attr ...]
Exit 0 when identical (after ignores). Used for the regression test of the skill
(the worked example must rebuild the validated iW-1240 file).
"""
import sys
import xml.etree.ElementTree as ET
from collections import Counter


def entries(path, ignore):
    result = Counter()

    def visit(el, trail):
        label = f"{el.tag}[{el.get('Name')}]" if el.get("Name") else el.tag
        here = trail + (label,)
        attrs = tuple(sorted((k, v) for k, v in el.attrib.items() if f"{el.tag}.{k}" not in ignore))
        result["/".join(here) + " " + repr(attrs)] += 1
        for child in el:
            visit(child, here)

    visit(ET.parse(path).getroot(), ())
    return result


def main(argv):
    reference, candidate, *rest = argv
    ignore = set(rest[rest.index("--ignore") + 1:]) if "--ignore" in rest else set()
    a, b = entries(reference, ignore), entries(candidate, ignore)
    only_a, only_b = a - b, b - a
    for line in sorted(only_a.elements()):
        print("- " + line)
    for line in sorted(only_b.elements()):
        print("+ " + line)
    print(f"{sum(a.values())} / {sum(b.values())} elements, {sum(only_a.values())} removed, {sum(only_b.values())} added")
    return 1 if only_a or only_b else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
