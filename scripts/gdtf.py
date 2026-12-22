#!/usr/bin/env python3
"""gdtf-from-manual command line: one fixture project from documentation to .gdtf.

    gdtf.py new <project> --family moving_head --manufacturer "Infinity" --name "iW-1240 RDM"
    gdtf.py intake <project> <file> [<file> ...]   inventory + conversions into sources/
    gdtf.py models <project> [--no-renders]       Blender: meshes, SVGs, thumbnail, previews
    gdtf.py describe <project> [--date ISO]        package/description.xml
    gdtf.py check <project>                        model rules + description rules
    gdtf.py readback <project>                     render the package as a reader sees it
    gdtf.py package <project>                      zip -> <Manufacturer>@<Name>@<label>.gdtf
    gdtf.py all <project> [--date ISO]             models, describe, check, readback, package
    gdtf.py show <file.gdtf | package dir>         summary of any GDTF (yours or a reference)
Blender: `blender` on PATH, or GDTF_BLENDER=/path/to/blender.
"""
import argparse
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from gdtf_kit import check_models, describe as describe_tool, package as packer, project as loader, validate, xml_kit  # noqa: E402
from gdtf_kit.description import build  # noqa: E402

BLENDER = os.environ.get("GDTF_BLENDER", "blender")


def blender(script, *args):
    command = [BLENDER, "-b", "--factory-startup", "--python", str(SCRIPTS / "blender" / script), "--", *map(str, args)]
    result = subprocess.run(command, capture_output=True, text=True)
    lines = [l for l in result.stdout.splitlines() if l.startswith("GDTF_") or "Error" in l or "Traceback" in l]
    print("\n".join(lines) or result.stdout[-2000:])
    if result.returncode != 0 or "Traceback" in result.stderr + result.stdout:
        print(result.stderr[-4000:], file=sys.stderr)
        sys.exit(f"blender {script} failed")


def cmd_new(args):
    from scaffold import scaffold
    scaffold(args.project, args.family, args.manufacturer, args.name)


def cmd_intake(args):
    from intake import run as intake_run
    intake_run(Path(args.project), [Path(f) for f in args.files])


def cmd_models(args):
    blender("build_models.py", Path(args.project).resolve(), *(["--no-renders"] if args.no_renders else []))


def cmd_describe(args):
    project = loader.load(args.project)
    out = project.package / "description.xml"
    xml_kit.write(build(project, args.date), out)
    print(f"written {out}")


def cmd_check(args):
    project = loader.load(args.project)
    model_errors, lines = check_models.check(project)
    report = validate.run(project.package)
    print("\n".join(lines + report.lines))
    for warning in report.warnings:
        print("WARNING:", warning)
    errors = model_errors + report.errors
    for error in errors:
        print("ERROR:", error)
    print("OK: no rule violation found" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


def cmd_readback(args):
    project = loader.load(args.project)
    (project.root / "previews").mkdir(exist_ok=True)
    blender("readback.py", project.package, project.root / "previews" / "readback.png")


def cmd_package(args):
    print(f"written {packer.pack(loader.load(args.project))}")


def cmd_all(args):
    cmd_models(argparse.Namespace(project=args.project, no_renders=False))
    cmd_describe(args)
    if cmd_check(args):
        sys.exit("check failed: fix the errors before packaging")
    cmd_readback(args)
    cmd_package(args)


def cmd_show(args):
    print(describe_tool.describe(args.path))


def parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    new = sub.add_parser("new")
    new.add_argument("project")
    new.add_argument("--family", required=True)
    new.add_argument("--manufacturer", required=True)
    new.add_argument("--name", required=True)
    intake = sub.add_parser("intake")
    intake.add_argument("project")
    intake.add_argument("files", nargs="+")
    models = sub.add_parser("models")
    models.add_argument("project")
    models.add_argument("--no-renders", action="store_true")
    for name in ("describe", "all"):
        command = sub.add_parser(name)
        command.add_argument("project")
        command.add_argument("--date", default=now, help="date of the newest Revision (UTC)")
    for name in ("check", "readback", "package"):
        sub.add_parser(name).add_argument("project")
    sub.add_parser("show").add_argument("path")
    return p


if __name__ == "__main__":
    arguments = parser().parse_args()
    handler = globals()[f"cmd_{arguments.command}"]
    sys.exit(handler(arguments) or 0)
