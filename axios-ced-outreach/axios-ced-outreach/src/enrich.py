import re, time, requests
from urllib.parse import urlparse
from .db import conn

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
JUNK = ("sentry", "wixpress", "example.", "domain.com", "yourname", "email.com", ".png", ".jpg", ".webp", ".svg", "godaddy")
PREFER = ("sales", "marketing", "purchase", "info", "contact", "enquiry", "inquiry", "query", "business")
PATHS = ["", "/contact", "/contact-us", "/contactus", "/about", "/about-us"]
UA = {"User-Agent": "Mozilla/5.0 (compatible; AxiosOutreach/1.0)"}

def find_emails(site):
    base = site if site.startswith("http") else "https://" + site
    host = urlparse(base).netloc.replace("www.", "")
    found = set()
    for p in PATHS:
        try:
            html = requests.get(base.rstrip("/") + p, headers=UA, timeout=12).text
        except Exception:
            continue
        for e in EMAIL.findall(html):
            e = e.lower().strip(".")
            if not any(j in e for j in JUNK):
                found.add(e)
    if not found:
        return None
    def score(e):
        s = 0
        if host and e.endswith(host): s += 10
        if e.split("@")[0] in PREFER or any(e.startswith(x) for x in PREFER): s += 5
        return -s
    return sorted(found, key=score)[0]

def run(cfg):
    db = conn()
    rows = db.execute("SELECT id,website FROM leads WHERE status='new' AND email IS NULL").fetchall()
    ok = 0
    for r in rows:
        email = find_emails(r["website"]) if r["website"] else None
        if email:
            db.execute("UPDATE leads SET email=? WHERE id=?", (email, r["id"])); ok += 1
        else:
            db.execute("UPDATE leads SET status='no_email' WHERE id=?", (r["id"],))
        db.commit()
        time.sleep(1)
    print(f"enrich: found email for {ok}/{len(rows)}")
