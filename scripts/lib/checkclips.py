"""Clip check before approval: true sharpness, compression, shake, light, season colour and near-duplicate pairs.

    <analysis venv python> engine/checkclips.py <project>/02_FOOTAGE [id ...]      -> clip_check.json (added to, not replaced)
Reads frames over the network from the published file; no clip is saved."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import cutshots as C

UA = ["-user_agent", "Mozilla/5.0"]


def native(u, t):
    r = subprocess.run(["ffmpeg", "-v", "error", *UA, "-ss", f"{t:.2f}", "-i", u, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR) if r else None


def blockiness(g):      # step at 8-pixel borders against the steps beside them; 1.0 = none
    d = np.abs(np.diff(g.astype(np.float32), axis=1)); on = d[:, 7::8].mean(); off = (d[:, 5::8].mean() + d[:, 2::8].mean()) / 2; return float(on / max(off, .05))


def check(x):
    u = x["files"][-1]; p = subprocess.run(["ffprobe", "-v", "error", *UA, "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate:format=duration,bit_rate", "-of", "json", u], capture_output=True, text=True)
    try: j = json.loads(p.stdout); s = j["streams"][0]; dur = float(j["format"]["duration"])
    except Exception: return x["id"], {"error": p.stderr[-80:]}
    n, d = map(int, s["avg_frame_rate"].split("/")); fr = [f for f in (native(u, dur * k) for k in (.2, .5, .8)) if f is not None]
    if not fr: return x["id"], {"error": "no frame"}
    q = [C.picture_quality(f) for f in fr]; small = [cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA) for f in fr]; hsv = np.concatenate([cv2.cvtColor(f, cv2.COLOR_BGR2HSV).reshape(-1, 3) for f in small]).astype(int)
    green = ((hsv[:, 0] > 32) & (hsv[:, 0] < 85) & (hsv[:, 1] > 50) & (hsv[:, 2] > 40)).mean(); white = ((hsv[:, 1] < 28) & (hsv[:, 2] > 205)).mean(); bgr = np.concatenate([f.reshape(-1, 3) for f in small]).mean(0)
    return x["id"], {"published": f"{s['width']}x{s['height']}", "fps": round(n / d, 2), "duration": round(dur, 1), "mbps": round(int(j["format"].get("bit_rate", 0)) / 1e6, 1), "detail": round(float(np.median([a["detail_at_native"] for a in q])), 2),
        "blockiness": round(float(np.median([blockiness(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)) for f in fr])), 2), "luma": round(float(np.mean([a["luma"] for a in q]))), "clipped": round(float(max(a["clipped"] for a in q)), 2), "saturation": round(float(hsv[:, 1].mean())), "warmth": round(float(bgr[2] - bgr[0])), "green_pct": round(100 * float(green)), "white_pct": round(100 * float(white))}


def main():
    F = Path(sys.argv[1]); L = {x["id"]: x for x in json.loads((F / "library.json").read_text(encoding="utf-8"))}; ids = sys.argv[2:]; out = F / "clip_check.json"; R = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    with ThreadPoolExecutor(4) as ex:
        for i, r in ex.map(check, [L[i] for i in ids]): r["shake"] = L[i].get("motion", {}).get("shake"); R[i] = r
    out.write_text(json.dumps(R, indent=1), encoding="utf-8"); print(len(ids), "checked", [i for i in ids if "error" in R[i]])


if __name__ == "__main__": main()
