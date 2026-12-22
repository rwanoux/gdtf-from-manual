"""Zip package/ into the .gdtf archive (spec: zip, description.xml at the root).

File name, the gdtf-share.com convention: <Manufacturer>@<Name>@<ARCHIVE_LABEL>.gdtf
Only the files GDTF knows go in: description.xml, thumbnail.png / .svg, models/,
wheels/ (gobo media). Build helpers (thumbnail.json) stay out.
"""
import zipfile
from pathlib import Path

ARCHIVE_ROOT_FILES = ("description.xml", "thumbnail.png", "thumbnail.svg")
ARCHIVE_FOLDERS = ("models", "wheels")


def archive_name(project):
    identity = project.identity.IDENTITY
    label = getattr(project.identity, "ARCHIVE_LABEL", "1")
    return f"{identity['Manufacturer']}@{identity['Name']}@{label}.gdtf"


def files_to_pack(package):
    files = [package / name for name in ARCHIVE_ROOT_FILES if (package / name).exists()]
    for folder in ARCHIVE_FOLDERS:
        files += sorted(p for p in (package / folder).rglob("*") if p.is_file())
    return files


def pack(project, out_dir=None):
    package = project.package
    out = Path(out_dir or project.root) / archive_name(project)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files_to_pack(package):
            archive.write(path, path.relative_to(package).as_posix())
    return out
