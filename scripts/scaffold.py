"""`gdtf.py new`: a fixture project from the templates of a family.

<project>/fixture/   templates/common/fixture/ overlaid by templates/<family>/fixture/
<project>/sources/   filled by `gdtf.py intake`
<project>/NOTES.md   sources, values, hypotheses (French)
Placeholders {{MANUFACTURER}} {{NAME}} {{SHORT_NAME}} {{UUID}} {{PREFIX}} {{FAMILY}} {{DATE}}
are replaced; the FixtureTypeID is a fresh uuid4, generated once.
"""
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
FAMILIES = sorted(p.name for p in TEMPLATES.iterdir() if p.is_dir() and p.name != "common")


def short_name(name):
    """ShortName: the model without trailing words such as "RDM" or "LED"."""
    words = [w for w in name.split() if w.upper() not in ("RDM", "LED", "IP65", "IP20")]
    return " ".join(words) or name


def prefix(name):
    return re.sub(r"[^A-Za-z0-9-]+", "-", short_name(name)).strip("-") + "_"


def placeholders(family, manufacturer, name):
    return {"MANUFACTURER": manufacturer, "NAME": name, "SHORT_NAME": short_name(name),
            "UUID": str(uuid.uuid4()).upper(), "PREFIX": prefix(name), "FAMILY": family,
            "DATE": datetime.now(timezone.utc).strftime("%Y-%m-%d")}


def copy_tree(source, target, values):
    for path in sorted(source.rglob("*")):
        if path.is_dir() or "__pycache__" in path.parts:
            continue
        out = target / path.relative_to(source)
        out.parent.mkdir(parents=True, exist_ok=True)
        text = path.read_text(encoding="utf-8")
        for key, value in values.items():
            text = text.replace("{{" + key + "}}", value)
        out.write_text(text, encoding="utf-8")


def git_repository(path):
    """The git work tree holding path, or None."""
    for folder in [path, *path.parents]:
        if (folder / ".git").exists():
            return folder
    return None


def scaffold(project, family, manufacturer, name):
    if family not in FAMILIES:
        raise SystemExit(f"unknown family '{family}': one of {', '.join(FAMILIES)}")
    root = Path(project)
    if (root / "fixture").exists():
        raise SystemExit(f"{root}/fixture exists: a project is never scaffolded twice (FixtureTypeID)")
    values = placeholders(family, manufacturer, name)
    copy_tree(TEMPLATES / "common", root, values)
    copy_tree(TEMPLATES / family, root, values)
    (root / "sources").mkdir(exist_ok=True)
    print(f"project {root} ({family}), FixtureTypeID {values['UUID']}")
    repo = git_repository(root.resolve())
    if repo:
        print(f"note: inside the git repository {repo}: the project holds the user's documents "
              "and large models, never commit it unless asked")
    print("next: gdtf.py intake <project> <files...>, then edit fixture/*.py from the sources")
