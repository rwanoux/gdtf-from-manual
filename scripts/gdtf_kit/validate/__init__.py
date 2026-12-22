"""Check a package (description.xml + files) against the GDTF 1.2 rules a schema check
cannot see, plus what GDTF Builder refuses. run(package) -> Report."""
import xml.etree.ElementTree as ET
from pathlib import Path

from gdtf_kit.validate import files, links, modes, structure, wiring
from gdtf_kit.validate.core import Report


def run(package):
    package = Path(package)
    report = Report()
    root = ET.parse(package / "description.xml").getroot()
    fixture = structure.check_structure(report, root)
    if fixture is None:
        return report
    attrs = links.check_attribute_definitions(report, fixture)
    geos = links.check_geometries(report, fixture)
    links.check_function_links(report, fixture, attrs)
    modes.check_modes(report, fixture, geos)
    wiring.check_wiring_attributes(report, fixture)
    wiring.check_pin_patches(report, fixture)
    files.check_model_files(report, fixture, package)
    files.check_media(report, fixture, package)
    files.check_values(report, fixture)
    return report
