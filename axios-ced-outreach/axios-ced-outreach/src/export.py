import csv, datetime as dt
from .db import conn, now

def run(cfg, limit=30):
    db = conn()
    rows = db.execute("SELECT * FROM leads WHERE status='new' AND email IS NOT NULL LIMIT ?", (limit,)).fetchall()
    if not rows:
        print("export: no new leads with emails right now (run 'discover' + 'enrich' again later)")
        return
    c, brief = cfg["company"], cfg["email_brief"].format(
        our_company=cfg["company"]["name"], group=cfg["company"]["group"], phone=cfg["company"]["phone"],
        sender_name=cfg["company"]["sender_name"], catalogue_link=cfg["company"].get("catalogue_link", ""),
        profile_link=cfg["company"].get("profile_link", ""))
    today = dt.date.today().isoformat()
    md = f"# New CED coating leads - {today}\n\n"
    md += "## Instructions for Claude\n"
    md += ("Send one separate cold email (via my connected Gmail) to EACH company in the table below. "
           "Personalise the greeting with the company name. Do not send the same email twice. "
           "No tracking needed. When finished, tell me how many were sent and list any that failed.\n\n")
    md += "## Email brief\n" + brief.strip() + "\n\n## Companies\n\n"
    md += "| # | Company | Email | Phone | Website | Address |\n|---|---|---|---|---|---|\n"
    for i, r in enumerate(rows, 1):
        md += f"| {i} | {r['name']} | {r['email']} | {r['phone'] or ''} | {r['website'] or ''} | {(r['address'] or '').replace('|','/')} |\n"
    open("leads_for_claude.md", "w", encoding="utf-8").write(md)
    with open("leads_for_claude.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["company", "email", "phone", "website", "address"])
        for r in rows:
            w.writerow([r["name"], r["email"], r["phone"], r["website"], r["address"]])
    for r in rows:
        db.execute("UPDATE leads SET status='exported', exported_at=? WHERE id=?", (now(), r["id"]))
    db.commit()
    print(f"export: {len(rows)} leads -> leads_for_claude.md (paste/upload this to Claude)")
