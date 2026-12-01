# Job Search Agent

An automated job-search pipeline I built for my own move to the Netherlands, Denmark, Sweden or Ireland as a non-EU project manager who needs visa sponsorship.

Every morning it reads the live job boards of **209 companies**, keeps only the roles that fit, screens out the ones that would be dead ends for me (local language required, 8+ years, no sponsorship), and builds an application pack for the best matches: a tailored one-page CV, a cover letter and the answers to the form. I review the shortlist and say which ones to send. Nothing is submitted without my yes.

Built with Python (standard library only), PowerShell, Windows Task Scheduler and Claude Code as the agent that does the judgement calls and fills the forms.

## Why I built it

Job boards show stale or already-filled postings, and most relevant employers for my profile only post on their own careers sites. Checking 200 sites by hand every day is not realistic, and applying with one generic CV gets no answers. So I treated my job search as a project: define the target market, automate the repetitive parts, keep a human decision at every point that matters.

## How it works

```mermaid
flowchart LR
    A[Company list<br/>209 visa sponsors<br/>+ 100 startups] --> B[Daily scan 07:30<br/>Task Scheduler]
    B --> C[20+ ATS fetchers<br/>Workday, Greenhouse,<br/>Ashby, SuccessFactors...]
    C --> D[Filter<br/>country + target titles]
    D --> E[Screen each posting<br/>language, years,<br/>sponsorship, clearance]
    E --> F[Daily report<br/>+ Windows notification]
    F --> G[Apply queue<br/>score & shortlist 8]
    G --> H[Tailored CV + letter<br/>+ form answers]
    H --> I{My review}
    I -- yes --> J[Agent fills the form<br/>and submits]
    I -- no --> K[Skipped with reason]
    J --> L[Tracker<br/>follow-up in 7 days]
```

| Stage | What it does | Code |
|---|---|---|
| Scan | Calls each company's own ATS API, 20 in parallel, about 11,000 postings per run | [`scan/daily_all.py`](scan/daily_all.py), [`scan/ats.py`](scan/ats.py), [`scan/daily_sources.py`](scan/daily_sources.py) |
| Diff | Remembers when each role was first seen, so a role is "new" only once and reruns are safe | `seen.json` logic in `daily_all.py` |
| Screen | Downloads each new posting and flags: written in Dutch/Danish/Swedish, local language required, 8+ years, no sponsorship, security clearance | [`scan/screen.py`](scan/screen.py) |
| Report | HTML report split into "worth a look" and "flagged", plus a Windows toast that opens it | `daily_all.py`, [`run_daily.ps1`](run_daily.ps1) |
| Queue | Turns new, unflagged roles into an application queue; pulls Greenhouse form questions from the API | [`apply/queue.py`](apply/queue.py) |
| Tailor | Builds a one-page CV and cover letter per job as raw WordprocessingML (no dependencies), checked to be one page with Word | [`apply/build_cvs.py`](apply/build_cvs.py), [`apply/cover_letter.py`](apply/cover_letter.py), [`cv/`](cv/) |
| Apply | Claude Code follows [`prompts/APPLY_PROMPT.md`](prompts/APPLY_PROMPT.md): scores, shortlists, writes the documents, then fills approved forms in Chrome | [`prompts/`](prompts/) |
| Discover | Finds fast-growing and recently funded startups and probes which ATS they use | [`startups/`](startups/) |

## Results so far

- **209 companies** monitored daily across 4 countries; about 160 through a direct API, the rest flagged for a manual or browser check.
- **About 11,000 postings** scanned per run in a few minutes, narrowed to roughly 270 matching roles and a handful of new ones each day.
- **20+ applicant-tracking systems** reverse-engineered, documented in [`docs/ats-field-notes.md`](docs/ats-field-notes.md).
- From scan to submitted application with a tailored CV and letter: under 10 minutes of my own time per batch.

## Design choices

- **Go to the source.** Every role comes from the employer's own ATS, never from an aggregator, so postings are live and complete.
- **Human in the loop where it matters.** The agent never submits, accepts terms or creates accounts without an explicit yes for that specific job. It stops on CAPTCHAs and logins instead of working around them.
- **No invented facts.** CVs and letters are assembled only from a fixed library of real achievements (`cv/bullets.py`); the agent picks and orders them, it does not write new claims.
- **Fail visibly.** Each report lists which companies could not be checked and why, so coverage gaps are fixed instead of silently ignored.
- **Zero dependencies for the core.** The scanner and document builders use only the Python standard library, so the daily job keeps running without maintenance.

## Lessons from the ATS work

A few things that took real digging (more in the field notes):

- Workday has no public listing page, but `POST /wday/cxs/<tenant>/<site>/jobs` works; a bogus site name returns a specific 404 that confirms the tenant exists.
- Teamtailor's HTML stops at 20 jobs; `/jobs.rss` returns all of them with city and country.
- Some SuccessFactors sites need a CSRF token and session cookie from the search page before the JSON API answers.
- Oracle Recruiting returns nothing with an empty `keyword` parameter, and everything without it.
- Workday rate-limits scripts after a burst; the same request from a browser on the employer's origin goes through.

## Run it yourself

```bash
cd scan
PYTHONIOENCODING=utf-8 python daily_all.py      # writes ../daily/YYYY-MM-DD.html
```

1. Put your target companies and their ATS in `scan/daily_sources.py` and your target titles in `scan/ats.py` (`TITLE_RE`).
2. Replace the sample persona in `cv/cv_builder.py` and `cv/bullets.py` with your own experience.
3. Copy `apply/profile.example.json` to `apply/profile.json` and fill in the TODOs.
4. Schedule `run_daily.ps1` (Windows Task Scheduler) or a cron job for the daily scan.
5. Open Claude Code in the folder and say "run prompts/APPLY_PROMPT.md".

Personal data (profile, generated CVs, reports, application state) is in `.gitignore`.

## About me

I'm a project manager in B2B SaaS. I coordinate a 9-team engineering department for a CTO and co-lead a company-wide AI adoption programme. This project is how I approach work: break a messy goal into a pipeline, automate what is repetitive, measure it, and keep people in charge of the decisions.

[LinkedIn](https://www.linkedin.com/in/aizhan-amanzholova)
