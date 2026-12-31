"""Footage library for one destination: measures every candidate clip before anyone chooses.

    <analysis venv python> engine/library.py <project>/02_FOOTAGE
Reads candidates.json [{"id","provider","creator","title","files":[urls, small first],"page","portrait"}]
Writes library.json (angle, subject, movement, brightness, duplicate, duration) and sheets by group. Clips are sampled over the network; nothing is kept
except three small stills per clip. Angle and subject are CLIP guesses, movement is optical flow: check the sheets."""
import json, subprocess, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np, torch, open_clip
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import cutshots as C
from coverage import GROUPS
G = {**GROUPS, "balloon": "hot air balloons in the sky", "interior": "the inside of a cave, a church with frescoes or a room"}
SPAN = 5


def sample(c):
    crop = "crop=iw:iw*9/16," if c.get("portrait") else ""
    for u in c["files"]:
        p = subprocess.run(["ffprobe", "-v", "error", "-user_agent", "Mozilla/5.0", "-show_entries", "format=duration", "-of", "csv=p=0", u], capture_output=True, text=True)
        try: dur = float(p.stdout.strip())
        except ValueError: continue
        ss = max(0, dur / 2 - SPAN / 2)
        r = subprocess.run(["ffmpeg", "-v", "error", "-user_agent", "Mozilla/5.0", "-ss", f"{ss:.2f}", "-t", str(SPAN), "-i", u, "-vf", f"{crop}fps={C.FPS},scale={C.AW}:{C.AH}:force_original_aspect_ratio=increase,crop={C.AW}:{C.AH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        f = np.frombuffer(r.stdout[: len(r.stdout) // (C.AW * C.AH * 3) * C.AW * C.AH * 3], np.uint8).reshape(-1, C.AH, C.AW, 3)
        if len(f) >= 6: return c, dur, f
    return c, None, None


def main():
    F = Path(sys.argv[1]); cand = json.loads((F / "candidates.json").read_text(encoding="utf-8")); (F / "stills").mkdir(exist_ok=True)
    dev = "cuda" if torch.cuda.is_available() else "cpu"; m, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k", device=dev); m.eval(); tok = open_clip.get_tokenizer("ViT-B-32")
    with torch.no_grad(): T = m.encode_text(tok(list(G.values())).to(dev)); T = T / T.norm(dim=-1, keepdim=True)
    lib, E = [], []
    with ThreadPoolExecutor(4) as ex:
        for c, dur, f in ex.map(sample, cand):
            if f is None: lib.append({**c, "status": "unreadable"}); continue
            pick = [f[0], f[len(f) // 2], f[-1]]
            with torch.no_grad(): e = m.encode_image(torch.stack([pre(Image.fromarray(x)) for x in pick]).to(dev)); e = (e / e.norm(dim=-1, keepdim=True)).mean(0); e = e / e.norm(); p = (100 * T @ e).softmax(0)
            k = int(p.argmax()); sims = [float(e @ x) for x in E]; j = int(np.argmax(sims)) if sims else -1; E.append(e); mv = C.camera_motion(f); y = float(np.dot(f.reshape(-1, 3).mean(0), (.299, .587, .114)))
            Image.fromarray(np.hstack(pick)).resize((720, 135)).save(F / "stills" / f"{c['id']}.jpg", quality=82)
            lib.append({**c, "status": "ok", "duration": round(dur, 1), "group": list(G)[k], "group_confidence": round(float(p[k]), 2), "movement": mv["label"], "motion": mv, "luma": round(y), "nearest": [x for x in lib if x["status"] == "ok"][j]["id"] if j >= 0 else None, "similarity": round(sims[j], 3) if sims else 0})
    (F / "library.json").write_text(json.dumps(lib, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = [x for x in lib if x["status"] == "ok"]; by = defaultdict(list)
    for x in ok: by[x["group"]].append(x)
    flat = [x for g in sorted(by) for x in sorted(by[g], key=lambda x: x["movement"])]
    for part in range(0, len(flat), 36):
        q = flat[part:part + 36]; s = Image.new("RGB", (3 * 724, -(-len(q) // 3) * 152), "#111"); d = ImageDraw.Draw(s)
        for i, x in enumerate(q):
            a, b = i % 3 * 724, i // 3 * 152; s.paste(Image.open(F / "stills" / f"{x['id']}.jpg"), (a, b + 15)); d.text((a + 2, b + 2), f"{x['id']} {x['group']} {x['group_confidence']} | {x['movement']} | {x['duration']}s{' V' if x.get('portrait') else ''}{' ~' + str(x['nearest']) if x['similarity'] > .96 else ''}", fill="#fd5")
        s.save(F / f"library_{part // 36 + 1}.jpg", quality=84)
    print(len(cand), "candidates", len(ok), "measured", dict(Counter(x["group"] for x in ok)), dict(Counter(x["movement"] for x in ok)), "similar pairs", sum(x["similarity"] > .96 for x in ok), "unreadable", [x["id"] for x in lib if x["status"] != "ok"])


if __name__ == "__main__": main()
