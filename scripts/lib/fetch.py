"""Download chosen Commons files (rights gate must pass) into <project>/02_FOOTAGE and write assets.json with the licence evidence.

    python engine/fetch.py <project_dir> <location> <pageid> [<pageid> ...]
"""
import json
import subprocess
import sys
import time
import urllib.parse
from datetime import date
from pathlib import Path

import discover as d
import pipeline

UA = d.UA["User-Agent"]


def main():
    project, location, ids = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
    pipeline.require_approval(project)
    foot = project / "02_FOOTAGE"
    (foot / "source").mkdir(parents=True, exist_ok=True)
    db = foot / "assets.json"
    have = {a["source_id"]: a for a in json.loads(db.read_text(encoding="utf-8"))} if db.exists() else {}
    q = {"action": "query", "format": "json", "pageids": "|".join(ids), "prop": "videoinfo", "viprop": "url|size|mime|extmetadata"}
    for p in d.get_json(d.COMMONS + "?" + urllib.parse.urlencode(q))["query"]["pages"].values():
        i, m = p["videoinfo"][0], p["videoinfo"][0]["extmetadata"]
        val = lambda k: d.strip(str(m.get(k, {}).get("value", "")))
        c = {"source_id": f"commons:{p['pageid']}", "provider": "commons", "title": p["title"], "licence": val("LicenseShortName"),
             "licence_url": val("LicenseUrl"), "owner": val("Artist"), "source_reference": i["descriptionurl"], "url": i["url"],
             "description": val("ImageDescription"), "location": location, "allowed": d.licence_ok(val("LicenseShortName")), "checked": str(date.today())}
        d.verify_rights([c])
        rev = d.get_json(d.COMMONS + "?" + urllib.parse.urlencode({"action": "query", "format": "json", "pageids": p["pageid"], "prop": "revisions",
                                                                   "rvprop": "ids|timestamp|content", "rvslots": "main"}))["query"]["pages"][str(p["pageid"])]["revisions"][0]
        proof = foot / "rights" / f"{p['pageid']}.txt"
        proof.parent.mkdir(exist_ok=True)
        proof.write_text(f"{i['descriptionurl']}\nrevision {rev['revid']} of {rev['timestamp']}, saved {date.today()}\n\n{rev['slots']['main']['*']}", encoding="utf-8")
        cc_by = c["licence"].lower().startswith("cc by")
        c.update({"rights_holder": c["owner"], "licence_evidence": f"rights/{proof.name}", "commercial_use": c["allowed"],
                  "attribution": f"{c['owner']}, {c['licence']}, {c['source_reference']}" if cc_by else "not required; credited anyway",
                  "download_date": str(date.today()), "used_in": [project.name]})
        if not c["allowed"]:
            q_file = foot / "quarantine.json"
            held = json.loads(q_file.read_text(encoding="utf-8")) if q_file.exists() else []
            held = [h for h in held if h["source_id"] != c["source_id"]] + [c]
            q_file.write_text(json.dumps(held, indent=1, ensure_ascii=False), encoding="utf-8")
            print("QUARANTINE (not downloaded)", c["title"], c["licence"], c.get("rights"))
            continue
        out = foot / "source" / f"{p['pageid']}{Path(urllib.parse.urlparse(i['url']).path).suffix}"
        if not out.exists() or out.stat().st_size != i["size"]:
            time.sleep(6)      # Wikimedia answers 429 when files are requested back to back
            subprocess.run(["curl", "-sSfL", "--retry", "8", "--retry-delay", "45", "--retry-all-errors", "-C", "-", "-A", UA, "-o", str(out), i["url"]], check=True)
        assert out.stat().st_size == i["size"], f"incomplete download: {out}"
        c["file"] = f"source/{out.name}"
        have[c["source_id"]] = c
        db.write_text(json.dumps(list(have.values()), indent=1, ensure_ascii=False), encoding="utf-8")
        print("OK", c["licence"], c["rights"], out.name, f"{out.stat().st_size / 1e6:.0f} MB", c["title"], flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
