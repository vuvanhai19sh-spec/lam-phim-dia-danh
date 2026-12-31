"""Repair a clip that lost pictures in a fixed rhythm: python pace.py <in> <out.mp4> <start s> <seconds> [move | x,y,w,h]
Stock drone clips are often 30 or 60 pictures a second saved as 25 by leaving pictures out, and YouTube clips 30 saved as 24. No picture is a copy, but one step in five (or two, or one in four) is longer and the movement ticks.
Every real picture goes back to its true moment, the missing ones are built from their neighbours (optical flow), the result is an even 30 a second.
With a still camera only the boat or the bus ticks: give its place as x,y,w,h (shares of the picture) and the rhythm is read there."""
import subprocess, sys
import cv2, numpy as np

KINDS = {"30 to 25": (1, 1, 1, 1, 2), "60 to 25": (2, 3, 2, 3, 2), "30 to 24": (1, 1, 1, 2)}      # true length of the steps of one round


def steps(G): return np.abs(np.diff(np.asarray(G, np.float32), axis=0)).mean((1, 2))


def shifts(G):
    """how far the whole picture moves in every step: shows a rhythm that the picture difference hides (rough sand, waves)"""
    w = np.outer(np.hanning(len(G[0])), np.hanning(len(G[0][0]))).astype(np.float32); F = [np.asarray(g, np.float32) for g in G]
    R = [cv2.phaseCorrelate(a, b, w) for a, b in zip(F, F[1:])]; return np.array([np.hypot(*r[0]) for r in R]) if np.median([r[1] for r in R]) > .3 else np.zeros(len(R))      # without a clear answer the numbers mean nothing


def rhythm(d, least):
    l = np.array([np.median(d[max(0, k - 4):k + 5]) for k in range(len(d))]); q = d / np.maximum(l, least / 2)
    J = [k for k in range(1, len(d) - 1) if 1.3 < q[k] < 3 and q[k] > 1.25 * max(q[k - 1], q[k + 1]) and d[k] > least]; g = np.diff(J)
    return float(max(int((g == 5).sum()) * 5, int((g == 4).sum()) * 4, sum(int(a + b == 5) for a, b in zip(g, g[1:])) * 2.5) / len(d))


def skips(G):
    """share of steps that belong to a rhythm of single long steps, five pictures apart (or 2 and 3), or four"""
    G = [cv2.resize(g, (320, 180), interpolation=cv2.INTER_AREA) for g in G]
    return max(rhythm(steps(G), .8), rhythm(shifts(G), .12)) if len(G) > 20 else 0.


def lengths(G):
    """true length of every step in 1/25 s, by the most likely place in the rhythm; a rhythm may slip now and then"""
    a, b = steps(G), shifts(G); d = np.log(np.maximum(b, .02) if rhythm(b, .12) > rhythm(a, .8) else np.maximum(a, .05)); base = np.array([np.mean(d[max(0, k - 5):k + 6]) for k in range(len(d))]); best = None
    for name, u in KINDS.items():
        m = len(u); w = np.array(u) / np.mean(u); e = np.log(w); e = e - e.mean(); C = np.minimum(np.abs((d - base)[:, None] - e[None]), .6); S = C[0].copy(); B = []
        for k in range(1, len(d)):
            stay = np.roll(S, 1); j = int(S.argmin()); jump = S[j] + 1.2; b = np.where(stay <= jump, (np.arange(m) - 1) % m, j); S = np.minimum(stay, jump) + C[k]; B.append(b)
        p = [int(S.argmin())]
        for b in reversed(B): p.append(int(b[p[-1]]))
        if best is None or S.min() < best[0]: best = (float(S.min()), name, w[p[::-1]])
    return best[1], best[2]


def by_movement(G):
    """for a calm drone or slider with no clear rhythm: a camera like that moves evenly, so a step lasts as long as it is far"""
    d = shifts([cv2.resize(g, (640, 360)) for g in G]); k = np.hanning(33)[1:-1]; near = np.convolve(np.pad(d, 15, mode="reflect"), k / k.sum(), "valid"); return "by movement", np.clip(d / np.maximum(near, 1e-3), .05, 3)


def main(src, out, start, length, how="rhythm"):
    start, length = float(start), float(length); c = cv2.VideoCapture(src); fps, w, h = c.get(5), int(c.get(3)), int(c.get(4)); n = int(length * fps)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", "-i", src, "-frames:v", str(n), "-an", "-fps_mode", "passthrough", "-vf", "scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); F = []
    while len(b := p.stdout.read(w * h * 3)) == w * h * 3: F.append(np.frombuffer(b, np.uint8).reshape(h, w, 3))
    X, Y, U, V = map(float, how.split(",")) if "," in how else (0, 0, 1, 1); cut = lambda f: cv2.resize(cv2.cvtColor(f[int(Y * h):int((Y + V) * h), int(X * w):int((X + U) * w)], 6), (320, 180), interpolation=cv2.INTER_AREA)
    g = [cut(f) for f in F]; before = skips(g); name, L = by_movement(g) if how == "move" else lengths(g); T = np.r_[0, np.cumsum(L)] / fps
    e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); D = cv2.DISOpticalFlow_create(1); k0 = -1; R = []; real = 0; W2, H2 = min(w, 1920), min(w, 1920) * h // w
    for i in range(int(T[-1] * 30)):
        t = i / 30; k = min(int(np.searchsorted(T, t + 1e-6, "right")) - 1, len(F) - 2); q = float((t - T[k]) / (T[k + 1] - T[k])); j = k if q < .06 else k + 1 if q > .94 else None
        if j is not None: x = F[j]; real += 1
        else:
            if k != k0: a, b = (cv2.resize(cv2.cvtColor(z, 6), (W2, H2), interpolation=3) for z in (F[k], F[k + 1])); m, r = (cv2.resize(D.calc(*z, None), (w, h)) * np.float32(w / W2) for z in ((a, b), (b, a))); k0 = k
            x = cv2.addWeighted(cv2.remap(F[k], gx - q * m[..., 0], gy - q * m[..., 1], 1, borderMode=1), 1 - q, cv2.remap(F[k + 1], gx - (1 - q) * r[..., 0], gy - (1 - q) * r[..., 1], 1, borderMode=1), q, 0)
        e.stdin.write(x.tobytes()); R.append(cut(x))
    e.stdin.close(); e.wait(); print(f"{src}: {name}, rhythm {before:.0%} before, {skips(R):.0%} after, {len(R)} pictures, {real} real")


if __name__ == "__main__": main(*sys.argv[1:6])
