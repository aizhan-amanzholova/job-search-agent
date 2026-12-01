"""Daily scan of every company in Visa_Sponsor_Companies_200.xlsx (NL / DK / SE / IE).

    cd scan
    set PYTHONIOENCODING=utf-8 && python daily_all.py

Pulls live postings from each company's own ATS (daily_sources.py), keeps roles in the
company's country whose title matches the target roles (ats.relevant), and diffs against
previous runs. Writes to ..\\daily\\:
    seen.json             first-seen date per role (state between runs)
    YYYY-MM-DD.json       today's matches, each flagged new / tracked
    YYYY-MM-DD.html       readable report (new roles first, then coverage)
    latest.json           copy of today's json for the scheduled Claude run
"""
import datetime as dt, html, json, os, re, sys, urllib.parse, urllib.request
from ats import UA, get, run, relevant, greenhouse, ashby, lever, recruitee, smartrecruiters, workday as _workday, \
    successfactors, booking, phenom
from daily_sources import S

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "daily")
os.makedirs(OUT, exist_ok=True)
TODAY = dt.date.today().isoformat()

CNAME = {"NL": "Netherlands", "DK": "Denmark", "SE": "Sweden", "IE": "Ireland"}
CC2 = {"NL": "nl", "DK": "dk", "SE": "se", "IE": "ie"}
LOC = {
    "NL": r"netherlands|nederland|amsterdam|rotterdam|utrecht|eindhoven|den haag|the hague|gravenhage|delft|leiden|haarlem|"
          r"hoofddorp|schiphol|amstelveen|diemen|hilversum|veldhoven|veghel|tilburg|breda|groningen|nijmegen|arnhem|"
          r"maastricht|zwolle|enschede|amersfoort|hertogenbosch|den bosch|zaandam|alkmaar|apeldoorn|venlo|heerlen|geleen|"
          r"^best$|^best,|drachten|leeuwarden|assen|deventer|helmond|almere|hengelo|wageningen|noordwijk",
    "DK": r"denmark|danmark|copenhagen|k.benhavn|kobenhavn|aarhus|odense|aalborg|billund|bagsv.rd|bagsvaerd|ballerup|lyngby|"
          r"s.borg|hellerup|kastrup|hedehusene|humleb.k|humlebaek|kalundborg|taastrup|hiller.d|sm.rum|smorum|vejle|kolding|"
          r"esbjerg|horsens|nordborg|bjerringbro|herlev|valby|m.l.v|gladsaxe|br.ndby|glostrup|roskilde|ish.j",
    "SE": r"sweden|sverige|stockholm|gothenburg|g.teborg|goteborg|malm.|lund\b|uppsala|s.dert.lje|sodertalje|nacka|solna|"
          r"link.ping|v.ster.s|helsingborg|j.nk.ping|ume.|kista|sundbyberg|torslanda|huskvarna|sandviken|karlstad|"
          r"norrk.ping|.rebro|lule.|gävle|g.vle",
    "IE": r"ireland|dublin|cork|galway|limerick|kilkenny|leixlip|waterford|athlone|sligo|shannon|clonmel|dundalk|"
          r"letterkenny|carlow|swords|blanchardstown|sandyford",
}
CODES = {"NL": r"\b(NL|NLD)\b", "DK": r"\b(DK|DNK)\b", "SE": r"\b(SE|SWE)\b", "IE": r"\b(IE|IRL)\b"}
NOT_IE = re.compile(r"northern ireland|belfast|derry|newry", re.I)


THESIS = re.compile(r"thesis|exjobb|master.?s? project|summer job|student assistant|studiejob|studentermedhj", re.I)


def relevant(title, _base=relevant):
    return _base(title) and not THESIS.search(title)


def in_country(cc, loc):
    if not loc or re.fullmatch(r"\s*\d+ Locations\s*", loc):
        return None  # unknown (Workday shows "2 Locations" for multi-site roles)
    if cc == "IE" and NOT_IE.search(loc) and not re.search(r"dublin|cork|galway|limerick", loc, re.I):
        return False
    return bool(re.search(LOC[cc], loc, re.I) or re.search(CODES[cc], loc))


# ---------------- extra fetchers (on top of ats.py) ----------------
def workday(co, host, tenant, site, search):
    out = _workday(co, host, tenant, site, search, maxn=1000)
    if "myworkdaysite" in host:  # JET-style host: fix public job URL
        for r in out:
            r["url"] = r["url"].replace(f"/en-US/{site}", f"/en-US/recruiting/{tenant}/{site}")
    return out


def lever_eu(co, tok):
    j = json.loads(get(f"https://api.eu.lever.co/v0/postings/{tok}?mode=json"))
    return [dict(company=co, title=x["text"], location=" / ".join([x.get("categories", {}).get("location", "")] +
                 (x.get("categories", {}).get("allLocations") or [])), url=x["hostedUrl"],
                 posted=dt.datetime.fromtimestamp(x.get("createdAt", 0) / 1000).date().isoformat() if x.get("createdAt") else "",
                 src="lever") for x in j]


def teamtailor(co, host):
    x = get(f"https://{host}/jobs.rss", headers={"Accept": "application/rss+xml"})
    out = []
    for it in x.split("<item>")[1:]:
        g = lambda t: html.unescape((re.search(rf"<{t}>(.*?)</{t}>", it, re.S) or [None, ""])[1].strip())
        locs = re.findall(r"<tt:city>(.*?)</tt:city>.*?<tt:country>(.*?)</tt:country>", it, re.S)
        pub = g("pubDate")
        try:
            pub = dt.datetime.strptime(pub[:16], "%a, %d %b %Y").date().isoformat()
        except ValueError:
            pass
        out.append(dict(company=co, title=g("title"), location=" / ".join(f"{a}, {b}" for a, b in locs) or g("remoteStatus"),
                        url=g("link"), posted=pub, src="teamtailor"))
    return out


def eightfold(co, host, domain, loc):
    out, start = [], 0
    while start < 500:
        j = json.loads(get(f"https://{host}/api/apply/v2/jobs?domain={domain}&start={start}&num=50&location={urllib.parse.quote(loc)}"))
        for p in j.get("positions", []):
            out.append(dict(company=co, title=p["name"], location=p.get("location", ""), url=p.get("canonicalPositionUrl", ""),
                            posted=dt.datetime.fromtimestamp(p["t_create"]).date().isoformat() if p.get("t_create") else "",
                            src="eightfold"))
        start += 50
        if start >= j.get("count", 0):
            break
    return out


def amazon(co, cc3):
    out, off = [], 0
    while off < 1500:
        j = json.loads(get(f"https://www.amazon.jobs/en/search.json?country={cc3}&result_limit=100&offset={off}&sort=recent"))
        for x in j.get("jobs", []):
            out.append(dict(company=co, title=x["title"], location=x.get("normalized_location", x.get("location", "")),
                            url="https://www.amazon.jobs" + x["job_path"], posted=x.get("posted_date", ""), src="amazon"))
        off += 100
        if off >= j.get("hits", 0):
            break
    return out


def capgemini(co, cc):
    out, page = [], 1
    while page < 20:
        j = json.loads(get(f"https://cg-job-search-microservices.azurewebsites.net/api/job-search?page={page}&size=100&country_code={cc}"))
        for x in j.get("data", []):
            out.append(dict(company=co, title=x["title"], location=x.get("location", "") + " Netherlands",
                            url=x.get("apply_job_url", ""), posted=x.get("indexed_at", "")[:10], src="capgemini"))
        if page * 100 >= j.get("count", 0):
            break
        page += 1
    return out


def pandora(co):
    out = []
    for p in (1, 2, 3, 4):
        h = get(f"https://careers.pandoragroup.com/jobs/page/{p}?filter%5Bcategory%5D%5B0%5D=Corporate&filter%5Bcountry%5D%5B0%5D=Denmark",
                headers={"Accept": "text/html"})
        links = sorted(set(re.findall(r'href="(?:https://careers\.pandoragroup\.com)?(/[a-z0-9\-]+/job/[0-9A-F]{16,})"', h)))
        for l in links:
            out.append(dict(company=co, title=l.split("/")[1].replace("-", " ").title(), location="Denmark",
                            url="https://careers.pandoragroup.com" + l, posted="", src="pandora"))
        if not links:
            break
    return out


def sf_csb(co, host, loc):
    """SuccessFactors 'career site builder' sites (jobs.grundfos.com etc.): JSON API behind a CSRF token + session cookie."""
    import http.cookiejar
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    h = op.open(urllib.request.Request(f"https://{host}/search/?q=&locationsearch=", headers={**UA, "Accept": "text/html"}), timeout=40).read().decode("utf-8", "replace")
    tok = re.search(r'CSRF-Token"\s*:\s*"([^"]+)"', h).group(1)
    hdr = {**UA, "Content-Type": "application/json", "X-CSRF-Token": tok, "Accept": "application/json"}
    out, page = [], 0
    while page < 40:
        body = {"locale": "en_GB", "pageNumber": page, "sortBy": "", "keywords": "", "location": loc, "facetFilters": {},
                "brand": "", "skills": [], "categoryId": 0, "alertId": "", "rcmCandidateId": ""}
        j = json.loads(op.open(urllib.request.Request(f"https://{host}/services/recruiting/v1/jobs", data=json.dumps(body).encode(), headers=hdr), timeout=40).read())
        res = j.get("jobSearchResult", [])
        for x in res:
            r = x.get("response", {})
            locs = r.get("jobLocationShort") or r.get("jobLocationCountry") or []
            out.append(dict(company=co, title=html.unescape(r.get("unifiedStandardTitle", "")), location=" / ".join(l.strip() for l in locs) + " " + loc,
                            url=f"https://{host}/job/{r.get('urlTitle','')}/{r.get('id','')}-en_GB/", posted=r.get("unifiedStandardStart", ""), src="sf"))
        page += 1
        if not res or page * 10 >= j.get("totalJobs", 0):
            break
    return out


def sf_tiles(co, base, loc, maxrows=600):
    """SuccessFactors sites with the 'tile' layout (careers.carlsberg.com): parse jobTitle-link anchors."""
    out, start, seen = [], 0, set()
    while start < maxrows:
        h = get(f"{base}/search/?q=&locationsearch={urllib.parse.quote(loc)}&startrow={start}", headers={"Accept": "text/html"})
        links = re.findall(r'class="jobTitle-link[^"]*"[^>]*href="([^"]+)"[^>]*>\s*(.*?)\s*</a>', h, re.S)
        new = list({u: t for u, t in reversed(links) if u not in seen}.items())[::-1]  # each tile repeats its link 3x
        for u, t in new:
            seen.add(u)
            city = urllib.parse.unquote(u.split("/job/")[1].split("-")[0]) if "/job/" in u else ""
            out.append(dict(company=co, title=html.unescape(re.sub(r"<[^>]+>", "", t)).strip(), location=f"{city}, {loc}",
                            url=base + u, posted="", src="sf"))
        if not new:
            break
        start += 10  # pages show 10 jobs (Demant, Carlsberg); overlaps are deduped via seen
    return out


def workable(co, acct):
    j = json.loads(get(f"https://apply.workable.com/api/v1/widget/accounts/{acct}"))
    return [dict(company=co, title=x["title"], location=f"{x.get('city','')}, {x.get('country','')}", url=x.get("url") or x.get("shortlink", ""),
                 posted=x.get("published_on", ""), src="workable") for x in j.get("jobs", [])]


def personio(co, base):
    """Personio boards: XML feed <base>/xml?language=en (base = https://<co>.jobs.personio.de)."""
    t = get(f"{base}/xml?language=en")
    out = []
    for p in re.findall(r"<position>(.*?)</position>", t, re.S):
        g = lambda k: (re.search(rf"<{k}>(.*?)</{k}>", p, re.S) or [None, ""])[1].strip()
        out.append(dict(company=co, title=g("name"), location=g("office"), url=f"{base}/job/{g('id')}",
                        posted=g("createdAt")[:10], src="personio"))
    return out


def heineken(co, opcos=("321", "211", "4600", "1520")):
    """careers.theheinekencompany.com (Drupal): filter by operating company, pager is page=0,0,N."""
    out, seen = [], set()
    for oc in opcos:
        for p in range(30):
            h = get(f"https://careers.theheinekencompany.com/job-listing?operatings_company%5B%5D={oc}&page=0%2C0%2C{p}", headers={"Accept": "text/html"})
            links = re.findall(r'<a href="?(/job/[^"\s>]+)"?[^>]*aria-label="([^"]+)"', h)
            nations = re.findall(r'class="nation">([^<]+)<', h)
            new = 0
            for i, (u, t) in enumerate(links):
                if u in seen:
                    continue
                seen.add(u); new += 1
                out.append(dict(company=co, title=html.unescape(t), location=(nations[i] if i < len(nations) else u.split("/")[3]).strip(),
                                url="https://careers.theheinekencompany.com" + u, posted="", src="heineken"))
            if not new:
                break
    return out


def oracle(co, host, site, maxn=2000):
    """Oracle Recruiting Cloud (Danske Bank, BNY): public REST, no keyword param (an empty keyword returns 0)."""
    out, off = [], 0
    while off < maxn:
        u = (f"https://{host}/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true&expand=requisitionList"
             f"&finder=findReqs;siteNumber={site},limit=200,offset={off},sortBy=POSTING_DATES_DESC")
        it = json.loads(get(u))["items"][0]
        reqs = it.get("requisitionList", [])
        for x in reqs:
            out.append(dict(company=co, title=x["Title"], location=x.get("PrimaryLocation", ""),
                            url=f"https://{host}/hcmUI/CandidateExperience/en/sites/{site}/job/{x['Id']}",
                            posted=x.get("PostedDate", ""), src="oracle"))
        off += len(reqs)
        if not reqs or off >= it.get("TotalJobsCount", 0):
            break
    return out


# ---------------- build tasks ----------------
def tasks_for(row):
    sid, cc, co, prio, src, *a = row
    name = CNAME[cc]
    if src == "greenhouse": return [(greenhouse, co, a[0])]
    if src == "ashby": return [(ashby, co, a[0])]
    if src == "lever": return [(lever, co, a[0])]
    if src == "lever_eu": return [(lever_eu, co, a[0])]
    if src == "recruitee": return [(recruitee, co, a[0])]
    if src == "smartrecruiters": return [(smartrecruiters, co, a[0], CC2[cc])]
    if src == "teamtailor": return [(teamtailor, co, a[0])]
    if src == "workday": return [(workday, co, a[0], a[1], a[2], name)]
    if src == "successfactors": return [(successfactors, co, a[0], name)]
    if src == "phenom": return [(phenom, co, a[0], name)]
    if src == "eightfold": return [(eightfold, co, a[0], a[1], name)]
    if src == "amazon": return [(amazon, co, a[0])]
    if src == "capgemini": return [(capgemini, co, a[0])]
    if src == "booking": return [(booking, co)]
    if src == "pandora": return [(pandora, co)]
    if src == "sf_csb": return [(sf_csb, co, a[0], name)]
    if src == "sf_tiles": return [(sf_tiles, co, a[0], name)]
    if src == "workable": return [(workable, co, a[0])]
    if src == "heineken": return [(heineken, co)]
    if src == "personio": return [(personio, co, a[0])]
    if src == "oracle": return [(oracle, co, a[0], a[1])]
    return []


def norm(s):
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def main():
    by_co = {r[2]: r for r in S}
    tasks = []
    for r in S:
        tasks += tasks_for(r)
    res, errs = run(tasks, 20)
    err_cos = {e[0][1] for e in errs}

    # tracker keys (company, title) if an export exists, see CLAUDE.md
    keys = set()
    kp = next((p for p in (os.path.join(HERE, "keys.json"),) if os.path.exists(p)), None)
    if kp:
        keys = {(norm(a), norm(b)) for a, b, *_ in json.load(open(kp, encoding="utf-8"))}

    seen_p = os.path.join(OUT, "seen.json")
    seen = json.load(open(seen_p, encoding="utf-8")) if os.path.exists(seen_p) else {}
    if seen and "_baseline" not in seen:
        seen["_baseline"] = min(v for v in seen.values())
    seen.setdefault("_baseline", TODAY)
    first_run = seen["_baseline"] == TODAY  # baseline day: nothing counts as new

    counts, matches, dedupe = {}, [], set()
    for j in res:
        row = by_co[j["company"]]
        sid, cc, co, prio = row[:4]
        counts[co] = counts.get(co, 0) + 1
        ok = in_country(cc, j.get("location", ""))
        unverified = ok is None
        if ok is None:  # no location: keep only if the search itself was filtered by country
            ok = j["src"] in ("workday", "successfactors", "smartrecruiters", "pandora", "booking", "capgemini")
        if not ok or not relevant(j.get("title", "")):
            continue
        k = f"{norm(co)}|{norm(j['title'])}|{norm(j.get('location'))[:60]}"
        if k in dedupe:
            continue
        dedupe.add(k)
        tracked = any(norm(j["title"]) == b and (norm(co) in a or a in norm(co)) for a, b in keys) if keys else False
        seen.setdefault(k, TODAY)
        new = seen[k] == TODAY  # first seen today (stable if the scan reruns the same day)
        matches.append(dict(sheet_id=sid, country=cc, company=co, priority=prio, title=j["title"],
                            location=j.get("location", ""), url=j.get("url", ""), posted=j.get("posted", ""),
                            source=j["src"], first_seen=seen[k], new=new and not first_run, tracked=tracked,
                            location_unverified=unverified))
    json.dump(seen, open(seen_p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    # screen today's new roles (fetch description, flag language / 8+ yrs / no sponsorship / clearance)
    from screen import screen
    screen([m for m in matches if m["new"]])

    coverage = {"api_ok": sorted(c for c in counts), "api_error": sorted(err_cos),
                "api_zero": sorted(r[2] for r in S if tasks_for(r) and r[2] not in counts and r[2] not in err_cos),
                "browser": [r[2] for r in S if r[4] == "browser"], "manual": [r[2] for r in S if r[4] == "manual"],
                "skip": [r[2] for r in S if r[4] == "skip"]}
    out = dict(date=TODAY, first_run=first_run, matches=matches, coverage=coverage,
               errors=[[e[0][1], e[1]] for e in errs], postings_scanned=len(res))
    for f in (f"{TODAY}.json", "latest.json"):
        json.dump(out, open(os.path.join(OUT, f), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(OUT, f"{TODAY}.html"), "w", encoding="utf-8").write(report(out))

    new = [m for m in matches if m["new"]]
    good = [m for m in new if not m.get("flags")]
    open(os.path.join(OUT, "summary.txt"), "w", encoding="utf-8").write(
        f"{len(good)} new role(s) worth a look, {len(new) - len(good)} flagged\n"
        + "\n".join(f"{m['company']}: {m['title']}" for m in sorted(good, key=lambda m: (m['priority'], m['company']))[:6]))
    print(f"{TODAY}: scanned {len(res)} postings from {len(counts)} companies; {len(matches)} matching roles, "
          f"{len(new)} new since last run{' (first run: baseline saved)' if first_run else ''}")
    print(f"coverage: {len(counts)} API ok, {len(err_cos)} errors, {len(coverage['api_zero'])} zero, "
          f"{len(coverage['browser'])} browser, {len(coverage['manual'])} manual, {len(coverage['skip'])} skip")
    for m in sorted(new, key=lambda m: (m["country"], m["priority"], m["company"])):
        print("NEW", m["country"], m["priority"], "|", "; ".join(m.get("flags") or []) or "ok", "|", m["company"], "|", m["title"], "|", m["location"][:40], "|", m["url"])
    for e in errs:
        print("ERR", e[0][1], e[1])


def report(o):
    esc = html.escape
    def rows(ms, flags=False):
        return "".join(
            f"<tr><td>{m['country']}</td><td>{m['priority']}</td><td>{esc(m['company'])}</td>"
            f"<td><a href='{esc(m['url'])}' target=_blank>{esc(m['title'])}</a>{' <span class=t>in tracker</span>' if m['tracked'] else ''}</td>"
            f"<td>{esc(m['location'][:60])}{' ?' if m['location_unverified'] else ''}</td><td>{esc(str(m['posted'])[:12])}</td>"
            f"<td>{m['first_seen']}</td>"
            + (f"<td>{esc('; '.join(m.get('flags') or []) or m.get('screen_note') or 'none found')}</td>" if flags else "")
            + "</tr>" for m in sorted(ms, key=lambda m: (m["country"], m["priority"], m["company"], m["title"])))
    head = "<tr><th>Ctry</th><th>Pri</th><th>Company</th><th>Role</th><th>Location</th><th>Posted</th><th>First seen</th></tr>"
    headf = head.replace("</tr>", "<th>Red flags in posting</th></tr>")
    new = [m for m in o["matches"] if m["new"]]
    good = [m for m in new if not m.get("flags")]
    bad = [m for m in new if m.get("flags")]
    cov = o["coverage"]
    lst = lambda xs: esc(", ".join(xs)) or "none"
    return f"""<!doctype html><meta charset=utf-8><title>Job scan {o['date']}</title>
<style>body{{font:14px system-ui,sans-serif;margin:24px;max-width:1200px}}table{{border-collapse:collapse;width:100%}}
td,th{{border-bottom:1px solid #ddd;padding:4px 8px;text-align:left;vertical-align:top}}th{{background:#f4f4f4}}
.t{{font-size:11px;background:#eee;padding:1px 5px;border-radius:3px}}h2{{margin-top:28px}}</style>
<h1>Visa-sponsor job scan, {o['date']}</h1>
<p>{o['postings_scanned']} postings scanned · {len(o['matches'])} matching roles in-country · <b>{len(new)} new since last run</b>
{' (first run: everything saved as baseline)' if o['first_run'] else ''}</p>
<h2>New roles worth a look ({len(good)})</h2><table>{headf}{rows(good, True) or '<tr><td colspan=8>No new roles today.</td></tr>'}</table>
<h2>New but flagged ({len(bad)})</h2><p>Language, 8+ years, no sponsorship or clearance was found in the posting text. Auto-detected: open the link if a flag looks wrong.</p>
<table>{headf}{rows(bad, True) or '<tr><td colspan=8>None.</td></tr>'}</table>
<h2>All matching open roles</h2><table>{head}{rows(o['matches'])}</table>
<h2>Coverage</h2>
<p><b>Fetched via API ({len(cov['api_ok'])}):</b> {lst(cov['api_ok'])}</p>
<p><b>API returned nothing ({len(cov['api_zero'])}):</b> {lst(cov['api_zero'])}</p>
<p><b>API error ({len(cov['api_error'])}):</b> {lst(cov['api_error'])}</p>
<p><b>Needs browser check ({len(cov['browser'])}):</b> {lst(cov['browser'])}</p>
<p><b>No feed found yet ({len(cov['manual'])}):</b> {lst(cov['manual'])}</p>
<p><b>Skipped, no sponsorship ({len(cov['skip'])}):</b> {lst(cov['skip'])}</p>"""


if __name__ == "__main__":
    main()
