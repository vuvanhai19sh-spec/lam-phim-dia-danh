"""Save YouTube's public preview storyboards (small stills, one per 2-10 s) for the reference videos already
listed in raw/meta, and tile them with timestamps for study. The videos themselves are not downloaded."""
import io, json, sys, time, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parents[1] / "channels" / "raw"
for f in sorted((R / "meta").glob("*.info.json")):
    d = json.loads(f.read_text(encoding="utf-8")); out = R / "sb" / f"{d['id']}_0.jpg"
    if out.exists(): continue
    sb = [x for x in d["formats"] if x.get("format_note") == "storyboard"]
    x = max(sb, key=lambda s: s["width"]); W, H = x["width"], x["height"]; cells = []; t = 0.0
    limit = 300 if d["duration"] > 900 else d["duration"]      # long episodes: study the first 5 minutes
    for fr in x["fragments"]:
        if t >= limit: break
        im = Image.open(io.BytesIO(urllib.request.urlopen(fr["url"], timeout=30).read())).convert("RGB")
        n = x["rows"] * x["columns"]
        for k in range(n):
            a, b = (k % x["columns"]) * W, (k // x["columns"]) * H
            tt = t + k / x["fps"]
            if a + W <= im.width and b + H <= im.height and tt < limit: cells.append((tt, im.crop((a, b, a + W, b + H)).resize((240, 135))))
        t += n / x["fps"]; time.sleep(0.4)
    for s in range(0, len(cells), 64):
        part = cells[s:s + 64]; sheet = Image.new("RGB", (8 * 240, ((len(part) + 7) // 8) * 135)); dr = ImageDraw.Draw(sheet)
        for i, (tt, im) in enumerate(part):
            sheet.paste(im, (i % 8 * 240, i // 8 * 135)); dr.rectangle((i % 8 * 240, i // 8 * 135, i % 8 * 240 + 40, i // 8 * 135 + 12), fill="black")
            dr.text((i % 8 * 240 + 2, i // 8 * 135), f"{int(tt // 60)}:{tt % 60:04.1f}", fill="yellow")
        sheet.save(R / "sb" / f"{d['id']}_{s // 64}.jpg", quality=82)
    print(d["id"], len(cells), flush=True)
