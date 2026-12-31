"""B5/B6 shot classification. Three key frames of a clip go to the local vision model (qwen3-vl:4b); direction and movement come from optical flow.
    python engine/shotclass.py <project> [id ...]        -> 02_FOOTAGE/shot_auto.json
    python engine/shotclass.py <project> --score          compares shot_auto.json with attributes.json (labels made by looking at the clip)
The model's labels are a draft. attributes.json is what the storyboard uses."""
import base64, io, json, sys, urllib.request
from pathlib import Path
from PIL import Image
OPT = {"size": ["Wide", "Medium", "Close-up", "Detail"], "height": ["Aerial high", "Aerial low", "Eye-level", "Ground"], "angle": ["Front", "Side", "Diagonal", "Top-down", "High-angle", "Low-angle"],
       "composition": ["Center", "Left", "Right", "Foreground", "Layered"], "time": ["Dawn", "Day", "Sunset", "Night", "Unknown"], "season": ["Green", "Dry", "Snow", "Unknown"]}
DIRS = {"pan_right": ("L-to-R", "Lateral"), "pan_left": ("R-to-L", "Lateral"), "forward": ("Forward", "Push-in"), "backward": ("Backward", "Pull-back"), "ascending_or_tilt_up": ("Upward", "Rise or tilt"), "descending_or_tilt_down": ("Downward", "Drop or tilt"), "static": ("Static", "Static"), "rotate": ("Orbit", "Orbit or roll")}
ASK = "Three frames of one video shot, left to right in time. Classify the camera work from what you see. Reply with JSON only, one value per key: " + json.dumps(OPT) + ' plus "subject" and "action" (max 6 words each). Wide = whole landscape or town; Medium = one group or object with surroundings; Close-up = one object fills the frame; Detail = texture or small part. If unsure use "Unknown".'


def ask(path):
    im = Image.open(path).convert("RGB").resize((1440, 270)); b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    body = {"model": "qwen3-vl:4b", "stream": False, "think": False, "format": "json", "options": {"temperature": 0}, "messages": [{"role": "user", "content": ASK, "images": [base64.b64encode(b.getvalue()).decode()]}]}
    with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=300) as r: return json.loads(json.loads(r.read())["message"]["content"])


def classify(P, ids):
    F = P / "02_FOOTAGE"; L = {x["id"]: x for x in json.loads((F / "library.json").read_text(encoding="utf-8"))}; out = F / "shot_auto.json"; R = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    for i in ids:
        if i in R: continue
        try: a = ask(F / "stills" / f"{i}.jpg")
        except Exception as e: R[i] = {"error": str(e)[:80]}; continue
        a = {k: (v[0] if isinstance(v, list) and v else v) for k, v in a.items()}
        for k, o in OPT.items():
            if a.get(k) not in o: a[k] = "Unknown"
        a["direction"], a["movement"] = DIRS.get(L[i].get("movement"), ("Unknown", "Unknown")); R[i] = a; out.write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    return R


def score(P):
    F = P / "02_FOOTAGE"; A = json.loads((F / "attributes.json").read_text(encoding="utf-8")); R = json.loads((F / "shot_auto.json").read_text(encoding="utf-8")); ids = [i for i in A if i in R and "error" not in R[i]]; res = {k: round(100 * sum(A[i].get(k) == R[i].get(k) for i in ids) / len(ids)) for k in (*OPT, "direction")}
    (F / "shot_auto_score.json").write_text(json.dumps({"clips": len(ids), "agreement_pct": res}, indent=1), encoding="utf-8"); return len(ids), res


if __name__ == "__main__":
    P = Path(sys.argv[1]); print(score(P) if "--score" in sys.argv else f"{len(classify(P, sys.argv[2:]))} classified")
