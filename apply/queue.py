"""Apply queue: turn the daily scan's new roles into an application queue, then render a review page.

  python queue.py build [days]   -> apply/queue/<today>.json  (new, unflagged, untracked roles from the last <days> reports, default 3)
  python queue.py render [date]  -> apply/queue/<date>.html   (review page: fit, CV, letter, answers, status)

Each queue item: id, company, title, country, location, url, apply_url, ats, mode ('browser' = no account needed,
'account' = Workday/SuccessFactors/Oracle etc., you log in and submit), desc, questions (Greenhouse only, from the API),
and the fields Claude fills in later: score, fit, why, cv, cover_letter, answers, status, note.
Item status: pending -> ready (CV + letter + answers done) -> approved (you said yes) -> submitted / filled (fill_only) / skipped.
State across days: apply/state.json {id: status}, so a role is queued once.
"""
import sys, os, re, json, glob, html, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scan"))

QDIR = os.path.join(HERE, "queue")
STATE = os.path.join(HERE, "state.json")
BROWSER_ATS = {"greenhouse", "ashby", "lever", "lever_eu", "recruitee", "teamtailor", "personio", "workable", "smartrecruiters"}
TODAY = dt.date.today().isoformat()


def load(p, default):
    try:
        return json.load(open(p, encoding="utf-8"))
    except FileNotFoundError:
        return default


def save(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(o, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def job_id(m):
    return re.sub(r"[^a-z0-9]+", "-", f"{m['company']}-{m['title']}".lower()).strip("-")[:80]


def apply_url(m):
    u, s = m["url"], m.get("source", "")
    if s == "ashby" and "/application" not in u:
        return u.rstrip("/") + "/application"
    if s in ("lever", "lever_eu") and not u.rstrip("/").endswith("/apply"):
        return u.rstrip("/") + "/apply"
    if s == "teamtailor":
        return u.split("?")[0].rstrip("/") + "/applications/new"
    return u


def gh_questions(m):
    from screen import GH_TOKEN
    from ats import get
    tok = GH_TOKEN.get(m["company"])
    jid = re.search(r"gh_jid=(\d+)|/jobs/(\d+)", m["url"])
    if not (tok and jid):
        return None, None
    j = json.loads(get(f"https://boards-api.greenhouse.io/v1/boards/{tok}/jobs/{jid.group(1) or jid.group(2)}?questions=true"))
    qs = [dict(label=q["label"], required=q.get("required", False),
               type=q["fields"][0]["type"] if q.get("fields") else "",
               options=[v["label"] for f in q.get("fields", []) for v in f.get("values", [])][:30])
          for q in j.get("questions", [])]
    for q in j.get("location_questions", []) or []:
        qs.append(dict(label=q.get("label", ""), required=q.get("required", False), type="location", options=[]))
    return qs, f"https://job-boards.greenhouse.io/{tok}/jobs/{jid.group(1) or jid.group(2)}"


def build(days=3):
    from screen import fetch
    from detail import clean
    state = load(STATE, {})
    qp = os.path.join(QDIR, f"{TODAY}.json")
    queue = load(qp, [])
    have = {q["id"] for q in queue} | set(state)
    urls = {q["url"] for q in queue}
    reports = sorted(glob.glob(os.path.join(ROOT, "daily", "20??-??-??.json")))[-days:]
    added = 0
    for rp in reports:
        for m in load(rp, {}).get("matches", []):
            if not m.get("new") or m.get("flags") or m.get("tracked"):
                continue
            i = job_id(m)
            if i in have or m["url"] in urls:
                continue
            have.add(i); urls.add(m["url"])
            item = dict(id=i, company=m["company"], title=m["title"], country=m["country"], location=m.get("location", ""),
                        url=m["url"], apply_url=apply_url(m), ats=m.get("source", ""),
                        mode="browser" if m.get("source") in BROWSER_ATS else "account",
                        first_seen=m.get("first_seen", ""), desc="", questions=None,
                        score=None, fit="", why="", cv="", cover_letter="", answers={}, status="pending", note="")
            try:
                item["desc"] = clean(fetch(m))[:8000]
            except Exception as e:
                item["note"] = f"could not read posting ({type(e).__name__})"
            if item["ats"] == "greenhouse":
                try:
                    item["questions"], au = gh_questions(m)
                    item["apply_url"] = au or item["apply_url"]
                except Exception as e:
                    item["note"] += f" questions not loaded ({type(e).__name__})"
            queue.append(item)
            state[i] = "queued"
            added += 1
    save(qp, queue)
    save(STATE, state)
    print(f"{added} added, {len(queue)} in queue -> {qp}")
    for q in queue:
        print(f"  [{q['status']:9}] {q['mode']:7} {q['country']} {q['company']} | {q['title']} | {q['apply_url']}")


def set_status(date, item_id, status, note=None):
    """Used by Claude after each step: python queue.py status <date> <id> <status> [note]."""
    qp = os.path.join(QDIR, f"{date}.json")
    queue = load(qp, [])
    for q in queue:
        if q["id"] == item_id:
            q["status"] = status
            if note:
                q["note"] = note
    save(qp, queue)
    state = load(STATE, {})
    state[item_id] = status
    save(STATE, state)


def render(date=TODAY):
    queue = load(os.path.join(QDIR, f"{date}.json"), [])
    e = lambda s: html.escape(str(s or ""))
    def link(p):
        if not p: return "<span class=muted>not built</span>"
        return f'<a href="{e("file:///" + os.path.abspath(os.path.join(HERE, p)).replace(os.sep, "/"))}">{e(os.path.basename(p))}</a>'
    cards = []
    shown = [q for q in queue if q["status"] not in ("pending", "skipped")]
    rest = [q for q in queue if q["status"] in ("pending", "skipped")]
    for n, q in enumerate(shown, 1):
        ans = "".join(f"<tr><td>{e(k)}</td><td>{e(v)}</td></tr>" for k, v in (q.get("answers") or {}).items())
        cards.append(f"""<section class="card {e(q['status'])}">
<div class=top><span class=num>{n}</span><div><h2>{e(q['title'])}</h2>
<div class=meta>{e(q['company'])} · {e(q['location'])} · {e(q['ats'])} · {'no account needed' if q['mode']=='browser' else 'needs an account on their site - you submit'}</div></div>
<span class="badge">{e(q['status'])}</span></div>
<p><b>Fit:</b> {e(q.get('fit') or '-')} {('(' + str(q['score']) + '/100)') if q.get('score') is not None else ''} {e(q.get('why'))}</p>
<p><a href="{e(q['url'])}">Posting</a> · <a href="{e(q['apply_url'])}">Application form</a> · CV: {link(q.get('cv'))} · Letter: {link(q.get('cover_letter'))}</p>
{f'<details><summary>Form answers ({len(q.get("answers") or {})})</summary><table>{ans}</table></details>' if ans else ''}
{f'<p class=note>{e(q["note"])}</p>' if q.get('note') else ''}
</section>""")
    page = f"""<!doctype html><html><head><meta charset=utf-8><title>Apply queue {date}</title>
<meta name=viewport content="width=device-width,initial-scale=1"><style>
:root{{--bg:#f6f7f9;--card:#fff;--ink:#1e2430;--mut:#5c6577;--line:#e3e6eb;--acc:#2e5c88}}
@media (prefers-color-scheme:dark){{:root{{--bg:#15181d;--card:#1e232a;--ink:#e7eaee;--mut:#9aa3b2;--line:#2d333c;--acc:#7fb0e0}}}}
body{{background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,Segoe UI,Arial;margin:0;padding:24px 16px}}
main{{max-width:880px;margin:auto}} h1{{font-size:22px;margin:0 0 4px}} .sub{{color:var(--mut);margin:0 0 20px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:0 0 12px}}
.top{{display:flex;gap:12px;align-items:flex-start}} .top>div{{flex:1}} h2{{font-size:17px;margin:0}}
.num{{font-weight:700;color:var(--acc);font-size:18px;min-width:22px}} .meta,.muted{{color:var(--mut);font-size:13px}}
.badge{{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:2px 9px;white-space:nowrap}}
.submitted .badge{{background:#e2efda;color:#1d5b2a}} .skipped{{opacity:.55}} a{{color:var(--acc)}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin-top:6px}} td{{border-top:1px solid var(--line);padding:4px 6px;vertical-align:top}}
td:first-child{{width:40%;color:var(--mut)}} .note{{color:#b0681a;font-size:13px}}
</style></head><body><main><h1>Apply queue · {date}</h1>
<p class=sub>{len(shown)} prepared · {len(rest)} waiting or skipped. Tell Claude which numbers to apply to, e.g. "apply to 1, 3".</p>{''.join(cards) or '<p>Nothing prepared yet.</p>'}
<details><summary>Waiting / skipped ({len(rest)})</summary><table>{''.join(f"<tr><td>{e(q['status'])}</td><td>{e(q['company'])} · <a href='{e(q['url'])}'>{e(q['title'])}</a> · {e(q['location'])} {('· ' + e(q['note'])) if q.get('note') else ''}</td></tr>" for q in rest)}</table></details></main></body></html>"""
    out = os.path.join(QDIR, f"{date}.html")
    open(out, "w", encoding="utf-8").write(page)
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    elif cmd == "render":
        render(sys.argv[2] if len(sys.argv) > 2 else TODAY)
    elif cmd == "status":
        set_status(*sys.argv[2:6])
