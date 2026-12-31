"""Download the clips of an approved storyboard (Pexels, Coverr) at the best size the site serves, with the licence evidence.
    python engine/fetch_stock.py <project>      -> 02_FOOTAGE/source/<id>.mp4, assets.json"""
import json, re, subprocess, sys, time
from datetime import date
from pathlib import Path
import pipeline
SIZES = {False: ("3840_2160", "4096_2160"), True: ("2160_3840",)}


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate:format=duration", "-of", "json", str(f)], capture_output=True, text=True); j = json.loads(r.stdout or "{}")
    return (j["streams"][0]["width"], j["streams"][0]["height"], j["streams"][0]["avg_frame_rate"], round(float(j["format"]["duration"]), 2)) if j.get("streams") else None


def main():
    P = Path(sys.argv[1]).resolve(); pipeline.require_approval(P); F = P / "02_FOOTAGE"; J = lambda f: json.loads(f.read_text(encoding="utf-8")); (F / "source").mkdir(exist_ok=True)
    R, D = J(F / "rights.json"), {x["id"]: x for x in J(F / "candidates.json")}; ids = list(dict.fromkeys(i for n in ("chain", "spare") for v in J(P / "03_STORY" / f"{n}.json").values() for i in v)); db = F / "assets.json"; have = J(db) if db.exists() else {}
    for i in ids:
        out = F / "source" / f"{i}.mp4"; listed = D[i]["files"][-1]; todo = []
        if "pexels" in listed and re.search(r"_\d+_\d+_\d+fps", listed) and re.search(r"2560|2732|4096|3840", listed): base, _, fps = re.match(r"(.*?)[-_](?:uhd_)?(\d+_\d+)_(\d+fps)\.mp4$", listed).groups(); mid = "-uhd_" if "-uhd_" in listed else "_"; base = base.removesuffix("-uhd"); todo = [f"{base}{mid}{s}_{fps}.mp4" for s in SIZES[bool(D[i].get("portrait"))]]
        for u in [*todo, listed]:
            if out.exists() and probe(out): break
            r = subprocess.run(["curl", "-sfL", "--retry", "3", "-A", "Mozilla/5.0", "-o", str(out), u]); time.sleep(.4)
            if r.returncode or not probe(out): out.unlink(missing_ok=True)
            else: have[i] = {"file": f"source/{i}.mp4", "download_url": u, "downloaded": str(date.today()), **R[i]}
        q = probe(out) if out.exists() else None; print(i, q or "MISSING", round(out.stat().st_size / 1e6) if q else "", flush=True)
        if q and i in have: have[i]["measured"] = q
        db.write_text(json.dumps(have, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); main()
