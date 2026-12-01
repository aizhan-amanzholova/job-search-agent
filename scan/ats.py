"""Generic ATS fetchers -> list of dicts {company,title,location,url,posted,src}."""
import json, re, sys, urllib.request, urllib.error, urllib.parse, concurrent.futures as cf

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36",
      "Accept": "application/json", "Accept-Language": "en-US"}


def get(url, data=None, headers=None, timeout=40):
    h = dict(UA)
    if headers:
        h.update(headers)
    if data is not None and not isinstance(data, bytes):
        data = json.dumps(data).encode()
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def greenhouse(co, tok):
    j = json.loads(get(f"https://boards-api.greenhouse.io/v1/boards/{tok}/jobs"))
    return [dict(company=co, title=x["title"], location=x.get("location", {}).get("name", ""), url=x["absolute_url"],
                 posted=x.get("updated_at", "")[:10], src="greenhouse") for x in j["jobs"]]


def ashby(co, tok):
    j = json.loads(get(f"https://api.ashbyhq.com/posting-api/job-board/{tok}"))
    out = []
    for x in j["jobs"]:
        locs = [x.get("location", "")] + [s.get("location", "") for s in x.get("secondaryLocations", []) or []]
        out.append(dict(company=co, title=x["title"], location=" / ".join(l for l in locs if l), url=x["jobUrl"],
                        posted=x.get("publishedAt", "")[:10], src="ashby"))
    return out


def lever(co, tok):
    j = json.loads(get(f"https://api.lever.co/v0/postings/{tok}?mode=json"))
    return [dict(company=co, title=x["text"], location=x.get("categories", {}).get("location", "") + " / " +
                 " / ".join(x.get("categories", {}).get("allLocations", []) or []), url=x["hostedUrl"],
                 posted="", src="lever") for x in j]


def recruitee(co, tok):
    j = json.loads(get(f"https://{tok}.recruitee.com/api/offers/"))
    return [dict(company=co, title=x["title"], location=x.get("location", "") + " " + x.get("country", ""),
                 url=x["careers_url"], posted=x.get("published_at", "")[:10], src="recruitee") for x in j["offers"]]


def smartrecruiters(co, tok, country=None):
    out, off = [], 0
    while True:
        u = f"https://api.smartrecruiters.com/v1/companies/{tok}/postings?limit=100&offset={off}"
        if country:
            u += f"&country={country}"
        j = json.loads(get(u))
        for x in j["content"]:
            l = x.get("location", {})
            out.append(dict(company=co, title=x["name"], location=f"{l.get('city','')}, {l.get('country','')}",
                            url=f"https://jobs.smartrecruiters.com/{tok}/{x['id']}", posted=x.get("releasedDate", "")[:10],
                            src="smartrecruiters"))
        off += 100
        if off >= j.get("totalFound", 0) or off > 1500:
            break
    return out


def teamtailor(co, host):
    # public RSS-ish JSON feed is not standard; parse jobs listing HTML
    html = get(f"https://{host}/jobs", headers={"Accept": "text/html"})
    out = []
    for m in re.finditer(r'href="(https://[^"]+/jobs/\d+[^"]*)"[^>]*>(.*?)</a>', html, re.S):
        t = re.sub(r"<[^>]+>", " ", m.group(2))
        t = re.sub(r"\s+", " ", t).strip()
        if t:
            out.append(dict(company=co, title=t, location="", url=m.group(1), posted="", src="teamtailor"))
    return out


def workday(co, host, tenant, site, search, maxn=2000):
    base = f"https://{host}/wday/cxs/{tenant}/{site}/jobs"
    out, off, total = [], 0, None
    while True:
        j = json.loads(get(base, data={"appliedFacets": {}, "limit": 20, "offset": off, "searchText": search}))
        if total is None:
            total = j.get("total", 0)
        for x in j.get("jobPostings", []):
            out.append(dict(company=co, title=x.get("title", ""), location=x.get("locationsText", ""),
                            url=f"https://{host}/en-US/{site}{x.get('externalPath','')}", posted=x.get("postedOn", ""),
                            src="workday"))
        off += 20
        if off >= total or off >= maxn or not j.get("jobPostings"):
            break
    return out


TITLE_RE = re.compile(r"project|program|programme|pmo|portfolio|coordinator|operations (manager|analyst|lead|specialist)|"
                      r"business operations|planner|planning|business analyst|scrum|delivery manager|delivery lead|"
                      r"commercial analyst|strategy analyst|strategy (&|and) operations|business systems analyst|"
                      r"implementation|transformation|change manager|process analyst|ops analyst|"
                      r"partnerships?|partner manager|events? (manager|lead|coordinator|specialist)|"
                      r"community (manager|lead|specialist)", re.I)
EXCL_RE = re.compile(r"intern\b|internship|werkstudent|working student|trainee|\bdirector\b|\bvp\b|vice president|head of|"
                     r"principal|staff |chief|senior director|engineer\b|developer|scientist|sales executive|account executive", re.I)


def relevant(t):
    return bool(TITLE_RE.search(t)) and not EXCL_RE.search(t)


def run(tasks, workers=12):
    res, errs = [], []
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(fn, *args): (fn.__name__, args[0], args[1:]) for fn, *args in tasks}
        for f in cf.as_completed(futs):
            try:
                res += f.result()
            except Exception as e:
                errs.append((futs[f], repr(e)[:120]))
    return res, errs


def successfactors(co, base, loc, maxrows=600):
    out, start = [], 0
    while start < maxrows:
        html = get(f"{base}/search/?q=&locationsearch={urllib.parse.quote(loc)}&startrow={start}",
                   headers={"Accept": "text/html"})
        rows = re.findall(r'<tr class="data-row">(.*?)</tr>', html, re.S)
        for r in rows:
            m = re.search(r'class="jobTitle-link[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', r, re.S)
            l = re.search(r'class="jobLocation[^"]*">\s*(.*?)\s*</span>', r, re.S)
            d = re.search(r'class="jobDate[^"]*">\s*(.*?)\s*</span>', r, re.S)
            if m:
                out.append(dict(company=co, title=re.sub(r"\s+", " ", m.group(2)).strip(),
                                location=re.sub(r"<[^>]+>|\s+", " ", l.group(1)).strip() if l else "",
                                url=base + m.group(1), posted=d.group(1).strip() if d else "", src="sf"))
        if len(rows) < 25:
            break
        start += 25
    return out


def oracle_hcm(co, host, site, loc):
    u = (f"https://{host}/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true&expand=requisitionList"
         f"&finder=findReqs;siteNumber={site},facetsList=LOCATIONS,limit=200,keyword=%22%22,location={urllib.parse.quote(loc)}")
    j = json.loads(get(u))
    out = []
    for it in j.get("items", []):
        for x in it.get("requisitionList", []):
            out.append(dict(company=co, title=x["Title"], location=x.get("PrimaryLocation", ""),
                            url=f"https://jobs.nokia.com/en/sites/{site}/job/{x['Id']}", posted=x.get("PostedDate", ""),
                            src="oracle"))
    return out


def booking(co="Booking.com"):
    out, page = [], 1
    while page < 15:
        j = json.loads(get(f"https://jobs.booking.com/api/jobs?location=Netherlands&limit=100&page={page}"))
        jobs = j.get("jobs", [])
        for x in jobs:
            d = x.get("data", x)
            out.append(dict(company=co, title=d.get("title", ""), location=d.get("full_location", d.get("city", "")),
                            url=f"https://jobs.booking.com/booking/jobs/{d.get('req_id', d.get('slug',''))}",
                            posted=str(d.get("posted_date", d.get("create_date", "")))[:10], src="booking",
                            desc=d.get("description", "")))
        if len(jobs) < 100:
            break
        page += 1
    return out


def phenom(co, base, kw, frm_max=400):
    out, frm = [], 0
    while frm < frm_max:
        html = get(f"{base}/search-results?keywords={urllib.parse.quote(kw)}&from={frm}&s=1", headers={"Accept": "text/html"})
        m = re.search(r'"eagerLoadRefineSearch":(\{.*?\}),"', html, re.S)
        i = html.find('"eagerLoadRefineSearch"')
        if i < 0:
            break
        # extract jobs array by bracket matching
        k = html.find('"jobs":[', i)
        if k < 0:
            break
        k += len('"jobs":')
        depth, e = 0, k
        for e in range(k, len(html)):
            c = html[e]
            if c == '[':
                depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0:
                    break
        jobs = json.loads(html[k:e + 1])
        for x in jobs:
            out.append(dict(company=co, title=x.get("title", ""), location=x.get("location", "") + " " + str(x.get("multi_location", "")),
                            url=x.get("applyUrl", ""), posted=str(x.get("postedDate", ""))[:10], src="phenom",
                            jobSeqNo=x.get("jobSeqNo", "")))
        if len(jobs) < 10:
            break
        frm += len(jobs)
    return out
