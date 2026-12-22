"""Load a fixture project: <project>/fixture/*.py, the declarative source of the GDTF.

Required modules of the package `fixture` (templates/fixture/ has commented skeletons):
  identity.py  IDENTITY (FixtureType attributes), MODEL_PREFIX, REVISIONS, PROTOCOLS
  geometry.py  TREE: [gdtf_kit.geometry.Node] (first = the geometry the modes drive)
  physical.py  PHYSICAL: gdtf_kit.physical.Physical
  modes.py     MODES: [gdtf_kit.dmx.Mode]; optional CUSTOM_ATTRIBUTES
Optional: wheels.py (WHEELS: [gdtf_kit.wheels.Wheel]).
parts.py (the Blender meshes) is loaded by scripts/blender/build_models.py only.
"""
import importlib
import sys
from dataclasses import dataclass
from pathlib import Path

from gdtf_kit import geometry, library


@dataclass
class Project:
    root: Path
    identity: object
    tree: list
    physical: object
    modes: list
    wheels: list
    custom_attributes: dict

    @property
    def package(self):
        return self.root / "package"

    def stem(self, model):
        return library.file_stem(model, self.identity.MODEL_PREFIX)

    def model_names(self):
        """Every model of the tree, once, in tree order."""
        names = [node.model for node, _ in geometry.walk(self.tree) if node.model]
        return list(dict.fromkeys(names))

    def instances(self):
        return geometry.model_instances(self.tree, self.modes[0].geometry if self.modes else None)


def _module(name, required=True):
    try:
        return importlib.import_module(f"fixture.{name}")
    except ModuleNotFoundError as error:
        if required or error.name != f"fixture.{name}":
            raise
        return None


def load(root):
    root = Path(root).resolve()
    if not (root / "fixture" / "__init__.py").exists():
        raise FileNotFoundError(f"{root}/fixture/__init__.py missing: run 'gdtf.py new' first")
    sys.path.insert(0, str(root))
    for name in [m for m in sys.modules if m == "fixture" or m.startswith("fixture.")]:
        del sys.modules[name]   # a second project in the same process
    modes = _module("modes")
    wheels = _module("wheels", required=False)
    return Project(root=root, identity=_module("identity"), tree=_module("geometry").TREE,
                   physical=_module("physical").PHYSICAL, modes=modes.MODES,
                   wheels=getattr(wheels, "WHEELS", []) if wheels else [],
                   custom_attributes=getattr(modes, "CUSTOM_ATTRIBUTES", {}))
