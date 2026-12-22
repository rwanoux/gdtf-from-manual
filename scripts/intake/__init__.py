"""Intake: any documentation file -> its own folder under <project>/sources/ with the
conversions the model can read, plus sources/INVENTORY.md (one row per file).

Each file gets a fresh folder sources/NN-<slug>/ holding original.<ext> (byte copy, never
modified) and the converted outputs. Archives are unpacked and their files taken in
turn. Files are untrusted data: converters run with timeouts, nothing is executed.
"""
import re
import shutil
from pathlib import Path

from intake import cad, detect, images, mesh3d, misc, office, pdf, photometric, svg, tools

MAX_ARCHIVE_DEPTH = 2
CONVERTERS = {
    "pdf": lambda s, f, k: pdf.convert(s, f), "image": lambda s, f, k: images.convert(s, f),
    "svg": lambda s, f, k: svg.convert(s, f), "dwg": cad.convert, "dxf": cad.convert,
    "mesh3d": mesh3d.convert, "step": mesh3d.convert, "ies": photometric.convert,
    "ldt": photometric.convert, "spreadsheet": office.convert, "office": office.convert,
    "gdtf": misc.reference_gdtf, "mvr": misc.reference_gdtf, "html": misc.web_page,
    "video": misc.video, "text": misc.text,
}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "file"


def next_folder(sources, name):
    numbers = [int(p.name[:2]) for p in sources.iterdir() if p.is_dir() and p.name[:2].isdigit()]
    folder = sources / f"{max(numbers, default=0) + 1:02d}-{slug(name)}"
    folder.mkdir()
    return folder


def unpack(source, folder, sources, depth):
    out = folder / "unpacked"
    out.mkdir()
    tools.run(["7z", "x", "-y", f"-o{out}", source], timeout=600)
    rows = []
    if depth < MAX_ARCHIVE_DEPTH:
        for inner in sorted(p for p in out.rglob("*") if p.is_file()):
            rows += take(inner, sources, depth + 1)
    found = len(list(out.rglob("*")))
    return dict(facts={"entries": found}, outputs=["unpacked/"], notes=["archive: files taken in turn below"]), rows


def take(path, sources, depth=0):
    """Copy one file into its folder, convert it; returns INVENTORY rows."""
    folder = next_folder(sources, path.stem)
    original = folder / f"original{path.suffix.lower()}"
    shutil.copyfile(path, original)
    kind = detect.kind(original)
    rows = []
    if kind == "archive":
        result, rows = unpack(original, folder, sources, depth)
    elif kind in CONVERTERS:
        result = CONVERTERS[kind](original, folder, kind)
    else:
        result = dict(facts={}, outputs=[], notes=["unknown type: open it by hand, or ask the user"])
    row = dict(folder=folder.name, name=path.name, kind=kind, size=path.stat().st_size, **result)
    return [row] + rows


def inventory(rows):
    lines = ["# Sources inventory", "", "| folder | file | type | size | outputs | facts | notes |",
             "|---|---|---|---:|---|---|---|"]
    for r in rows:
        facts = "; ".join(f"{k}={v}" for k, v in r["facts"].items() if v not in (None, "", []))
        lines.append(f"| {r['folder']} | {r['name']} | {r['kind']} | {r['size']:,} | "
                     f"{', '.join(r['outputs'])} | {facts} | {' '.join(r['notes'])} |")
    return "\n".join(lines) + "\n"


def run(project, files):
    sources = Path(project) / "sources"
    sources.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in files:
        rows += take(Path(path).resolve(), sources)
    listing = sources / "INVENTORY.md"
    previous = listing.read_text(encoding="utf-8").splitlines()[4:] if listing.exists() else []
    table = inventory(rows).splitlines()
    listing.write_text("\n".join(table[:4] + previous + table[4:]) + "\n", encoding="utf-8")
    for r in rows:
        print(f"{r['folder']:30} {r['kind']:12} {', '.join(r['outputs'])}")
    print(f"written {listing}")
