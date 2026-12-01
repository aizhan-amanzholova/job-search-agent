"""Build tailored CVs for the apply queue without touching the main jobs.json.

  python build_cvs.py tailor.json out_dir
tailor.json: [{"file_tag", "city", "country", "headline", "summary", "job1": [keys], "job2": [keys], "job3": [keys], "skills"}]
Bullet keys come from cv/bullets.py (JOB1 / JOB2 / JOB3); a value that is not a key is used as a custom bullet.
"""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cv"))
from cv_builder import write_docx, FILE_PREFIX
from bullets import JOB1, JOB2, JOB3, TOOLS

for t in json.load(open(sys.argv[1], encoding="utf-8")):
    job = dict(file_tag=t["file_tag"], city=t["city"], country=t["country"], headline=t["headline"], summary=t["summary"],
               bullets=dict(job1=[JOB1.get(k, k) for k in t["job1"]], job2=[JOB2.get(k, k) for k in t["job2"]],
                            job3=[JOB3.get(k, k) for k in t["job3"]]),
               skills=t["skills"], tools=t.get("tools", TOOLS))
    os.makedirs(sys.argv[2], exist_ok=True)
    p = os.path.join(sys.argv[2], f"CV_{FILE_PREFIX}_{t['file_tag']}.docx")
    write_docx(job, p)
    print(os.path.basename(p), os.path.getsize(p))
