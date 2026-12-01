"""Build tailored 1-page CVs (.docx) from a base profile + per-job tailoring.

Writes minimal WordprocessingML directly (no python-docx dependency) so files stay small.
Usage: python cv_builder.py  -> builds every job in jobs.json into ./cvs/
"""
import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).parent
OUT = ROOT / "cvs"

# ---- Your profile: replace this fictional persona with your own details ------------------
NAME = "Alex Example"
FILE_PREFIX = NAME.replace(" ", "_")
HOME = "Your City, Country"
CONTACT = "+00 000 000 000 | alex@example.com | linkedin.com/in/alex-example"

EXPERIENCE = {
    "job1": {
        "head": ("Example Software Ltd", "City, Country"),
        "sub": "B2B software company",
        "role": ("Project Manager", "2024 – Present"),
    },
    "job2": {
        "head": ("Example Retail Group", "City, Country"),
        "sub": None,
        "role": ("Scrum Master", "2022 – 2024"),
    },
    "job3": {
        "head": ("Example Services Agency", "City, Country"),
        "sub": "Public services provider",
        "role": ("Business Analyst", "2019 – 2022"),
    },
}

EDUCATION = [
    ("Example University — MSc in Business Administration", "2017 – 2019", "Thesis on digital operations."),
    ("Example University — BSc in Economics", "2014 – 2017", "Exchange semester abroad."),
]

CERTS = "Scrum certification | Project management certification"
LANGS = "English (fluent) | Second language (intermediate)"
EXTRA = "Volunteer at a local tech community."

# --- minimal docx XML helpers -------------------------------------------------
FONT = "Calibri"


def run(text, bold=False, italic=False, size=19, color=None):
    props = f'<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}"/>'
    if bold:
        props += "<w:b/>"
    if italic:
        props += "<w:i/>"
    if color:
        props += f'<w:color w:val="{color}"/>'
    props += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    return f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(runs, after=0, before=0, align=None, tab_right=False, bullet=False, border=False):
    ppr = f'<w:spacing w:before="{before}" w:after="{after}" w:line="240" w:lineRule="auto"/>'
    if align:
        ppr += f'<w:jc w:val="{align}"/>'
    if tab_right:
        ppr += '<w:tabs><w:tab w:val="right" w:pos="10466"/></w:tabs>'
    if bullet:
        ppr += '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:ind w:left="284" w:hanging="200"/>'
    if border:
        ppr += '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="2E5C88"/></w:pBdr>'
    return f"<w:p><w:pPr>{ppr}</w:pPr>{''.join(runs)}</w:p>"


def tab():
    return "<w:r><w:tab/></w:r>"


def section(title):
    return para([run(title.upper(), bold=True, size=21, color="2E5C88")], before=90, after=30, border=True)


def build_document(job):
    body = []
    body.append(para([run(NAME, bold=True, size=34, color="1E2430")], align="center"))
    body.append(para([run(job["headline"], bold=True, size=21, color="2E5C88")], align="center"))
    body.append(para([run(f"{HOME} — relocating to {job['city']}, {job.get('country', 'Denmark')} | " + CONTACT, size=17)],
                     align="center", after=20))

    body.append(section("Summary"))
    body.append(para([run(job["summary"])], after=10))

    body.append(section("Professional Experience"))
    for key in ("job1", "job2", "job3"):
        e = EXPERIENCE[key]
        body.append(para([run(e["head"][0], bold=True, size=20), tab(), run(e["head"][1], size=19)],
                         before=40, tab_right=True))
        if e["sub"]:
            body.append(para([run(e["sub"], italic=True, size=17, color="5C6577")]))
        body.append(para([run(e["role"][0], bold=True, italic=True), tab(), run(e["role"][1], italic=True)],
                         tab_right=True, after=10))
        for b in job["bullets"][key]:
            body.append(para([run(b)], bullet=True))

    body.append(section("Education"))
    for title, right, detail in EDUCATION:
        body.append(para([run(title, bold=True), tab(), run(right, italic=True)], tab_right=True))
        body.append(para([run(detail, size=18)], bullet=True))

    body.append(section("Certifications"))
    body.append(para([run(CERTS, size=18)]))

    body.append(section("Skills & Tools"))
    body.append(para([run("Skills: ", bold=True, size=18), run(job["skills"], size=18)]))
    body.append(para([run("Tools: ", bold=True, size=18), run(job["tools"], size=18)]))
    body.append(para([run("Languages: ", bold=True, size=18), run(LANGS, size=18)]))
    body.append(para([run("Community: ", bold=True, size=18), run(EXTRA, size=18)]))

    sect = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="567" w:right="720" w:bottom="567" w:left="720" w:header="0" w:footer="0" w:gutter="0"/>'
            '</w:sectPr>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            f"<w:body>{''.join(body)}{sect}</w:body></w:document>")


CONTENT_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                 '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
                 '</Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>')
DOC_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>'
            '</Relationships>')
NUMBERING = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
             '<w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/>'
             '<w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="284" w:hanging="200"/></w:pPr>'
             '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr></w:lvl></w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>')


def write_docx(job, path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("word/numbering.xml", NUMBERING)
        z.writestr("word/document.xml", build_document(job))


def main():
    OUT.mkdir(exist_ok=True)
    jobs = json.loads((ROOT / "jobs.json").read_text(encoding="utf-8"))
    for job in jobs:
        path = OUT / f"CV_{FILE_PREFIX}_{job['file_tag']}.docx"
        write_docx(job, path)
        print(path.name, path.stat().st_size)


if __name__ == "__main__":
    main()
