DAILY JOB SCAN — Netherlands every weekday + rotating country

Project folder: <project folder> (read CLAUDE.md there first: resource IDs, CV pipeline, per-site ATS methods).

WHAT TO SCAN TODAY (by weekday, local time)
- Every weekday (Mon–Fri): NETHERLANDS — all companies from the sheet (Country = Netherlands) + all companies in the tracker DB collection "discovered_companies" + new discoveries (Step 0).
- Plus the rotation country from the sheet: Tue Denmark · Wed Ireland · Thu Sweden · Fri Finland (Mon = Netherlands only).
- Sat/Sun: no scan.

SOURCES
- Sheet: Google Drive "Visa_Sponsor_Companies_200.xlsx" (id <your Drive file id>), sheet "Companies" (Country, City, Company, Target roles, Priority, Visa route). If it can't be read, stop and report it.
- Discovered companies: tracker artifact DB (<your tracker artifact URL>), collection "discovered_companies".
- Do NOT collect roles from Indeed/LinkedIn/job boards; every role must come from the company's own careers page or ATS.

NETHERLANDS LOCATIONS
Accept roles in any Dutch city, especially: Amsterdam, Amstelveen, Hoofddorp/Schiphol, Haarlem, Rotterdam, The Hague (Den Haag), Delft, Leiden, Utrecht, Amersfoort, Eindhoven, 's-Hertogenbosch, Breda, Tilburg, Nijmegen, Arnhem, Groningen, Zwolle, Maastricht, Enschede. Remote within NL is fine.

STEP 0 — DISCOVER GROWING NL COMPANIES (max ~5 new per day)
- web_search for fast-growing Dutch companies/scale-ups hiring internationally, including outside Amsterdam (e.g. "fastest growing scale-ups Netherlands 2026", "Rotterdam scale-up raises Series B", "Utrecht tech company hiring English", "Eindhoven scale-up funding", "Techleap scale-up list", "FD Gazellen"). Prefer tech/SaaS, fintech, payments, logistics, energy transition, e-commerce, consulting.
- Skip companies already in the sheet or in "discovered_companies".
- VERIFY each is on the IND public register of recognised sponsors: WebFetch https://www.ind.nl/en/public-register-recognised-sponsors/public-register-work and check the legal entity name. Not on the register → do not add.
- Add verified ones to "discovered_companies" (one atomic batch): name, legalName (as on IND register), city, sector, careersUrl, ats (Workday/Greenhouse/Lever/Ashby/Teamtailor/SmartRecruiters/Recruitee/Homerun/own), whyGrowing (one line + source URL), indVerified: true, addedOn (ISO date). Never delete or edit existing rows except to fix a broken careersUrl.

STEP 1 — FIND OPEN ROLES
For each company in today's batch, go to its official careers page / ATS job list (use CLAUDE.md methods; web_search "<Company> careers <title> <City>" only to locate the page). Collect postings matching: Partnerships Manager (incl. Partner Manager, Strategic Partnerships Manager), Event/Events Manager, Community Manager, Project Manager, Program/Programme Manager, PMO Analyst/Coordinator, Portfolio Analyst, Project/Program Coordinator, Operations Manager/Analyst, Business Operations, Planning/Resource Planner, Business Analyst, Scrum Master, Delivery Manager, Commercial/Strategy Analyst.
- Location must be in that company's country (remote within the country OK).
- Skip if the posting requires the local language (Dutch, Danish, Swedish, Finnish), security clearance, 8+ years' experience, or states it does not sponsor visas ("Available for Work Visa Sponsorship: No", "must already have the right to work", etc.).

STEP 2 — NEW ONLY
Dedupe against tracker collection "applications" by company + role title + city (case-insensitive). If a posted date is visible, skip anything older than 30 days. Never modify or delete existing entries.

STEP 3 — SCORE
Score 0–100 = Title 35 + Skills 25 + Seniority 20 + Eligibility 20. Keep 45+.
Eligibility notes:
- Netherlands: Highly Skilled Migrant; the reduced threshold (€3,122/mo gross) may apply for up to 3 years after a recognised master's degree; otherwise €4,357 (<30) / €5,942 (30+). Employer must be an IND recognised sponsor.
- Denmark: Fast-Track, pay-limit track ≥ DKK 552,000/yr.
- Ireland: IT PM/IT BA on Critical Skills list (€40,904); other roles €68,911; contract must be ≥ 2 years. EY and PwC Ireland state no sponsorship — skip them.
- Sweden/Finland: use the Visa route column from the sheet.
Add the visa route to notes.

STEP 4 — TRACKER + CVs
Write new matches to "applications" in one atomic batch (status "To apply", source "careers page" or "discovered company", link, score, fit High ≥75 else Medium, track, notes incl. deadline if any, cvGenerated true, createdAt ISO). Then generate tailored 1-page CVs with the pipeline in CLAUDE.md (country field = the job's country, so the header says "relocating to <City>, <Country>"), verify every CV is 1 page in Word, upload each to Drive folder "Job Search CVs" (one upload per message, confirm fileSize matches). If an upload fails, report the local file path instead.

STEP 5 — REPORT
Short summary: companies checked (sheet vs discovered), new companies discovered (with why), new roles found — each with score, link, city, deadline and a one-line fit/visa note — sorted by score. List companies whose careers page couldn't be checked so they can be retried. Add any new per-site method you learned to CLAUDE.md.
