"""Screen new postings without Claude: fetch each description and flag deal-breakers.

Flags: local language required (Dutch/Danish/Swedish, or posting written in it), 8+ years,
no visa sponsorship / existing right to work, security clearance. Used by daily_all.py.
"""
import json, re, concurrent.futures as cf
from detail import get_desc, clean
from ats import get
from daily_sources import S

GH_TOKEN = {r[2]: r[5] for r in S if r[4] == "greenhouse"}
LANGS = r"(dutch|danish|swedish|nederlands|dansk|svenska)"
LANG_REQ = re.compile(
    rf"(fluen\w*|native|proficien\w*|excellent|very good|good|strong|business[- ]level|professional|working knowledge|command of|speak\w*|written and spoken)\W+(?:\w+\W+){{0,5}}{LANGS}"
    rf"|{LANGS}\W+(?:\w+\W+){{0,4}}(is (a )?(must|required|mandatory|essential)|required|mandatory|essential|speaking|speaker|fluency)", re.I)
LANG_SOFT = re.compile(r"plus|advantage|nice to have|bonus|beneficial|preferred|desirable|asset|not required|not a requirement", re.I)
NO_VISA = re.compile(
    r"(not|unable to|cannot|can't|do not|does not|won't|will not)\s+(be able to\s+)?(offer|provide|support)?\s*(any\s+)?(visa|work permit|immigration)?\s*sponsor"
    r"|without (the need for |requiring )?(visa |employer )?sponsorship|no (visa )?sponsorship"
    r"|must (already )?(have|hold|possess) (a |the |an )?(valid )?(right|permission|authori[sz]ation|eligibility|work permit) to (live and )?work"
    r"|available for work visa sponsorship:\s*no|eu (citizen|passport)s? only|only (consider|accept) (candidates|applicants) (who|with) (are|already)", re.I)
CLEAR = re.compile(r"security clearance|sc clearance|\bdv clearance\b|security vetting|supo", re.I)
YEARS = re.compile(r"(?<![\d,.])(\d{1,2})(?![\d,])\s*(?:\+|plus)?\s*(?:-|–|to)?\s*(?:\d{1,2}\s*)?\+?\s*years?", re.I)
# function words that make up a large share of Dutch / Danish / Swedish text
LOCAL_WORDS = {
    "Dutch": r"\b(het|een|wij|jij|jouw|ons|onze|voor|met|naar|zijn|bij|ook|niet|werkzaamheden|ervaring)\b",
    "Danish": r"\b(og|ikke|med|til|af|vi|dig|din|har|eller|erfaring|kan|skal|som|hos)\b",
    "Swedish": r"\b(och|inte|med|till|av|vi|dig|din|har|eller|erfarenhet|kan|ska|som|hos)\b",
}


def fetch(m):
    u = m["url"]
    tok = GH_TOKEN.get(m["company"])
    jid = re.search(r"gh_jid=(\d+)|/jobs/(\d+)", u)
    if tok and jid:
        j = json.loads(get(f"https://boards-api.greenhouse.io/v1/boards/{tok}/jobs/{jid.group(1) or jid.group(2)}"))
        return clean(j.get("content", ""))
    return get_desc(u) or ""


def flags_for(text):
    f = []
    words = re.findall(r"[a-zA-ZæøåäöÆØÅÄÖ]+", text.lower())
    if len(words) > 80:
        for lang, pat in LOCAL_WORDS.items():
            if len(re.findall(pat, text.lower())) / len(words) > 0.12:
                f.append(f"posting written in {lang}")
    for m in LANG_REQ.finditer(text):
        ctx = text[max(0, m.start() - 60): m.end() + 80]
        if not LANG_SOFT.search(ctx):
            f.append("requires " + re.search(LANGS, m.group(0), re.I).group(1).capitalize())
            break
    for m in YEARS.finditer(text):
        ctx = text[m.start(): m.end() + 60].lower()
        if int(m.group(1)) >= 8 and "experience" in ctx and int(m.group(1)) < 40:
            f.append(f"{m.group(1)}+ years")
            break
    m = NO_VISA.search(text)
    if m:
        f.append("no visa sponsorship: \"" + m.group(0)[:70] + "\"")
    if CLEAR.search(text):
        f.append("security clearance")
    return f


def screen(matches, workers=10):
    def one(m):
        try:
            t = fetch(m)
        except Exception as e:
            return m, None, f"could not read posting ({type(e).__name__})"
        if len(t) < 200:
            return m, None, "description too short to check"
        return m, flags_for(t), ""
    with cf.ThreadPoolExecutor(workers) as ex:
        for m, f, note in ex.map(one, matches):
            m["flags"] = f if f is not None else []
            m["screened"] = f is not None
            m["screen_note"] = note
    return matches
