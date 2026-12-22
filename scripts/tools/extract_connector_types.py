"""Extract the predefined connector types of GDTF Annex D (Table D1) into JSON.

Usage: python3 extract_connector_types.py ../../references/gdtf-spec.md ../gdtf_kit/data/connector_types.json
Output: {type: description}. A WiringObject ConnectorType outside this list is allowed
(custom types such as "Loose End") but the validator warns about it.
"""
import json
import sys
from pathlib import Path


def connector_types(text):
    block = text[text.index("#### Table D1."):]
    types = {}
    for line in block.splitlines()[1:]:
        if line.startswith("#"):
            break
        cells = [c.strip().replace("\\_", "_") for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] not in ("Type", "") and not cells[0].startswith("-"):
            types[cells[0]] = cells[1]
    return types


if __name__ == "__main__":
    found = connector_types(Path(sys.argv[1]).read_text(encoding="utf-8"))
    Path(sys.argv[2]).write_text(json.dumps(found, indent=1), encoding="utf-8")
    print(f"{len(found)} connector types: {', '.join(found)}")
