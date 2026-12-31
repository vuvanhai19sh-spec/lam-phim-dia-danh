"""Watch real motion of clips: pan speed, shake, repeated frames, cuts, sharpness, and a strip of frames.  python motion_check.py out.json strip_prefix id[:start:end] ..."""
import json, subprocess, sys
import cv2, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parent; W, H = 960, 540; Y = {"36340137": .12, "33034871": .28}


def src(i):
    for f in (P / "02_FOOTAGE/review_v3" / f"{i}.mp4", P / "02_FOOTAGE/source" / f"{i}.mp4", P / "02_FOOTAGE/review_v3" / f"{i}.webm"):
        if f.exists(): return f


def read(i, a=0, b=None, size=(W, H), crop=None):
    f = src(i); w, h, fr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout.strip().split(",")[:3]; w, h = int(w), int(h); fps = eval(fr)
    if crop: x, y, c = crop; bw = int(w * c); bh = bw * 9 // 16; vf = f"crop={bw}:{bh}:{min(int(w * x), w - bw)}:{min(int(h * y), h - bh)},"
    elif h > w: bh = w * 9 // 16; vf = f"crop={w}:{bh}:0:{int((h - bh) * Y[i] / .68) if i in Y else (h - bh) // 2},"
    else: bh = min(h, w * 9 // 16); bw = bh * 16 // 9; vf = f"crop={bw}:{bh},"
    p = subprocess.Popen(["ffmpeg", "-v", "error", *(["-ss", str(a)] if a else []), "-i", str(f), *(["-t", str(b - a)] if b else []), "-vf", vf + f"scale={size[0]}:{size[1]}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = size[0] * size[1] * 3
    while len(q := p.stdout.read(n)) == n: yield np.frombuffer(q, np.uint8).reshape(size[1], size[0], 3), fps


def check(i, a=0, b=None, crop=None):
    prev, M, dup, cuts, sharp, keep, k = None, [], 0, [], [], [], 0
    for f, fps in read(i, a, b, crop=crop):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if k % max(1, round(fps / 2)) == 0: keep.append((a + k / fps, cv2.resize(f, (384, 216), interpolation=cv2.INTER_AREA)))
        if prev is not None:
            d = float(cv2.absdiff(g, prev).mean()); dup += d < .02
            p0 = cv2.goodFeaturesToTrack(prev, 300, .01, 12); T = None
            if p0 is not None:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None, winSize=(31, 31), maxLevel=4); ok = st[:, 0] == 1
                if ok.sum() > 12: T, inl = cv2.estimateAffinePartial2D(p0[ok], p1[ok], ransacReprojThreshold=1.5)
            hist = lambda z: cv2.calcHist([z], [0], None, [32], [0, 256]).ravel() / z.size
            if d > 18 and np.abs(hist(g) - hist(prev)).sum() > .35: cuts.append(round(a + k / fps, 2))
            c = T @ np.array([W / 2, H / 2, 1]) - (W / 2, H / 2) if T is not None else (np.nan, np.nan); M.append((*c, np.hypot(*T[:, 0]) if T is not None else np.nan))
        sharp.append(cv2.Laplacian(g, cv2.CV_32F).var()); prev = g; k += 1
    M = np.array(M); ok = ~np.isnan(M[:, 0]); x = np.where(ok, M[:, 0], 0); y = np.where(ok, M[:, 1], 0); n = max(3, int(fps)); ker = np.ones(n) / n; sm = lambda v: np.convolve(np.pad(v, n // 2, mode="edge"), ker, "valid")[: len(v)]
    pos = np.cumsum(np.c_[x, y], 0); res = pos - np.c_[sm(pos[:, 0]), sm(pos[:, 1])]; e = slice(n // 2, -n // 2); shake = float(np.sqrt((res[e] ** 2).sum(1).mean())) / W * 100
    s1 = np.hypot(sm(x), sm(y)) * fps / W * 100
    return {"clip": i, "from": a, "frames": k, "fps": round(fps, 2), "speed_pct_s": [round(float(q), 1) for q in (np.median(s1), s1.max())], "dir_xy": [round(float(x.sum()) / W * 100), round(float(y.sum()) / H * 100)], "zoom": round(float(np.nanprod(M[:, 2])), 2), "shake_pct": round(shake, 3), "repeated": int(dup), "cuts": cuts, "sharp": round(float(np.median(sharp)))}, keep


if __name__ == "__main__":
    out = {}; rows = []
    for z in sys.argv[3:]:
        p = z.split(":"); r, keep = check(p[0], float(p[1]) if len(p) > 1 else 0, float(p[2]) if len(p) > 2 else None); print(r, flush=True); out[z] = r; m = 10; ix = np.linspace(0, len(keep) - 1, m).round().astype(int); row = []
        for j in ix: t, f = keep[j]; f = f.copy(); cv2.putText(f, f"{p[0][:8]} {t:.1f}s", (5, 22), 0, .6, (0, 0, 0), 4); cv2.putText(f, f"{p[0][:8]} {t:.1f}s", (5, 22), 0, .6, (0, 255, 255), 1); row.append(f)
        rows.append(np.vstack([np.hstack(row[:5]), np.hstack(row[5:])]))
    for k in range(0, len(rows), 4): cv2.imwrite(f"{sys.argv[2]}{k // 4}.jpg", np.vstack(rows[k:k + 4]), [1, 86])
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1), encoding="utf-8")
