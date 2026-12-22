"""What a documentation file is, from its content first (magic bytes, `file`), its
extension second: a manual saved as "specs.bin" or a DWG renamed .pdf is still found."""
import zipfile
from pathlib import Path

from intake import tools

MAGIC = [(b"%PDF", "pdf"), (b"AC10", "dwg"), (b"\x89PNG", "image"), (b"\xff\xd8\xff", "image"),
         (b"GIF8", "image"), (b"II*\x00", "image"), (b"MM\x00*", "image"), (b"glTF", "mesh3d"),
         (b"ISO-10303-21", "step"), (b"IESNA", "ies"), (b"solid ", "mesh3d"), (b"7z\xbc\xaf", "archive"),
         (b"Rar!", "archive"), (b"\x1f\x8b", "archive")]
EXTENSIONS = {
    "pdf": "pdf", "png": "image", "jpg": "image", "jpeg": "image", "webp": "image", "tif": "image",
    "tiff": "image", "bmp": "image", "gif": "image", "heic": "image", "heif": "image", "avif": "image",
    "svg": "svg", "svgz": "svg", "dwg": "dwg", "dxf": "dxf",
    "stl": "mesh3d", "obj": "mesh3d", "fbx": "mesh3d", "3ds": "mesh3d", "dae": "mesh3d", "glb": "mesh3d",
    "gltf": "mesh3d", "ply": "mesh3d", "blend": "mesh3d", "3mf": "mesh3d",
    "step": "step", "stp": "step", "iges": "step", "igs": "step",
    "ies": "ies", "ldt": "ldt",
    "xlsx": "spreadsheet", "xls": "spreadsheet", "ods": "spreadsheet", "csv": "text",
    "docx": "office", "doc": "office", "odt": "office", "rtf": "office", "pptx": "office", "odp": "office",
    "zip": "archive", "7z": "archive", "rar": "archive", "tar": "archive", "gz": "archive",
    "gdtf": "gdtf", "mvr": "mvr", "html": "html", "htm": "html", "txt": "text", "md": "text",
    "json": "text", "xml": "text", "mp4": "video", "mov": "video", "webm": "video", "mkv": "video",
    "avi": "video",
}
ZIP_KINDS = {"description.xml": "gdtf", "GeneralSceneDescription.xml": "mvr",
             "word/document.xml": "office", "xl/workbook.xml": "spreadsheet",
             "ppt/presentation.xml": "office", "content.xml": "opendocument"}


def zip_kind(path):
    """A zip is a GDTF, an MVR, an Office / OpenDocument file or a plain archive."""
    try:
        with zipfile.ZipFile(path) as archive:
            names = set(archive.namelist())
            mimetype = archive.read("mimetype").decode(errors="replace") if "mimetype" in names else ""
    except zipfile.BadZipFile:
        return None
    for member, kind in ZIP_KINDS.items():
        if member in names:
            if kind == "opendocument":
                return "spreadsheet" if "spreadsheet" in mimetype else "office"
            return kind
    return "archive"


def kind(path):
    path = Path(path)
    with path.open("rb") as stream:
        head = stream.read(512)
    if head.startswith(b"PK\x03\x04"):
        return zip_kind(path) or "archive"
    if head.startswith(b"AutoCAD Binary DXF") or (head.lstrip()[:1] == b"0" and b"SECTION" in head[:128]):
        return "dxf"
    for magic, found in MAGIC:
        if head.startswith(magic) or (magic == b"IESNA" and magic in head[:64]):
            return found
    mime = tools.output(["file", "--mime-type", "-b", path]).strip()
    if mime == "image/svg+xml" or (b"<svg" in head and path.suffix.lower() != ".html"):
        return "svg"
    if mime.startswith("image/"):
        return "image"
    if mime.startswith("video/"):
        return "video"
    if mime == "text/html":
        return "html"
    by_extension = EXTENSIONS.get(path.suffix.lower().lstrip("."))
    if by_extension:
        return by_extension
    return "text" if mime.startswith("text/") else "unknown"
