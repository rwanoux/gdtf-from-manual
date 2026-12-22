"""Photos and pictures: size, orientation, a normalised PNG the model can read.

normalised.png: EXIF orientation applied, longest side <= 2048 px, metadata stripped.
HEIC / AVIF need an ImageMagick delegate (libheif); ffmpeg is the fallback.
"""
from intake import tools

MAX_SIDE = 2048


def identify(path):
    """format, width, height (and EXIF orientation) from ImageMagick, else from ffprobe
    (AVIF / HEIC without an ImageMagick delegate)."""
    out = tools.output(["magick", "identify", "-format", "%m %w %h %[EXIF:Orientation]\n", path])
    first = out.splitlines()[0].split() if out.strip() else []
    return dict(zip(("format", "width", "height", "exif_orientation"), first)) or probe(path)


def probe(path):
    out = tools.output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=codec_name,width,height", "-of", "csv=p=0", path])
    fields = out.strip().splitlines()[0].split(",") if out.strip() else []
    return dict(zip(("format", "width", "height"), fields)) if len(fields) == 3 else {}


def normalise(source, out_png):
    code, _out, err = tools.run(["magick", source, "-auto-orient", "-strip", "-resize",
                                 f"{MAX_SIDE}x{MAX_SIDE}>", f"png:{out_png}"])
    if code != 0:
        code, _out, err = tools.run(["ffmpeg", "-y", "-loglevel", "error", "-i", source,
                                     "-vf", f"scale='min({MAX_SIDE},iw)':-2", "-frames:v", "1", out_png])
    return code == 0, err


def convert(source, folder):
    facts = identify(source)
    ok, err = normalise(source, folder / "normalised.png")
    notes = [] if ok else [f"could not convert: {err.strip()[:200]}"]
    notes.append("photo: read it for proportions, colours, connector panel layout; "
                 "scale it on a known dimension (manual drawing, connector size)")
    return dict(facts=facts, outputs=["normalised.png"] if ok else [], notes=notes)
