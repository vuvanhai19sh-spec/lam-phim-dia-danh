"""Two pictures lying over each other: the uploader's own dissolve at the start or the end of a piece.
A camera move can be undone: warp a later frame back and it fits. A dissolve can not: the picture that is going away is nowhere in the later frame.
python blend.py <film> <shot length in frames>   prints start and end of every shot against its own middle"""
import sys
import cv2, numpy as np

LIMIT = 2.2; FLOOR = 9.      # film 19: a dissolve 16.1 against 5.5 in the middle of its shot; 86 clean shots of two films stay under 1.8 times
SAYS = "another picture or a sudden change of light lies over the {} of the shot: move the in-point past it or take another piece"


def misfit(a, b):
    """what is left of a after b was moved onto it; grey pictures of the same small size"""
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(a, b, None); h, w = a.shape; y, x = np.mgrid[:h, :w].astype(np.float32); x, y = x + f[..., 0], y + f[..., 1]
    ok = (x > 2) & (x < w - 3) & (y > 2) & (y < h - 3); d = np.abs(a.astype(np.float32) - cv2.remap(b, x, y, 1).astype(np.float32)); d = cv2.GaussianBlur(d, (0, 0), 2)
    return float(d[ok].mean()) if ok.mean() > .3 else 0.


def edges(F, k=12):
    """F: grey frames of one shot, about 320 wide. (start, middle, end): misfit over k frames"""
    n = len(F)
    if n < 5 * k: return 0., 1., 0.
    m = float(np.median([misfit(F[i], F[i + k]) for i in np.linspace(2 * k, n - 3 * k - 1, 5).astype(int)]))
    return misfit(F[1], F[1 + k]), m, misfit(F[n - 2], F[n - 2 - k])


def small(F): return [np.ascontiguousarray(cv2.resize(x, (320, 180), interpolation=3)) for x in F]


def blended(F, k=12):
    a, m, b = edges(F, k); return [w for w, v in (("start", a), ("end", b)) if v > FLOOR and v > LIMIT * m]


def with_next(F, a, e, hard, more=6):
    """the frames a..e of the shot and a few of the source behind them, never past a hard cut: a dissolve that has only just begun in the last frame is weak there and plain a moment later"""
    return F[a:max(e, min([e + more, len(F), *(j + 1 for j in hard if j >= e - 2)]))]


if __name__ == "__main__":
    v = cv2.VideoCapture(sys.argv[1]); L = int(sys.argv[2]); n = 0
    while 1:
        F = []
        for _ in range(L):
            ok, x = v.read()
            if not ok: break
            F.append(cv2.resize(cv2.cvtColor(x, 6), (320, 180), interpolation=3))
        if len(F) < 60: break
        n += 1; a, m, b = edges(F); print(n, f"start {a:.1f}  middle {m:.1f}  end {b:.1f}", blended(F) or "", flush=True)
