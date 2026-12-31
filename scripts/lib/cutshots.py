"""Shot cutter: licensed source videos -> short, varied, classified shots -> an ordered "high to close" sequence.

Owner rules (2026-12-22):
  * a shot is at most 4.9 s;
  * two shots from one source are never consecutive pieces: at least GAP seconds lie between them;
  * the order descends like a story: top-down / high wide -> flying across -> coming down -> medium -> close;
  * neighbouring shots come from different sources, and near-identical pictures are dropped.

Run with the analysis venv (torch + open_clip + cv2):
    python cutshots.py <project_dir> [--count 12] [--render]
Reads  <project>/02_FOOTAGE/assets.json   [{source_id, file, source_reference, licence, owner, rights, location}]
Writes <project>/02_FOOTAGE/shots.json, sequence.json, shots_sheet.jpg, sequence_sheet.jpg and, with --render,
       clips/*.mp4 plus 04_EDIT/sequence_preview.mp4 (silent).

Labels are machine guesses: CLIP for angle/subject, optical flow for movement. The sheets exist so a person
can check them. `needs_review` marks weak guesses.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

SHOT = 4.9          # s, owner maximum
GAP = 6.0           # s of unused material between two shots of one source
EDGE = 0.4          # s kept away from every cut in the source
FPS = 4             # analysis frames per second
AW, AH = 480, 270
MAX_SIM = 0.93      # CLIP cosine above which two shots count as the same picture

# camera angle -> (rung on the ladder, CLIP prompts). Rung 0 is highest/widest, 5 is closest.
ANGLES = {
    "top_down": (0, ["a top-down aerial photo looking straight down at rooftops and streets", "a nadir drone view from directly above"]),
    "aerial_wide": (0, ["a high altitude aerial wide view of a whole city with the horizon", "a drone view of a city skyline and horizon"]),
    "oblique": (1, ["an oblique aerial drone photo of a building and its surroundings from above", "a drone photo looking down at an angle at a plaza"]),
    "aerial_medium": (3, ["a drone photo of a church tower at eye level with the city and sky behind it", "a tower or dome filling the frame above a city"]),
    "facade_medium": (3, ["a medium shot of the front facade of a building", "a photo of a building entrance filling the frame"]),
    "ground_level": (3, ["a street level photo with people walking", "an eye level photo of a street with cars"]),
    "low_angle": (4, ["a low angle photo looking up at a tall building from the ground"]),
    "close_up": (5, ["a close-up of carved stone ornament", "a close-up detail of architecture, statues and tiles", "a close-up of a church dome"]),
}
SUBJECTS = {
    "city": "a city seen from far away", "street": "a street with cars", "building": "a building", "architecture": "ornate architecture detail",
    "people": "people", "transport": "vehicles or trains", "landscape": "a natural landscape", "terrain": "hills, desert or mountains",
    "landmark": "a church or famous monument", "historical_object": "an old statue or historical object",
}
LADDER = [0, 1, 2, 3, 4, 5]      # rung 2 = any aerial shot in which the camera is moving in


def probe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,avg_frame_rate:format=duration,bit_rate", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    s, f = j["streams"][0], j["format"]
    n, d = map(int, s["avg_frame_rate"].split("/"))
    return {"w": s["width"], "h": s["height"], "fps": n / d if d else 0.0, "dur": float(f["duration"]), "bitrate": int(f.get("bit_rate", 0))}


def read_frames(path: Path) -> np.ndarray:
    vf = f"fps={FPS},scale={AW}:{AH}:force_original_aspect_ratio=increase,crop={AW}:{AH}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, AH, AW, 3)


def native_frame(path: Path, t: float) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)


def find_cuts(fr: np.ndarray) -> list[float]:
    """hard cuts in the source: histogram jump and pixel jump together"""
    small = fr[:, ::6, ::6].astype(np.int16)
    cuts = []
    for i in range(1, len(fr)):
        px = np.abs(small[i] - small[i - 1]).mean()
        h = [np.histogram(small[j], 32, (0, 256))[0] / small[j].size for j in (i - 1, i)]
        if (px > 28 and np.abs(h[0] - h[1]).sum() > 0.25) or px > 55:
            cuts.append(i / FPS)
    return cuts


def camera_motion(fr: np.ndarray) -> dict:
    """similarity transform between neighbouring samples -> pan, tilt, zoom per second and shake"""
    g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in fr]
    dx, dy, sc, rot = [], [], [], []
    for a, b in zip(g, g[1:]):
        p = cv2.goodFeaturesToTrack(a, 200, 0.01, 8)
        if p is None or len(p) < 12:
            continue
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(31, 31), maxLevel=4)
        ok = st.ravel() == 1
        if ok.sum() < 12:
            continue
        c = np.array([AW / 2, AH / 2], np.float32)
        m, _ = cv2.estimateAffinePartial2D(p[ok].reshape(-1, 2) - c, q[ok].reshape(-1, 2) - c)
        if m is None:
            continue
        dx.append(m[0, 2]); dy.append(m[1, 2]); sc.append(np.hypot(m[0, 0], m[1, 0])); rot.append(np.degrees(np.arctan2(m[1, 0], m[0, 0])))
    if len(dx) < 4:
        return {"label": "unknown", "pan": 0.0, "tilt": 0.0, "zoom": 0.0, "rot": 0.0, "shake": 0.0}
    pan, tilt = np.median(dx) / AW * FPS * 100, np.median(dy) / AH * FPS * 100      # % of frame per second
    zoom, ro = (np.median(sc) - 1) * FPS * 100, float(np.median(rot) * FPS)
    shake = float((np.std(np.diff(dx)) + np.std(np.diff(dy))) / 2)
    size = {"rotate": abs(ro) * 0.8, "zoom": abs(zoom) * 1.6, "pan": abs(pan), "tilt": abs(tilt)}
    top = max(size, key=size.get)
    if size[top] < 1.0:
        label = "static"
    elif top == "zoom":
        label = "forward" if zoom > 0 else "backward"
    elif top == "pan":
        label = "pan_right" if pan < 0 else "pan_left"
    elif top == "tilt":
        label = "ascending_or_tilt_up" if tilt > 0 else "descending_or_tilt_down"
    else:
        label = "rotate"
    return {"label": label, "pan": round(float(pan), 2), "tilt": round(float(tilt), 2), "zoom": round(float(zoom), 2),
            "rot": round(ro, 2), "shake": round(shake, 2)}


def picture_quality(img: np.ndarray) -> dict:
    """measured on a native-size frame, not on metadata"""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    h, w = g.shape
    half = cv2.resize(cv2.resize(g, (w // 2, h // 2), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_CUBIC)
    detail = float(np.abs(g - half).mean())          # what is lost at half size: near 0 = upscaled or soft
    return {"detail_at_native": round(detail, 2), "luma": round(float(g.mean()), 1),
            "clipped": round(float(((g < 4) | (g > 251)).mean()), 3), "true_detail": detail > 1.2}


class Clip:
    def __init__(self):
        import open_clip
        import torch
        self.t = torch
        self.dev = "cuda" if torch.cuda.is_available() else "cpu"
        self.m, _, self.pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k", device=self.dev)
        self.m.eval()
        tok = open_clip.get_tokenizer("ViT-B-32")
        self.angle_names = list(ANGLES)
        self.angle = self.t.stack([self._text(tok, ANGLES[a][1]) for a in ANGLES])
        self.subject = self.t.stack([self._text(tok, [s]) for s in SUBJECTS.values()])

    def _text(self, tok, lines):
        with self.t.no_grad():
            e = self.m.encode_text(tok(lines).to(self.dev))
            e = (e / e.norm(dim=-1, keepdim=True)).mean(0)
            return e / e.norm()

    def look(self, frames: list[np.ndarray]):
        with self.t.no_grad():
            x = self.t.stack([self.pre(Image.fromarray(f)) for f in frames]).to(self.dev)
            e = self.m.encode_image(x)
            e = (e / e.norm(dim=-1, keepdim=True)).mean(0)
            e = e / e.norm()
            pa = (100 * self.angle @ e).softmax(0).cpu().numpy()
            ps = (100 * self.subject @ e).softmax(0).cpu().numpy()
        return e.cpu().numpy(), pa, ps


def has_sky(f: np.ndarray) -> bool:
    """a smooth, bright or blue band along the top edge: such a frame cannot be a straight-down view"""
    top = f[: AH // 12].astype(np.float32)
    smooth = np.abs(np.diff(top.mean(2), axis=1)).mean() < 3.0
    r, _, b = top.reshape(-1, 3).mean(0)
    return bool(smooth and (b > r + 6 or top.mean() > 150))


def rung(shot: dict) -> int:
    r = ANGLES[shot["camera_angle"]][0]
    return 2 if r <= 1 and shot["camera_movement"] in ("forward", "descending_or_tilt_down") else r


def extract(asset: dict, base: Path, clip: Clip) -> list[dict]:
    path = base / asset["file"]
    info, fr = probe(path), read_frames(path)
    bounds = [0.0, *find_cuts(fr), len(fr) / FPS]
    out = []
    for a, b in zip(bounds, bounds[1:]):
        t = a + EDGE
        while t + SHOT <= b - EDGE:
            seg = fr[int(t * FPS): int((t + SHOT) * FPS)]
            emb, pa, ps = clip.look([seg[1], seg[len(seg) // 2], seg[-2]])
            mv, q = camera_motion(seg), picture_quality(native_frame(path, t + SHOT / 2))
            if has_sky(seg[len(seg) // 2]):
                pa[clip.angle_names.index("top_down")] = 0
                pa = pa / max(pa.sum(), 1e-6)
            i, j = int(pa.argmax()), int(ps.argmax())
            score = 10 * (0.35 * min(1, q["detail_at_native"] / 4) + 0.25 * (45 < q["luma"] < 190) + 0.2 * (q["clipped"] < 0.08)
                          + 0.2 * max(0, 1 - mv["shake"] / 4))
            out.append({"source_id": asset["source_id"], "shot_id": f"{asset['source_id'].replace(':', '_')}_{t:07.2f}",
                        "start_time": round(t, 2), "end_time": round(t + SHOT, 2), "duration": SHOT, "resolution": f"{info['w']}x{info['h']}",
                        "fps": round(info["fps"], 2), "camera_angle": clip.angle_names[i], "angle_confidence": round(float(pa[i]), 2),
                        "camera_movement": mv["label"], "motion": mv, "visual_subject": list(SUBJECTS)[j],
                        "location_match": asset.get("location", "unconfirmed"), "visual_quality_score": round(score, 1), "quality": q,
                        "duplicate_similarity": None, "source_reference": asset["source_reference"], "licence": asset["licence"],
                        "owner": asset["owner"], "usage_status": asset.get("rights", "unverified"), "file": asset["file"],
                        "needs_review": bool(pa[i] < 0.45), "_e": emb, "_f": seg[len(seg) // 2]})
            t += SHOT + GAP
    return out


def dedupe(shots: list[dict]) -> list[dict]:
    keep = []
    for s in sorted(shots, key=lambda s: -s["visual_quality_score"]):
        sim = max((float(s["_e"] @ k["_e"]) for k in keep), default=0.0)
        s["duplicate_similarity"] = round(sim, 3)
        if sim < MAX_SIM and s["quality"]["luma"] > 18:
            keep.append(s)
    return keep


def sequence(shots: list[dict], count: int) -> list[dict]:
    """walk down the ladder, start again at the top; a rung with nothing suitable is skipped, never padded"""
    left, seq, step, misses = list(shots), [], 0, 0
    while left and len(seq) < count and misses < len(LADDER):
        want = LADDER[step % len(LADDER)]
        step += 1
        prev = seq[-1] if seq else None
        pool = [s for s in left if rung(s) == want and (not prev or (
            s["source_id"] != prev["source_id"] and float(s["_e"] @ prev["_e"]) < 0.90
            and not (s["camera_angle"] == prev["camera_angle"] and s["camera_movement"] == prev["camera_movement"])))]
        if not pool:
            misses += 1
            continue
        misses = 0
        used = [p["source_id"] for p in seq]
        best = max(pool, key=lambda s: s["visual_quality_score"] - 1.5 * used.count(s["source_id"]) + s["angle_confidence"])
        left.remove(best)
        seq.append(best)
    return seq


def sheet(shots: list[dict], out: Path):
    cols, w, h = 5, 384, 216
    im = Image.new("RGB", (cols * w, max(1, -(-len(shots) // cols)) * (h + 34)), "#111")
    d = ImageDraw.Draw(im)
    for i, s in enumerate(shots):
        x, y = i % cols * w, i // cols * (h + 34)
        im.paste(Image.fromarray(s["_f"]).resize((w, h)), (x, y))
        d.text((x + 4, y + h + 2), f"{i + 1}. {s['camera_angle']} {s['angle_confidence']} | {s['camera_movement']} | {s['visual_subject']}", fill="white")
        d.text((x + 4, y + h + 17), f"{s['source_id']} @{s['start_time']}s q{s['visual_quality_score']}{' REVIEW' if s['needs_review'] else ''}", fill="#ffcc55")
    im.save(out, quality=88)


def render(seq: list[dict], foot: Path, edit: Path):
    clips = foot / "clips"
    clips.mkdir(exist_ok=True)
    edit.mkdir(parents=True, exist_ok=True)
    names = []
    for i, s in enumerate(seq, 1):
        out = clips / f"{i:02d}_{s['shot_id']}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(s["start_time"]), "-t", str(SHOT), "-i", str(foot / s["file"]), "-an", "-vf",
                        "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30,setsar=1,format=yuv420p",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", str(out)], check=True)
        names.append(out)
    lst = clips / "list.txt"
    lst.write_text("".join(f"file '{n.name}'\n" for n in names), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart",
                    str(edit / "sequence_preview.mp4")], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=Path)
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--render", action="store_true")
    a = ap.parse_args()
    import pipeline
    pipeline.require_approval(a.project)
    foot = a.project / "02_FOOTAGE"
    assets = json.loads((foot / "assets.json").read_text(encoding="utf-8"))
    clip, every = Clip(), []
    for x in assets:
        got = extract(x, foot, clip)
        print(f"{x['source_id']}: {len(got)} candidate shots", flush=True)
        every += got
    kept = dedupe(every)
    seq = sequence(kept, a.count)
    clean = lambda L: [{k: v for k, v in s.items() if not k.startswith("_")} for s in L]
    (foot / "shots.json").write_text(json.dumps(clean(kept), indent=1, ensure_ascii=False), encoding="utf-8")
    (foot / "sequence.json").write_text(json.dumps(clean(seq), indent=1, ensure_ascii=False), encoding="utf-8")
    sheet(kept, foot / "shots_sheet.jpg")
    sheet(seq, foot / "sequence_sheet.jpg")
    missing = sorted(set(LADDER) - {rung(s) for s in kept})
    print(f"{len(every)} candidates, {len(kept)} after de-duplication, {len(seq)} in sequence (asked {a.count})")
    if missing:
        print("MISSING rungs (find more footage):", missing, "| 0 high, 1 oblique, 2 moving in, 3 medium/street, 4 low angle, 5 close-up")
    if a.render:
        render(seq, foot, a.project / "04_EDIT")


if __name__ == "__main__":
    main()
