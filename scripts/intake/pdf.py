"""PDF manuals and datasheets (poppler): text with layout, page previews, embedded
pictures, and a page index that points to the pages worth reading first.

Outputs in the source folder: text.txt (all pages, form feeds between pages),
pages/page-NNN.png (110 dpi previews), images/ (embedded pictures, pdfimages),
page_index.md. Drawing pages: raster them again at 300-600 dpi with raster_page().
"""
import re
from pathlib import Path

from intake import tools

PREVIEW_DPI = 110
SCANNED_CHARS_PER_PAGE = 50   # below this average, the PDF is a scan
# Words that flag the pages a GDTF needs (manuals mix languages: EN / FR / DE / ES / IT).
# A page gets a score per topic (number of matches): a word alone ("spec", "w") flags
# almost every page, so the patterns lean on values with their unit ("240 W", "8.96 kg").
TOPICS = {
    "dimensions": r"dimension|abmessung|\bcotes\b|dimensioni|dimensiones|\d\s?mm\b",
    "dmx chart": r"\bdmx\b.*(channel|canal|kanal|canale)|personality|mode\s*\d+\s*ch|\d+\s?ch\b",
    "specifications": r"\bsp[ée]cifications?\b|technical data|caract[ée]ristiques|technische daten|"
                      r"donn[ée]es techniques|datos t[ée]cnicos|dati tecnici",
    "connectors": r"xlr|powercon|ethercon|rj-?45|\biec\b|schuko|true1|connector|connecteur",
    "photometry": r"\blux\b|\d\s?lm\b|lumen|candela|beam angle|field angle|angle de faisceau|"
                  r"ouverture angulaire|abstrahlwinkel",
    "colour": r"\bcri\b|\btlci\b|\bcct\b|kelvin|\d{4}\s?k\b|rgbw|rgba|\bcmy\b|colou?r wheel|gobo",
    "power": r"\d\s?w\b|watt|\d\s?v\b|\d\s?hz\b|power consumption|consommation|fuse|fusible|sicherung",
    "weight": r"\d\s?kg\b|weight|poids|gewicht|\bpeso\b",
}
# A specifications page has its title once but many values with a unit: its score is the
# number of such values, on pages that carry the title.
UNIT_VALUE = r"\d\s?(?:w|v|hz|kg|mm|lm|lux|°c|a)\b"
BEST_PAGES = 3            # per topic, at the top of page_index.md
BEST_SCORE_MIN = {"weight": 1, "specifications": 3}   # under it a page is not listed; others: 2


def page_texts(text):
    return text.split("\f")


# A DMX chart row starts with a value range: "0-7", "084 - 087", "128–255"
DMX_RANGE_ROW = re.compile(r"^\s*\d{1,3}\s*[-–]\s*\d{1,3}\b", re.M)


def topic_score(topic, pattern, page_text):
    text = page_text.lower()
    score = len(re.findall(pattern, text, re.M))
    if topic == "specifications":
        return len(re.findall(UNIT_VALUE, text)) if score else 0
    return score + (len(DMX_RANGE_ROW.findall(page_text)) if topic == "dmx chart" else 0)


def topic_scores(page_text):
    """{topic: score > 0} of one page."""
    scores = {topic: topic_score(topic, pattern, page_text) for topic, pattern in TOPICS.items()}
    return {topic: score for topic, score in scores.items() if score}


def best_pages(scores_by_page):
    """Lines "topic: pages" with the BEST_PAGES highest scores of each topic."""
    lines = []
    for topic in TOPICS:
        ranked = sorted(((s.get(topic, 0), n) for n, s in scores_by_page.items()), reverse=True)
        pages = [f"p.{n} ({score})" for score, n in ranked[:BEST_PAGES] if score >= BEST_SCORE_MIN.get(topic, 2)]
        lines.append(f"- {topic}: {', '.join(pages) or 'no page stands out'}")
    return lines


def page_index(texts, images_per_page):
    scores = {n: topic_scores(page) for n, page in enumerate(texts, start=1)}
    lines = ["# Page index", "", "Pages to read first (score = number of matches):", "",
             *best_pages(scores), "", "| page | chars | images | topics (score) |", "|---:|---:|---:|---|"]
    for number, page in enumerate(texts, start=1):
        if not page.strip() and not images_per_page.get(number):
            continue
        topics = ", ".join(f"{t} {s}" for t, s in sorted(scores[number].items(), key=lambda i: -i[1])) or "-"
        lines.append(f"| {number} | {len(page.strip())} | {images_per_page.get(number, 0)} | {topics} |")
    return "\n".join(lines) + "\n"


def embedded_images(pdf, folder):
    """{page: count} from `pdfimages -list`, then the pictures themselves as PNG."""
    listing = tools.output(["pdfimages", "-list", pdf])
    per_page = {}
    for line in listing.splitlines()[2:]:
        fields = line.split()
        if fields and fields[0].isdigit():
            per_page[int(fields[0])] = per_page.get(int(fields[0]), 0) + 1
    (folder / "images").mkdir(exist_ok=True)
    tools.run(["pdfimages", "-png", "-p", pdf, folder / "images" / "img"], timeout=600)
    return per_page


def raster_page(pdf, page, out_png, dpi=400):
    """One page at high resolution (dimension drawings, DMX charts printed as pictures)."""
    stem = Path(out_png).with_suffix("")
    tools.run(["pdftoppm", "-png", "-r", dpi, "-f", page, "-l", page, "-singlefile", pdf, stem], timeout=300)
    return Path(f"{stem}.png")


def convert(source, folder):
    info = tools.output(["pdfinfo", source])
    facts = dict(re.findall(r"^(Title|Author|Creator|Producer|Pages|Page size):\s*(.+)$", info, re.M))
    tools.run(["pdftotext", "-layout", source, folder / "text.txt"], timeout=300)
    text = (folder / "text.txt").read_text(errors="replace") if (folder / "text.txt").exists() else ""
    (folder / "pages").mkdir(exist_ok=True)
    tools.run(["pdftoppm", "-png", "-r", PREVIEW_DPI, source, folder / "pages" / "page"], timeout=900)
    per_page = embedded_images(source, folder)
    texts = page_texts(text)
    (folder / "page_index.md").write_text(page_index(texts, per_page), encoding="utf-8")
    notes = []
    if len(text.strip()) / max(1, len(texts)) < SCANNED_CHARS_PER_PAGE:
        notes.append("little or no text layer: scanned manual, read the page images "
                     "(no OCR installed; the model reads the PNG pages directly)")
    outputs = ["text.txt", "pages/", "images/", "page_index.md"]
    return dict(facts=facts, outputs=outputs, notes=notes)
