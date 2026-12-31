"""Visual Coverage Map: classify candidate clips (preview pictures) with CLIP before anything is downloaded.

    <analysis venv python> engine/coverage.py <out_dir> <ids.json>      ids.json = {"Place": ["pexels id", ...]}
Writes <out_dir>/<place>.jpg (sheet with labels) and coverage.json. Labels are guesses from one still: a person must look at
the sheet. Camera movement is measured later by cutshots.py on the video itself."""
import io, json, sys, urllib.request
from collections import Counter
from pathlib import Path
import torch, open_clip
from PIL import Image, ImageDraw

GROUPS = {
 "aerial_wide": "an aerial drone photo of a whole landscape or town with the horizon", "top_down": "a photo taken straight down from a drone",
 "aerial_close": "an aerial drone photo close to rooftops, rock formations or a building", "landscape": "a landscape photo from the ground with mountains, water or sky",
 "street": "a street or alley at eye level in a town", "architecture": "the front of a building, a church, temple or tower seen from the ground",
 "people": "people walking, working or riding", "transport": "boats, hot air balloons or vehicles seen close", "water": "water surface of a lake, river or sea seen close",
 "detail": "a close-up detail of an object, flowers, a window, a roof or stone", "interior": "the inside of a building"}


def main():
    out, ids = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")); out.mkdir(parents=True, exist_ok=True)
    dev = "cuda" if torch.cuda.is_available() else "cpu"; m, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k", device=dev); m.eval(); tok = open_clip.get_tokenizer("ViT-B-32")
    with torch.no_grad(): T = m.encode_text(tok(list(GROUPS.values())).to(dev)); T = T / T.norm(dim=-1, keepdim=True)
    rep = {}
    for place, L in ids.items():
        rows = []; E = []
        for i in L:
            im = None
            for name in ("pictures/preview-0.jpg", f"pexels-photo-{i}.jpeg?w=500", f"free-video-{i}.jpg?w=500"):
                try: im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f"https://images.pexels.com/videos/{i}/{name}", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())).convert("RGB"); break
                except Exception: pass
            if im is None: rows.append([i, None, "no picture", 0, 0]); continue
            with torch.no_grad(): e = m.encode_image(pre(im)[None].to(dev))[0]; e = e / e.norm(); p = (100 * T @ e).softmax(0)
            sim = max((float(e @ x) for x in E), default=0); E.append(e); k = int(p.argmax()); rows.append([i, im, list(GROUPS)[k], round(float(p[k]), 2), round(sim, 2)])
        rows.sort(key=lambda r: r[2]); W, H = 300, 188; s = Image.new("RGB", (6 * W, -(-len(rows) // 6) * H), "#111"); d = ImageDraw.Draw(s)
        for n, (i, im, g, c, sim) in enumerate(rows):
            x, y = n % 6 * W, n // 6 * H
            if im: im.thumbnail((W - 4, H - 18)); s.paste(im, (x, y + 15))
            d.text((x + 2, y + 2), f"{i} {g} {c}{' DUP' if sim > .95 else ''}", fill="#ffdd55")
        s.save(out / f"{place}.jpg", quality=84)
        rep[place] = {"clips": len(rows), "near_duplicates": sum(r[4] > .95 for r in rows), "groups": dict(Counter(r[2] for r in rows)), "items": [[r[0], *r[2:]] for r in rows]}; print(place, rep[place]["clips"], "dup", rep[place]["near_duplicates"], rep[place]["groups"], flush=True)
    (out / "coverage.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


if __name__ == "__main__": main()
