"""Build 1-page cover letters (.docx) in the same style as the CVs.

  python cover_letter.py letters.json out_dir
letters.json: [{"file_tag": "Adyen_Amsterdam", "company": "Adyen", "role": "...", "city": "Amsterdam", "country": "Netherlands",
                "greeting": "Dear Hiring Team,", "paragraphs": ["...", "..."]}]
Writes Cover_Letter_<name>_<file_tag>.docx and a .txt copy (for forms with a text box).
"""
import sys, os, json, zipfile, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cv"))
from cv_builder import NAME, CONTACT, HOME, FILE_PREFIX, run, para, CONTENT_TYPES, RELS, DOC_RELS, NUMBERING


def document(L):
    b = [para([run(NAME, bold=True, size=30, color="1E2430")]),
         para([run(f"{HOME} — relocating to {L['city']}, {L['country']} | " + CONTACT, size=17)], after=240),
         para([run(dt.date.today().strftime("%d %B %Y"), size=20)], after=200),
         para([run(f"Re: {L['role']} — {L['company']}", bold=True, size=21, color="2E5C88")], after=200),
         para([run(L.get("greeting") or "Dear Hiring Team,", size=21)], after=160)]
    for p in L["paragraphs"]:
        b.append(para([run(p, size=21)], after=160))
    b.append(para([run("Kind regards,", size=21)], before=80))
    b.append(para([run(NAME, bold=True, size=21)]))
    sect = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            f"<w:body>{''.join(b)}{sect}</w:body></w:document>")


def main(src, out):
    os.makedirs(out, exist_ok=True)
    for L in json.load(open(src, encoding="utf-8")):
        base = os.path.join(out, f"Cover_Letter_{FILE_PREFIX}_{L['file_tag']}")
        with zipfile.ZipFile(base + ".docx", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", CONTENT_TYPES)
            z.writestr("_rels/.rels", RELS)
            z.writestr("word/_rels/document.xml.rels", DOC_RELS)
            z.writestr("word/numbering.xml", NUMBERING)
            z.writestr("word/document.xml", document(L))
        open(base + ".txt", "w", encoding="utf-8").write(
            "\n\n".join([L.get("greeting") or "Dear Hiring Team,"] + L["paragraphs"] + ["Kind regards,\n" + NAME]))
        print(os.path.basename(base) + ".docx")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
