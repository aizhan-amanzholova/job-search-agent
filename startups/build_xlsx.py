import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from startup_lists import GROWTH, FUNDED, KN
ats = json.load(open("ats_found.json", encoding="utf-8"))
IND = {"Morphotonics": "On IND register", "Keiron Printing Technologies": "On IND register", "Neno": "NOT on IND register (Oct 2026)"}
NAMES = {"NL": "Netherlands", "DK": "Denmark", "SE": "Sweden", "IE": "Ireland"}
F = Font(name="Arial", size=10); B = Font(name="Arial", size=10, bold=True, color="FFFFFF")
HF = PatternFill("solid", fgColor="1F4E78"); YF = PatternFill("solid", fgColor="FFF2CC"); GF = PatternFill("solid", fgColor="E2EFDA")
HDR = ["#", "Country", "Company", "City", "Sector", "Why it's on the list", "Source", "Website", "Careers page", "Job feed (ATS)", "Open jobs (10 Nov)", "Visa / IND note", "In daily scan"]
W = [4, 12, 26, 16, 34, 52, 40, 20, 34, 30, 10, 30, 10]

def feed(a):
    if a["src"]: return f'{a["src"]}: {a["arg"]}'
    return a.get("other") and f'other: {a["other"]}' or ""

def sheet(ws, rows):
    ws.append(HDR)
    for c in ws[1]: c.font, c.fill, c.alignment = B, HF, Alignment(wrap_text=True, vertical="center")
    for i, (cc, co, city, sec, ev, src, dom) in enumerate(rows, 1):
        a = ats.get(co, {})
        note = IND.get(co, "Check IND register" if cc == "NL" else "Ask about sponsorship")
        ws.append([i, NAMES[cc], co, city, sec, ev, src, dom, a.get("url", ""), feed(a), a.get("n") or None, note, "yes" if a.get("src") else "no"])
        r = ws.max_row
        for c in ws[r]: c.font, c.alignment = F, Alignment(wrap_text=True, vertical="top")
        if ev == KN or "verify" in ev or "older than Aug" in ev: ws.cell(r, 6).fill = YF
        if a.get("src"): ws.cell(r, 10).fill = GF
    for j, w in enumerate(W, 1): ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "D2"; ws.auto_filter.ref = ws.dimensions

wb = Workbook()
sheet(wb.active, GROWTH); wb.active.title = "Fastest growing 50"
sheet(wb.create_sheet("Recently funded 50"), FUNDED)
ab = wb.create_sheet("About")
for line in [
  "Startup lists for the visa-sponsor job search - built 10 Nov 2026",
  "Countries: Netherlands, Denmark, Sweden, Ireland. Companies already in Visa_Sponsor_Companies_200.xlsx are left out.",
  "Fastest growing 50: Deloitte Technology Fast 50 NL 2026 and Ireland 2025, FT1000 2026, Landbase Stockholm headcount growth (12 months), Seedtable Denmark ranking.",
  "  Yellow 'Why' cell = from background knowledge or an unconfirmed source, not a 2026 ranking; verify before relying on it.",
  "Recently funded 50: pre-seed to Series B rounds announced Aug-Nov 2026 (ArcticStartup, Silicon Republic, EU-Startups, Dealroom, FinSMEs, iamsterdam).",
  "  Small startups (<20 people) often cannot sponsor a visa. In NL only IND-recognised sponsors can use the Highly Skilled Migrant route; check the register before applying.",
  "Website column: domain used to find the careers page; for the smallest startups it was inferred from the name and may be wrong.",
  "Job feed: green = public job API found; these companies are now in the daily scan (scan/daily_sources.py, ids 301+).",
  "Open jobs = all openings on the board on 10 Nov (any role, any country), not just PM/BA roles in the target country.",
]:
    ab.append([line]); ab.cell(ab.max_row, 1).font = F
ab["A1"].font = Font(name="Arial", size=12, bold=True); ab.column_dimensions["A"].width = 140
wb.save("../Startups_NL_DK_SE_IE.xlsx")
print("ok")
