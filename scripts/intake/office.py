"""Office documents (LibreOffice headless): text documents and slides become a PDF read
by pdf.py; spreadsheets become one CSV per sheet (DMX charts are often spreadsheets)."""
from intake import pdf, tools

# CSV filter options: comma, double quote, UTF-8, from row 1, ..., -1 = every sheet
CSV_ALL_SHEETS = "csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,false,false,false,-1"


def soffice(source, folder, target):
    profile = folder / ".lo-profile"   # private profile: no clash with a running LibreOffice
    return tools.run(["soffice", f"-env:UserInstallation=file://{profile}", "--headless",
                      "--convert-to", target, "--outdir", folder, source], timeout=600)


def convert_document(source, folder):
    soffice(source, folder, "pdf")
    converted = folder / f"{source.stem}.pdf"
    if not converted.exists():
        return dict(facts={}, outputs=[], notes=["LibreOffice could not convert the document"])
    result = pdf.convert(converted, folder)
    result["outputs"].insert(0, converted.name)
    return result


def convert_spreadsheet(source, folder):
    soffice(source, folder, CSV_ALL_SHEETS)
    sheets = sorted(p.name for p in folder.glob("*.csv"))
    notes = [f"{len(sheets)} sheet(s) as CSV"] if sheets else ["LibreOffice could not convert the spreadsheet"]
    return dict(facts={"sheets": len(sheets)}, outputs=sheets, notes=notes)


def convert(source, folder, kind):
    return convert_spreadsheet(source, folder) if kind == "spreadsheet" else convert_document(source, folder)
