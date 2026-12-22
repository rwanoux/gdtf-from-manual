# Web research: filling the gaps the documents leave

Search the web only for what the user's documents do not give, and cite every source in
NOTES.md (URL + what was taken from it). The documents the user sent always win over a
web page; when they disagree, keep the document's value and note the difference.

## Worth searching

| Missing | Where to look |
|---|---|
| LED die data (peak, bandwidth, flux, CCT) | the die maker's datasheet (OSRAM / ams OSRAM, Cree, Luminus, Nichia, Lumileds) for the part the manual names |
| Photometric table, IES file, CAD drawing | the manufacturer's product page and download area |
| Weight, dimensions, power of the exact version | manufacturer product page, distributor spec sheet |
| RDM IDs | ESTA manufacturer IDs (tsp.esta.org, "RDM manufacturer ID"); Open Lighting RDM database (rdm.openlighting.org) for DeviceModelID; FTRDM needs both, else leave it out |
| Connector types | the manufacturer's spec page, rear panel photos |
| Firmware versions, DMX personalities | manufacturer firmware notes |

## Rules

- **Never copy a third-party GDTF** (GDTF Share, manufacturer downloads): no models, no
  wheel media, no FixtureTypeID, no description.xml fragments. Reading one to cross-check a
  chart or to learn how a reader writes a node is fine; say so in NOTES.md.
- **No personal data in queries**: search for the product, never for the user, their
  company or their project.
- **Prefer primary sources**: the manufacturer and the component maker before forums,
  shops and rental catalogues; date the source when it states a version.
- **One line per source** in NOTES.md "Sources": title, URL, what was taken, and whether it
  confirms or contradicts the documents.
- When nothing is found, say so (NOTES.md "Hypothèses") and keep the stated default.
