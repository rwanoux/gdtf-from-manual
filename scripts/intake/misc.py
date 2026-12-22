"""Small converters: reference GDTF / MVR (data only), web pages, videos, plain text."""
import html.parser
import zipfile

from intake import tools

VIDEO_FRAMES = 12


def reference_gdtf(source, folder, kind):
    """A third-party GDTF / MVR is documentation, never a source to copy: its summary and
    thumbnail help to cross-check what the manual says (see SKILL.md, sources rule)."""
    with zipfile.ZipFile(source) as archive:
        names = archive.namelist()
        (folder / "contents.txt").write_text("\n".join(names) + "\n", encoding="utf-8")
        for name in ("thumbnail.png", "thumbnail.svg"):
            if name in names:
                (folder / name).write_bytes(archive.read(name))
    outputs = ["contents.txt"] + [n for n in ("thumbnail.png", "thumbnail.svg") if (folder / n).exists()]
    if kind == "gdtf":
        from gdtf_kit.describe import describe
        (folder / "summary.txt").write_text(describe(source) + "\n", encoding="utf-8")
        outputs.append("summary.txt")
    notes = ["reference only: cross-check values, cite it, never copy its XML or meshes"]
    return dict(facts={"files": len(names)}, outputs=outputs, notes=notes)


class _TextOnly(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.links, self.skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        self.skip += tag in ("script", "style")
        if tag == "a":
            self.links += [value for key, value in attrs if key == "href" and value]

    def handle_endtag(self, tag):
        self.skip -= tag in ("script", "style") and self.skip > 0

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(data.strip())


def web_page(source, folder, _kind):
    parser = _TextOnly()
    parser.feed(source.read_text(errors="replace"))
    (folder / "text.txt").write_text("\n".join(parser.parts) + "\n", encoding="utf-8")
    (folder / "links.txt").write_text("\n".join(dict.fromkeys(parser.links)) + "\n", encoding="utf-8")
    return dict(facts={"links": len(parser.links)}, outputs=["text.txt", "links.txt"],
                notes=["saved web page: cite its URL in NOTES.md if the user gives it"])


def video(source, folder, _kind):
    duration = tools.output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                             "-of", "csv=p=0", source]).strip()
    seconds = float(duration) if duration else 0
    (folder / "frames").mkdir(exist_ok=True)
    rate = VIDEO_FRAMES / seconds if seconds else 1
    tools.run(["ffmpeg", "-y", "-loglevel", "error", "-i", source, "-vf", f"fps={rate:.4f},scale=1280:-2",
               "-frames:v", VIDEO_FRAMES, folder / "frames" / "frame-%02d.png"], timeout=600)
    return dict(facts={"duration_s": round(seconds, 1)}, outputs=["frames/"],
                notes=["product video: frames show movements, panel, accessories"])


def text(source, folder, _kind):
    (folder / "text.txt").write_text(source.read_text(errors="replace"), encoding="utf-8")
    return dict(facts={}, outputs=["text.txt"], notes=[])
