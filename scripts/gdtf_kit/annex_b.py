"""GDTF Annex B attributes (data/annex_b.json, extracted from the spec by
scripts/tools/extract_annex_b.py), with the (n) / (m) wildcards expanded on demand:
"Gobo2WheelIndex" matches "Gobo(n)WheelIndex" and gives MainAttribute "Gobo2".
"""
import json
import re
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "annex_b.json"
EXPANDED_FIELDS = ("Pretty", "ActivationGroup", "MainAttribute")


@lru_cache(maxsize=1)
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _patterns():
    """[(compiled regex, spec name)] for the names holding (n) or (m)."""
    result = []
    for name in data()["attributes"]:
        if "(n)" in name or "(m)" in name:
            regex = re.escape(name).replace(r"\(n\)", r"(?P<n>\d+)").replace(r"\(m\)", r"(?P<m>\d+)")
            result.append((re.compile(regex + "$", re.IGNORECASE), name))
    return result


def _expand(value, numbers):
    if value is None:
        return None
    for key, number in numbers.items():
        value = value.replace(f"({key})", number)
    return value


def spec_key(name):
    """(spec name, {"n": "2", ...}) of an attribute name, or (None, {}) if not predefined."""
    if name in data()["attributes"]:
        return name, {}
    for regex, spec_name in _patterns():
        match = regex.match(name)
        if match:
            return spec_name, {k: v for k, v in match.groupdict().items() if v is not None}
    return None, {}


def lookup(name):
    """Annex B fields of an attribute name, wildcards resolved; None if not predefined."""
    spec_name, numbers = spec_key(name)
    if spec_name is None:
        return None
    fields = data()["attributes"][spec_name]
    return {k: (_expand(v, numbers) if k in EXPANDED_FIELDS else v) for k, v in fields.items()}


def sort_key(name):
    """Annex B listing order, then the wildcard numbers (Gobo1 before Gobo2)."""
    spec_name, numbers = spec_key(name)
    order = list(data()["attributes"])
    position = order.index(spec_name) if spec_name else len(order)
    return position, tuple(int(numbers[k]) for k in sorted(numbers)), name


def feature_group_pretty(group):
    return data()["feature_groups"].get(group, {}).get("pretty", group)
