import os, requests
from .db import conn, now

URL = "https://places.googleapis.com/v1/places:searchText"
MASK = "places.id,places.displayName,places.websiteUri,places.nationalPhoneNumber,places.formattedAddress,nextPageToken"

def search(text, key, pages=3):
    out, token = [], None
    for _ in range(pages):
        body = {"textQuery": text, "pageSize": 20}
        if token:
            body["pageToken"] = token
        r = requests.post(URL, json=body, timeout=30,
                          headers={"X-Goog-Api-Key": key, "X-Goog-FieldMask": MASK})
        r.raise_for_status()
        d = r.json()
        out += d.get("places", [])
        token = d.get("nextPageToken")
        if not token:
            break
    return out

def run(cfg):
    key = os.environ["GOOGLE_PLACES_API_KEY"]
    s = cfg["search"]
    bad = [w.lower() for w in s["exclude_name_keywords"]]
    areas = [s["city"]] + s.get("extra_cities", [])
    db, added = conn(), 0
    for q in s["queries"]:
        for area in areas:
            for p in search(f"{q} in {area}, Gujarat", key):
                name = p.get("displayName", {}).get("text", "")
                if any(b in name.lower() for b in bad):
                    continue
                cur = db.execute(
                    "INSERT OR IGNORE INTO leads(place_id,name,website,phone,address,query,created) VALUES(?,?,?,?,?,?,?)",
                    (p["id"], name, p.get("websiteUri"), p.get("nationalPhoneNumber"),
                     p.get("formattedAddress"), q, now()))
                added += cur.rowcount
    db.commit()
    print(f"discover: {added} new companies")
