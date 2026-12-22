"""FixtureType identity, revisions and protocols of the Infinity iW-1240 RDM.

Sources: manual 41527_MANUAL_F_V2 p.8 and p.50 (specifications). FixtureTypeID fixed once
by the first build: never regenerate it (readers key their libraries on it).
"""
IDENTITY = dict(
    Name="iW-1240 RDM", ShortName="iW-1240", LongName="Infinity iW-1240 RDM", Manufacturer="Infinity",
    Description=("Moving head LED wash, 12 x 40 W RGBW 4-in-1 Osram Ostar LEDs, "
                 "motorised zoom 4.5-36 degrees, pan 540 / tilt 270 degrees (16 bit). "
                 "Per-LED pixel control in 63ch and DMX + Art-Net modes. "
                 "100-240 V AC 50/60 Hz, 460 W, fuse T6.3AL/250V. IP20. "
                 "Max ambient temperature 40 C, max housing temperature 80 C. "
                 "Min distance 0.5 m from flammable surfaces, 1.5 m from the lit object."),
    FixtureTypeID="AC0776B3-8471-4B1D-AF7C-FF84823F7524",
    CanHaveChildren="No",
)
MODEL_PREFIX = "iW-1240_"      # fixture part mesh files: iW-1240_Base.glb...
ARCHIVE_LABEL = "Manual V2"    # Infinity@iW-1240 RDM@Manual V2.gdtf
# (date UTC, text); None = the --date of the build
REVISIONS = [
    ("2026-12-20T09:42:20", "Created from user manual 41527_MANUAL_F_V2 and product photo"),
    (None, "Detailed models (3 levels of detail, SVG views), connector models and pin patches, "
           "emitters, colour macro wheel, DMX profiles, mode masters, macros, inventory, "
           "magnets; cited web sources"),
]
# Art-Net with the default 1:1 mapping. FTRDM left out: the RDM DeviceModelID of the
# iW-1240 is published nowhere (NOTES.md).
PROTOCOLS = {"Art-Net": []}
