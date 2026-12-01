"""Find a public job feed for each startup in startup_lists.py.

Tries ATS slugs (Greenhouse, Ashby, Lever us/eu, Recruitee, Teamtailor, Workable, Personio, SmartRecruiters),
then sniffs the company's careers page for ATS links. Writes ats_found.json:
{company: {"src": ..., "arg": ..., "n": total jobs, "url": careers page}}
"""
import re, json, sys, urllib.request, concurrent.futures as cf
from startup_lists import GROWTH, FUNDED

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36",
     "Accept-Language": "en-US,en"}


def get(u, t=12):
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=t) as r:
        return r.read().decode("utf-8", "replace"), r.url


def slugs(name, dom):
    base = dom.split(".")[0]
    n = re.sub(r"[^a-z0-9]", "", name.lower())
    out = [base, n, re.sub(r"(technologies|therapeutics|health|systems|venturestudio)$", "", n), name.lower().split()[0]]
    return [s for i, s in enumerate(out) if s and s not in out[:i]]


def try_api(src, s):
    try:
        if src == "greenhouse":
            j = json.loads(get(f"https://boards-api.greenhouse.io/v1/boards/{s}/jobs")[0]); return len(j["jobs"]), s
        if src == "ashby":
            j = json.loads(get(f"https://api.ashbyhq.com/posting-api/job-board/{s}")[0]); return len(j["jobs"]), s
        if src in ("lever", "lever_eu"):
            h = "api.lever.co" if src == "lever" else "api.eu.lever.co"
            j = json.loads(get(f"https://{h}/v0/postings/{s}?mode=json")[0]); return len(j), s
        if src == "recruitee":
            j = json.loads(get(f"https://{s}.recruitee.com/api/offers/")[0]); return len(j["offers"]), s
        if src == "teamtailor":
            t, u = get(f"https://{s}.teamtailor.com/jobs.rss")
            if "<rss" not in t: return None
            return t.count("<item>"), f"https://{s}.teamtailor.com"
        if src == "workable":
            j = json.loads(get(f"https://apply.workable.com/api/v1/widget/accounts/{s}")[0]); return len(j["jobs"]), s
        if src == "personio":
            for tld in ("de", "com"):
                try:
                    t, _ = get(f"https://{s}.jobs.personio.{tld}/xml?language=en")
                    if "<workzag-jobs" in t: return t.count("<position>"), f"https://{s}.jobs.personio.{tld}"
                except Exception:
                    pass
            return None
        if src == "smartrecruiters":
            j = json.loads(get(f"https://api.smartrecruiters.com/v1/companies/{s}/postings?limit=1")[0])
            return (j["totalFound"], s) if j.get("totalFound") else None
    except Exception:
        return None


SNIFF = {"greenhouse": r"greenhouse\.io/(?:embed/job_board(?:/js)?\?for=|v1/boards/)?([a-z0-9]+)",
         "ashby": r"jobs\.ashbyhq\.com/([A-Za-z0-9\-\.%]+)", "lever": r"jobs\.lever\.co/([a-z0-9\-]+)",
         "lever_eu": r"jobs\.eu\.lever\.co/([a-z0-9\-]+)", "recruitee": r"([a-z0-9\-]+)\.recruitee\.com",
         "teamtailor": r"([a-z0-9\-]+)\.teamtailor\.com", "workable": r"apply\.workable\.com/([a-z0-9\-]+)",
         "personio": r"([a-z0-9\-]+)\.jobs\.personio\.(?:de|com)", "smartrecruiters": r"(?:jobs|careers)\.smartrecruiters\.com/([A-Za-z0-9]+)",
         "hibob": r"([a-z0-9\-]+)\.careers\.hibob\.com", "homerun": r"([a-z0-9\-]+)\.homerun\.co",
         "jobylon": r"jobylon\.com", "emply": r"([a-z0-9\-]+)\.emply\.(?:com|net)", "breezy": r"([a-z0-9\-]+)\.breezy\.hr",
         "pinpoint": r"([a-z0-9\-]+)\.pinpointhq\.com", "join": r"join\.com/companies/([a-z0-9\-]+)",
         "bamboo": r"([a-z0-9\-]+)\.bamboohr\.com", "workday": r"([a-z0-9\-]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([A-Za-z0-9_\-]+)",
         "rippling": r"ats\.rippling\.com/([a-z0-9\-]+)", "dover": r"app\.dover\.(?:io|com)/[^\"']*?/([a-z0-9\-]+)",
         "notion": r"([a-z0-9\-]+)\.notion\.site", "welcometothejungle": r"welcometothejungle\.com/[a-z]{2}/companies/([a-z0-9\-]+)"}
SKIP = {"greenhouse": {"embed", "js", "jobs", "boards"}, "teamtailor": {"www", "app", "scripts", "assets"},
        "recruitee": {"www", "app", "careers"}}
APIS = ["ashby", "greenhouse", "lever", "lever_eu", "recruitee", "teamtailor", "workable", "personio", "smartrecruiters"]


def probe(row):
    cc, co, city, *_, dom = row
    out = {"src": "", "arg": "", "n": 0, "url": "", "other": ""}
    # 1. careers page sniff (also tells us where the page is)
    pages = [f"https://{dom}/careers", f"https://{dom}/jobs", f"https://www.{dom}/careers", f"https://{dom}/en/careers",
             f"https://{dom}/career", f"https://{dom}/about/careers", f"https://careers.{dom}", f"https://jobs.{dom}", f"https://{dom}"]
    hits = []
    for p in pages:
        try:
            t, u = get(p)
        except Exception:
            continue
        if not out["url"] and p != f"https://{dom}":
            out["url"] = u
        for k, pat in SNIFF.items():
            for m in re.finditer(pat, t):
                g = m.group(1) if m.groups() else ""
                if g in SKIP.get(k, ()): continue
                hits.append((k, g if k != "workday" else "|".join(m.groups())))
        if hits:
            out["url"] = out["url"] or u
            break
    for k, g in hits:
        if k in APIS:
            r = try_api(k, g)
            if r:
                out.update(src=k, n=r[0], arg=r[1]); return co, out
    if hits:
        out["other"] = ", ".join(sorted({f"{k}:{g}" for k, g in hits}))[:150]
    # 2. slug guessing
    for s in slugs(co, dom):
        for k in APIS:
            r = try_api(k, s)
            if r and r[0] > 0:
                out.update(src=k, n=r[0], arg=r[1]); return co, out
    return co, out


if __name__ == "__main__":
    rows = GROWTH + FUNDED
    res = {}
    with cf.ThreadPoolExecutor(16) as ex:
        for co, o in ex.map(probe, rows):
            res[co] = o
            print(f"{co:30} {o['src']:15} {str(o['arg'])[:40]:40} {o['n']:4} {o['other'] or o['url']}", flush=True)
    json.dump(res, open("ats_found.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
