from ats import *
import html as H, sys
def clean(s):
    s=H.unescape(s or ""); s=re.sub(r"<[^>]+>"," ",s); s=H.unescape(s); return re.sub(r"\s+"," ",s).strip()
def wd(url):
    m=re.match(r"https://([^/]+)/en-US/([^/]+)(/job/.*)",url); host,site,path=m.groups()
    tenant=host.split(".")[0]
    j=json.loads(get(f"https://{host}/wday/cxs/{tenant}/{site}{path}"))
    i=j["jobPostingInfo"]; return f"{i.get('startDate','')} | {i.get('timeType','')} | "+clean(i.get("jobDescription",""))
def gh(url):
    m=re.search(r"(?:boards\.greenhouse\.io|job-boards\.greenhouse\.io)/([^/]+)/jobs/(\d+)",url) or re.search(r"gh_jid=(\d+)",url)
    if len(m.groups())==1: tok,jid="relex",m.group(1)
    else: tok,jid=m.groups()
    j=json.loads(get(f"https://boards-api.greenhouse.io/v1/boards/{tok}/jobs/{jid}"))
    return clean(j.get("content",""))
def ash(url):
    tok=url.split("/")[3]; jid=url.split("/")[4]
    j=json.loads(get(f"https://api.ashbyhq.com/posting-api/job-board/{tok}?includeCompensation=true"))
    for x in j["jobs"]:
        if x["id"]==jid: return clean(x.get("descriptionHtml",""))
def page(url):
    return clean(re.sub(r"(?s)<script.*?</script>|<style.*?</style>","",get(url,headers={"Accept":"text/html"})))
def rec(url):
    tok=url.split("//")[1].split(".")[0]
    for x in json.loads(get(f"https://{tok}.recruitee.com/api/offers/"))["offers"]:
        if x["careers_url"]==url: return clean(x["description"]+" "+x.get("requirements",""))
def get_desc(url):
    if "myworkdayjobs" in url: return wd(url)
    if "greenhouse" in url or "gh_jid" in url: return gh(url)
    if "ashbyhq" in url: return ash(url)
    if "recruitee" in url: return rec(url)
    return page(url)
if __name__=="__main__":
    for u in sys.argv[1:]:
        try: d=get_desc(u)
        except Exception as e: d="ERR "+repr(e)
        print("=====",u,"\n",d[:int(__import__('os').environ.get('N','3500'))],"\n")
