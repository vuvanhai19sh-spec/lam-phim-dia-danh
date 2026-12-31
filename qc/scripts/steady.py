"""Where in a video is the camera calm? Measure every picture once, then look only at pieces that can be used.

    python steady.py scan  <out dir> <videos...>            one .npy per video (camera path, burnt whites, sharpness, cuts)
    python steady.py list  <out dir> <seconds of source>    the calm pieces of every video, best first

Owner, Mont-Saint-Michel v4: "do not take the shaking pieces", "pictures burnt out". The number that counts is measured on the SOURCE as it is:
a stabiliser hides a swaying walk only by bending and smearing the picture."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
CALM, BURNT, SMEAR = .2, 4., .55      # wobble in % of the width; share of the picture without any drawing left in the white; sharpness of the worst moment against the best one
BLOWN = 12.      # the same share for a whole shot of the plan: a small lamp or window may burn, a sky may not
WHITE = 250      # grey value of the source from which nothing is left to see


def path(F):
    """camera movement picture by picture: dx, dy in % of the width, turn in degrees"""
    T = [(0., 0., 0.)]
    for a, b in zip(F, F[1:]):
        p = cv2.goodFeaturesToTrack(a, 220, .01, 7); d = (0., 0., 0.)
        if p is not None and len(p) > 11 and np.ptp(np.percentile(p.reshape(-1, 2), (10, 90), 0), 0).max() > .33 * a.shape[1]:
            q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None); ok = ok.ravel() > 0
            if ok.sum() > 11 and (M := cv2.estimateAffinePartial2D(p[ok], q[ok], ransacReprojThreshold=1.5)[0]) is not None:
                h, w = a.shape; e = (M @ np.array([w / 2, h / 2, 1]) - [w / 2, h / 2]) / w * 100; d = (*e, np.degrees(np.arctan2(M[1, 0], M[0, 0])))
        T.append(d)
    return np.array(T)


def sway(T, fps):
    """how far the camera swings around its own smooth path: % of the width; one degree of roll counts like one percent.
    fps = pictures of T in one second of the FILM: a source played at half speed gives half its own number"""
    k = np.hanning(2 * int(.75 * fps) + 3)[1:-1]; k /= k.sum(); h = len(k) // 2; P = np.cumsum(T, 0)
    if len(P) < h + 2: raise ValueError(f'{len(P)} pictures are too few to measure shaking at {fps:.0f} a second')
    r = np.stack([P[:, i] - np.convolve(np.pad(P[:, i], h, mode="reflect", reflect_type="odd"), k, "valid") for i in range(3)], 1); return round(float(np.sqrt((r ** 2).sum(1).mean())), 3)


def burnt(g): return float((g >= WHITE).mean() * 100)
def smear(v): return round(float(np.percentile(v, 3) / max(np.percentile(v, 90), 1e-6)), 2)
def sharp(g): return float(cv2.Laplacian(g, cv2.CV_32F).std())


def scan(v, out):
    f = out / (Path(v).stem + ".npy")
    if f.exists(): return f
    c = cv2.VideoCapture(str(v)); fps, n = c.get(5), c.get(7); step = max(1, round(fps / 30)); w, h = 480, 270; R = []; old = None
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-hwaccel", "cuda", "-i", str(v), "-an", "-vf", f"select='not(mod(n,{step}))',scale={w}:{h}:force_original_aspect_ratio=increase:flags=area,crop={w}:{h}", "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=-1, bufsize=1 << 22)
    while len(b := p.stdout.read(w * h)) == w * h:
        g = np.frombuffer(b, np.uint8).reshape(h, w); s = cv2.resize(g, (240, 135), interpolation=cv2.INTER_AREA)
        R.append((*(path([old, s])[1] if old is not None else (0, 0, 0)), burnt(g), sharp(g), float(cv2.absdiff(cv2.resize(old, (48, 27), interpolation=3), cv2.resize(s, (48, 27), interpolation=3)).mean()) if old is not None else 0)); old = s
    np.save(f, np.array([(fps / step, 0, 0, 0, 0, 0)] + R, np.float32)); return f


def pieces(A, need):
    """[(second, sway, burnt %, smear, movement %/s)] of the calm pieces, half a second apart"""
    fps = A[0, 0]; A = A[1:]; n = int(need * fps); cut = A[:, 5] > np.maximum(14, 6 * np.median(A[:, 5])); out = []
    for i in range(0, len(A) - n, int(fps / 2)):
        w = A[i:i + n]
        if cut[i + 1:i + n].any(): continue
        T = w[:, :3].copy(); T[0] = 0; s = sway(T, fps); sh = w[:, 4]
        if s <= CALM and w[:, 3].max() <= BURNT and smear(sh) >= SMEAR: out.append((round(i / fps, 1), s, round(float(w[:, 3].max()), 1), smear(sh), round(float(np.abs(T[:, :2]).mean() * fps), 1)))
    return out


if __name__ == "__main__":
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "scan":
        with ThreadPoolExecutor(4) as e:
            for f in e.map(lambda v: scan(v, out), sys.argv[3:]): print(f.name, flush=True)
    else:
        for f in sorted(out.glob("*.npy")):
            q = pieces(np.load(f), float(sys.argv[3])); keep = []
            for x in sorted(q, key=lambda x: x[1]):
                if all(abs(x[0] - y[0]) >= 4.9 for y in keep): keep.append(x)
            print(f.stem, len(q), "|", " ".join(f"{t:g}s({s})" for t, s, *_ in sorted(keep)))
