"""FixtureType identity, revisions and protocols (GDTF Tables 3, 4 and 69-73).

Sources: TODO manual page of the specifications. FixtureTypeID was generated once by
`gdtf.py new`: never regenerate it (readers key their libraries on it).
"""
IDENTITY = dict(
    Name="{{NAME}}", ShortName="{{SHORT_NAME}}", LongName="{{MANUFACTURER}} {{NAME}}",
    Manufacturer="{{MANUFACTURER}}",
    # One paragraph from the specifications: source, optics, power, IP rating, safety distances
    Description="TODO: description from the manual's specifications",
    FixtureTypeID="{{UUID}}",
    CanHaveChildren="No",
)
MODEL_PREFIX = "{{PREFIX}}"   # fixture part mesh files: <prefix>Base.glb...
ARCHIVE_LABEL = "Manual"      # <Manufacturer>@<Name>@<label>.gdtf: the manual revision, e.g. "Manual V2"
# (date UTC "YYYY-MM-DDTHH:MM:SS", text); None = the --date of the build (newest last)
REVISIONS = [(None, "Created from the user manual")]
# Only what the manual states. Art-Net / sACN: [] = DMX mapped 1:1, else [(Key, Value)].
# RDM only with the published IDs: {"FTRDM": dict(ManufacturerID="0x....", DeviceModelID="0x....",
#     software=[("0x01", [("0x0001", "<DMX mode name>")])])}
PROTOCOLS = {}
