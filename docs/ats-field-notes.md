# ATS field notes

How each company's careers site actually exposes its jobs, collected while building the scanner (Sep–Nov 2026). Endpoints change, so treat these as a starting point.

## Daily scanner
- Feeds added 2026-11-08 (all in `daily_all.py`): **SuccessFactors career-site-builder** (Grundfos, Ambu, Danfoss): GET `/search/` for the `CSRF-Token` + cookie, then POST `/services/recruiting/v1/jobs` `{"locale":"en_GB","pageNumber":N,"location":"Denmark",...}` (10/page) — fixes the "0 rows" these sites gave before. **SF tile layout** (Carlsberg `careers.carlsberg.com`): rows are `a.jobTitle-link` tiles, not `tr.data-row`. **Oracle Recruiting** REST works only WITHOUT a `keyword` param: Danske Bank `ejqi.fa.ocs.oraclecloud.eu` `CX_1001`, BNY `eofe.fa.us2.oraclecloud.com` `CX_1001` (filter PrimaryLocation). **Workable** `apply.workable.com/api/v1/widget/accounts/<x>`: Fenergo `fenergocareers`, Davy `davy`. **Heineken**: `careers.theheinekencompany.com/job-listing?operatings_company[]=321&page=0,0,N` (321 = HEINEKEN Netherlands; the `country` param is ignored). H&M = SmartRecruiters `HMGroup`; Randstad = Workday `randstad.wd502 randstadCareers`; Volvo Group SF `jobs.volvogroup.com`; Boston Scientific SF `jobs.bostonscientific.com`.
- Startups (2026-11-10): `Startups_NL_DK_SE_IE.xlsx` (sheets "Fastest growing 50", "Recently funded 50"; data in `startups/startup_lists.py`, feeds probed by `startups/probe_ats.py` → `ats_found.json`, workbook by `build_xlsx.py`). 34 of them with a public feed are in `daily_sources.py` as ids 301+ (priority "S"). Added a `personio` fetcher (XML feed, arg = `https://<co>.jobs.personio.de`). Teamtailor args must be a bare host (no `https://`). Most recently funded startups have no ATS feed (Webflow/Notion careers pages).
- Feed added 2026-11-09: **Demant** = `sf_tiles` on `https://careers.demant.com` (the `/demant/go/...` page now 404s; CSB JSON API returns 401). `/search/?q=&locationsearch=Denmark&startrow=N` shows 10 jobs/page and each tile repeats its link 3x, so `sf_tiles` now dedupes per page and steps by 10 (it stepped by 25 before, skipping rows). Only ~15 DK jobs out of ~300 site-wide. Carlsberg tiles still give just 10 DK rows (startrow looks ignored).
- Still no feed (2026-11-08): Ørsted (`/api/jobs/jobList` needs an unknown POST body), Atlas Copco (`www.jobs.atlascopcogroup.com` CSB API returns 0), Siemens Energy (Avature, no location filter), Einride (Jobylon widget), Kearney (recsolu), NNIT (csod), Klarna, Electrolux, SKF, Scania, Sinch, Lundbeck, IKEA, Bestseller, ABN AMRO, Backbase, Deloitte NL, Cognizant, Infosys, TCS (403), Tesla (403), H&M is solved but Indeed/Canon (403).


## Checking the career sites (what worked on 2026-09-29)
Web search mostly returns stale/filled postings, so check each company's live job list on its own ATS:
- **SuccessFactors-style** (`/search/?q=...&locationsearch=Denmark`, rows `tr.data-row a.jobTitle-link`): Vestas, Novo Nordisk, Coloplast, DSV (jobs.dsv.com), Carlsberg, Demant (`/demant/go/Demant-Vacancies-EN/9062301/`, click "More Search Results").
- **Workday** (POST `/wday/cxs/<tenant>/<site>/jobs`, run from that origin in the browser): SimCorp (`simcorp/SimCorp_Jobs`), GN (`gn/GN-Careers`), Saxo (`saxobank/CareeratSaxoBank`, HQ jobs show as "Headquarters"), Workday (`workday/Workday`).
- **Phenom** (`/search-results?keywords=`, jobs JSON embedded in HTML): Genmab, Mastercard.
- **Pandora**: `careers.pandoragroup.com/jobs?filter[category][0]=Corporate&filter[country][0]=Denmark`.
- Greenhouse / Ashby / Teamtailor JSON: Trustpilot (`boards-api.greenhouse.io/v1/boards/trustpilot/jobs`), Pleo (`api.ashbyhq.com/posting-api/job-board/pleo`), Templafy (`templafy.teamtailor.com/jobs`).
- Unity states no visa sponsorship — skip it.

### Ireland (2026-09-30)
- **No sponsorship — skip:** EY and PwC Dublin postings all say "Available for Work Visa Sponsorship: No". Check every posting for that line.
- Greenhouse boards (`boards-api.greenhouse.io/v1/boards/<token>/jobs`, fetch from that origin in the browser): stripe, intercom, airbnb, doordashusa, hubspotjobs, tines, flipdish, mongodb.
- Workday — search the city name ("Dublin"), page through, and filter titles yourself (keyword search is poor): salesforce.wd12 `External_Career_Site`, workday.wd5 `Workday`, paypal.wd1 `jobs`, statestreet.wd1 `Global`, ntrs.wd1 `northerntrust`, medtronic.wd1 `MedtronicCareers`, intel.wd1 `External`, zendesk.wd1 `zendesk`, pwc.wd3 `Global_Experienced_Careers`.
- Amazon: `amazon.jobs/en/search.json?base_query=...&country=IRL&result_limit=100` (basic_qualifications are in the JSON).
- Google: `google.com/about/careers/applications/jobs/results?location=Dublin%2C%20Ireland&q=...` — read the rendered page (DOMParser is blocked by Trusted Types).
- Microsoft: Eightfold site `apply.careers.microsoft.com/careers?query=...&location=Dublin%2C%20Ireland&sort_by=timestamp` (the API returns 403; read the page).
- Meta: `metacareers.com/jobs?offices[0]=Dublin%2C%20Ireland&q=...`, then open `profile/job_details/<id>` for qualifications.
- Apple: `jobs.apple.com/en-ie/search?location=ireland-IRL&sort=newest` (&page=2).
- Mastercard: Phenom (see above). ServiceNow: SmartRecruiters `api.smartrecruiters.com/v1/companies/ServiceNow/postings?country=ie`. Wayflyer: Ashby. Workhuman: `workhuman.com/company/careers/list/`. EY: SuccessFactors `careers.ey.com/ey/search/`.
- Not yet solved: TikTok, LinkedIn (own site), Indeed, Citi, BNY, Fiserv, Deloitte, Boston Scientific.
### Netherlands (2026-09-30)
- `curl`/Python `urllib` from Bash reaches the ATS APIs directly (no browser needed). Workday: POST `https://<host>/wday/cxs/<tenant>/<site>/jobs` with `{"appliedFacets":{},"limit":20,"offset":N,"searchText":"Netherlands"}`; `total` is only on the first page. Details: GET `/wday/cxs/<tenant>/<site>/job/...` (the `externalPath`).
- Workday tenants: philips.wd3 `philips/jobs-and-careers`, nike.wd1 `nike/nke` (Hilversum), pvh.wd1 `pvh/PVH_Careers`, wk.wd3 `wk/External`, relx.wd3 `relx/ElsevierJobs`, shell.wd3 `shell/ShellCareers`, ing.wd3 `ing/ICSGBLCOR`, vanderlande.wd3 `vanderlande/careers`, lighting.wd3 `lighting/jobs-and-careers` (Signify), accenture.wd103 `accenture/AccentureCareers`, unilever.wd3 `unilever/Unilever_Experienced_Professionals`, salesforce.wd12.
- Greenhouse: adyen, catawiki, realtimeboardglobal (Miro), databricks, elastic, bird. Recruitee: bunq, vitestro. Ashby: axelera, quantware. SmartRecruiters: Expeditors.
- Booking.com: `jobs.booking.com/api/jobs?location=Netherlands&limit=100&page=N` (full description in JSON; check the "relocation"/"based in NL" line).
- Phenom (`<base>/search-results?keywords=...&from=N`, parse `"eagerLoadRefineSearch"` JSON): Just Eat Takeaway `careers.justeattakeaway.com/global/en`, AkzoNobel `careers.akzonobel.com/gb/en` (location strings use "NLD").
- Uber: from `jobs.uber.com` in the browser, `fetch('/api/jobs/search/?q=&page=N')` (10/page, ~57 pages), filter `Locations[].Country=='Netherlands'`.
- ASML: `asml.com/en/careers/find-your-job?job_country=Netherlands&query=...` (read rendered links). Mollie: `jobs.mollie.com/vacancies` (rendered). TomTom: `tomtom.com/careers/joboverview/` (rendered). Backbase: `backbase.com/careers/jobs` (rendered, few NL roles).
- IND register: `curl` the register page once (~1 MB HTML, ~13k names) and grep legal names locally. Nike's EMEA entity (Nike European Operations Netherlands B.V.) is NOT listed; only "Nike Retail".
- Dutch required (skip): Accenture NL junior consulting roles, most ABN AMRO/Rabobank roles.
- Not yet solved (NL): Heineken (age gate needs birth year), dsm-firmenich (Eightfold, client-rendered), ABN AMRO (keyword filter ignored), Rabobank (403), Tesla (403), Bitvavo, ASICS, Rituals, Randstad, Deloitte NL, Capgemini NL, Cognizant, Infosys, TCS, Metyis, Sendcloud, Prosus, FrieslandCampina, Swapfiets, Picnic (only graduate programmes found), Nearfield Instruments, Gradyent.

### Scan scripts (2026-10-02)
- `scan/ats.py` has fetchers (greenhouse, ashby, lever, recruitee, smartrecruiters, teamtailor, workday, successfactors, oracle_hcm, booking, phenom) + a title filter; `scan/scan.py` runs the NL+FI set in parallel and writes `all.json` / `cand.json`; `python scan/detail.py <url>...` prints full descriptions. Run with `PYTHONIOENCODING=utf-8`. Work in a short folder (e.g. `a short working folder`) — Python fails on the long tool-results/scratchpad paths (MAX_PATH).
- New NL boards: Mollie, Bitvavo, Prosus = Ashby (`mollie`, `bitvavo`, `prosus`); Miro also on Ashby `miro`; bol = Greenhouse `bolcom`; Mendix = Lever `mendix`; ASM = Greenhouse `asm`; Flow Traders = Greenhouse `flowtraders`. JET Workday is `wd3.myworkdaysite.com/wday/cxs/takeaway/JET-ECS-R/job/...`.
- ASML: client-rendered — navigate the browser to `find-your-job?job_country=Netherlands&query=<kw>`, wait ~5 s, read `a[href*="/careers/find-your-job/"]`; detail pages fetch fine with curl. Netflix: `explore.jobs.netflix.net/careers?location=Amsterdam%2C%20Netherlands` (rendered, few roles). Uber method above still works.
- IND register: `curl` now fails (exit 000). Open it in the browser, collect `table tr` innerText into an array, and regex-match names.
- Discovered companies (2026-10-02): ViCentra (Recruitee `vicentra`), Monumental (Ashby `monumental`, deployment roles need native Dutch), Toloka AI (Greenhouse `toloka`, mostly freelance), Leyden Labs (Recruitee `leydenlabs`). Eye Security is NOT on the IND register.

### Netherlands (2026-10-12)
- Added boards: JET Workday `wd3.myworkdaysite.com` `takeaway/JET-ECS-R`, Mews Greenhouse `mewssystems`, WorkFlex Teamtailor `careers.workflex.com/jobs`, ONWARD Medical HiBob `onwardmedical.careers.hibob.com/jobs` (click "View all"; currently Lausanne/US only).
- Booking.com detail pages don't render via curl; read `desc` from the API JSON in `all_nl.json`. ASM Greenhouse detail: `boards-api.greenhouse.io/v1/boards/asm/jobs/<gh_jid>` (asm.com link 404s via curl). ASML detail pages fetch fine with curl; use keywords project / planner / analyst (the "program manager" search returns noise).
- Uber `/api/jobs/search/?q=&page=N` returned only 4 NL roles across 64 pages. TomTom `joboverview` renders; filter links on "Netherlands". Netflix `explore.jobs.netflix.net` lists 5 NL roles (none ops/PM).
- Not on the IND register (skip): RIFT, Wonderful, eyeo, Volta Energy. Not found on Greenhouse/Ashby/Lever/Recruitee: Picnic, WeTransfer, Sendcloud, Swapfiets, Nearfield Instruments (Recruitee API returns null). Backbase `careers/jobs` rendered no job links.
- Dutch-language posting (skip): Vitestro "(Customer) Implementation & Optimization Manager" (Dutch/Danish hospital rollouts).

### Denmark + NL (2026-10-13)
- `scan/scan_dk.py` = DK run (SuccessFactors, Workday, Greenhouse/Ashby/Teamtailor, Phenom); `scan/dk2.py` adds Workday searched "Denmark"/"Copenhagen" + Coloplast. Run both from `a short working folder` after copying `scan/*.py` there.
- SuccessFactors hosts that work: `careers.vestas.com`, `careers.novonordisk.com`, `jobs.dsv.com`, `careers.coloplast.com` (NOT jobs.coloplast.com). Carlsberg host unknown (careers.carlsberggroup.com doesn't resolve, careers.carlsberg.com returns 0 rows). Demant's generic `/search/` returns 0 rows; use the `/demant/go/...` page.
- Workday with empty searchText returns locations like "2 Locations"; always search "Denmark" or "Copenhagen". GN `gn.wd3 gn/GN-Careers` now returns 0 jobs (tenant/site probably changed; unsolved).
- Genmab Phenom links to Workday `genmab.wd3.myworkdayjobs.com/Genmab_Careers_Site` (detail: `/wday/cxs/genmab/Genmab_Careers_Site/job/...`).
- Pandora: curl `careers.pandoragroup.com/jobs/page/<n>?filter%5Bcategory%5D%5B0%5D=Corporate&filter%5Bcountry%5D%5B0%5D=Denmark` (pages 1-3); links are `/<slug>/job/<hex id>`; detail pages fetch fine with curl.
- Novo Nordisk detail pages show "Application deadline" and Danish requirements in plain text via curl.
- Personio boards: XML feed `https://<co>.jobs.personio.de/xml?language=en` (also `.com`): Silverflow (`silverflow.jobs.personio.com`), Ore Energy (`ore-energy.jobs.personio.de`).
- ASML keyword "analyst" returns almost nothing; "planner" returns the Planning team roles (mostly supply-chain specialists needing SAP/demand planning).
- IND register in browser still works: collect `table tr` innerText (~13k rows). Not on register: Duna, Kynexis. VitalFluid is on the register but hires via agency Top of Minds (no own careers page), so not added.
- 8+ yrs (skip): Booking "Senior Business Operations Manager - CBO Office", Vanderlande IT Service Delivery Manager / Senior Program Manager IE&T (10+), ASM Digital Transformation Business Partner, Genmab Senior PM CMC (8-10), ASML Transport Materials Manager (8-10). Danish required: Novo Nordisk Manufacturing Project Manager (Bagsværd).

### Finland (2026-10-02)
- Greenhouse: Wolt `wolt`, RELEX `relex` (job links are `relexsolutions.com/careers/jobs/?gh_jid=`), Smartly.io `smartlyio`, Oura `oura`, Solita `solita`. Ashby: Supercell `supercell`, Reaktor `reaktor`, ICEYE `iceye`. Lever: Pipedrive. Teamtailor: Futurice `careers.futurice.com`, Swappie `careers.swappie.com` (listing parse returned nothing).
- Workday (search "Finland"): KONE `kone.wd3 kone/Careers`, Valmet `valmet.wd103 valmet/External`, UPM `upm.wd103 upm/Careers`; Accenture search "Helsinki".
- SuccessFactors (`/search/?q=&locationsearch=Finland&startrow=N`): Fortum `jobs.fortum.com`, Neste `jobs.neste.com`, Wärtsilä `careers.wartsila.com`, Vaisala `careers.vaisala.com`, Metso `careers.metso.com`.
- Nokia: Oracle HCM REST `fa-evmr-saasfaprod1.fa.ocs.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true&expand=requisitionList&finder=findReqs;siteNumber=CX_1,limit=200,keyword="<kw>"`, then filter PrimaryLocation for Finland.
- Skip: Neste project managers need Finnish; Wärtsilä IT PMs ask 8+ yrs.
- Not yet solved (FI): Aiven, Supermetrics, Varjo, Nosto, Rovio, Nordea, Zalando Helsinki (API 500), Supercell (no ops roles).

- Not yet solved (client-rendered or behind a consent wall): LEGO, Danfoss, Maersk (no country filter), Zendesk, Microsoft, Danske Bank, Ørsted, Novonesis, LEO Pharma, Lundbeck, Grundfos, IKEA, Accenture, NNIT (csod), Valcon, Nexi, Vipps MobilePay, Bestseller, Planday, Google, Too Good To Go.

### NL + Finland (2026-10-23)
- New FI boards: ICEYE = Ashby `iceye` (postings say "security screening (incl. SUPO)" — treat as clearance, skip), Metso SuccessFactors `careers.metso.com` works. Wärtsilä Vaasa PM needs Finnish + Swedish; Valmet Tampere coordinator needs Finnish; Neste roles list an application deadline in the body ("latest by …").
- FI boards that don't exist: Aiven / Supermetrics / Varjo / Nosto are not on Greenhouse, Ashby or Lever; `careers.rovio.com` doesn't resolve. Still unsolved.
- Recruitee embedded widget: the page HTML has `new RTWidget({"companies":["<id>"]...})`; the jobs are at `https://career.recruitee.com/api/c/<id>/widget/?widget=true` (JSON `offers`). Morphotonics id `9ls5ocko12`.
- IND register (browser, `table tr` innerText) checked 2026-10-23: on the register — Morphotonics B.V., Keiron Printing Technologies B.V., The Protein Brewery B.V., Catawiki B.V., Raxio Group B.V. Not on it: EUCLYD, Neno. keiron.com / keiron.nl are parked domains (no careers page found).
- Skip (8+/10+ yrs or Dutch): Adyen Senior Payments Partnerships Manager - Visa (8+), Philips SPS DI Operations Leader (10+), Vanderlande Senior PM Airports (10+, Dutch). JET Finance Transformation Manager needs a senior accounting/R2R background. Shell "Commercial Operations Development Program" R210694 = the tracked "STR Operations Development Program" (renamed). AkzoNobel Phenom still lists filled roles (Project Officer showed "has been filled").

### NL + Ireland (2026-11-18)
- Workday returns HTTP 429 to scripts after the 07:30 `daily_all.py` run (16 tenants failed today, retries with sleeps still 429). Fix: open `https://<host>/en-US/<site>` in the built-in browser and run `fetch('/wday/cxs/<tenant>/<site>/jobs', {method:'POST', ...})` from that origin; detail = GET `/wday/cxs/<tenant>/<site>/job/<externalPath>`. Worked for accenture, pvh, salesforce, workday, statestreet, ntrs, fiserv, medtronic, intel, rituals.
- **Northern Trust Ireland: no sponsorship** ("unable to provide employment permit sponsorship", every Limerick posting) — treat as skip.
- Optics11 (Recruitee `optics11`, Amsterdam) roles need an AIVD Certificate of No Objection (security screening) — treat as clearance, skip. Cradle Bio = Ashby `cradlebio`. Tiqets = Homerun `tiqets.homerun.co` → `jobs.tiqets.work` (rendered; read page text). Framer careers = own page, no ATS feed found.
- Booking.com detail: the `jobs.booking.com/booking/jobs/<id>` page doesn't render via curl; read `description` from `/api/jobs?location=Netherlands&limit=100&page=N`. Fenergo detail: `apply.workable.com/api/v2/accounts/fenergocareers/jobs/<shortcode>`. Primark detail: `api.smartrecruiters.com/v1/companies/primark/postings/<id>`.
- Apple detail pages are client-rendered and the Description / Qualifications sections are collapsed (innerText is empty until expanded). Meta: `profile/job_details/<id>` innerText from "Minimum Qualifications".
- Ireland contract rule: Primark "Change Manager (18 Month FTC)" skipped (<2 years); the 24-month FTC roles qualify.
