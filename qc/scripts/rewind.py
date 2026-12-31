"""Does a shot run forward and then back again? The viewer sees that as a film being rewound (owner, Colosseum v1, 2026-12-27).

    python rewind.py <video> [start s] [seconds]     camera movement and the verdict for one piece

Uploaders sell a short drone clip as a longer one by playing it forward and then backwards; a camera that swings out and back looks the same.
Two measures: the camera turns round inside the shot (`turn`), or the second half shows the pictures of the first half again in reverse order (`mirror`)."""
import sys
import cv2, numpy as np
SPAN = .8                       # seconds the camera has to keep each of the two directions
PAN, TILT, ZOOM = 5., 4., 2.5   # % of the picture width (zoom: % growth) per second on BOTH sides of the turn


def travel(F, fps, step=.1):
    """camera movement ten times a second (wider steps mix up rows of equal arches): [right, down, in] in % per second"""
    k = max(1, round(fps * step)); G = [cv2.resize(np.asarray(f), (320, 180), interpolation=cv2.INTER_AREA) for f in F[::k]]; R = []
    for a, b in zip(G, G[1:]):
        p = cv2.goodFeaturesToTrack(a, 300, .01, 6); v = (0., 0., 0.)
        if p is not None and len(p) > 11:
            q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(25, 25), maxLevel=4); ok = ok.ravel() > 0
            if ok.sum() > 11 and (M := cv2.estimateAffinePartial2D(p[ok], q[ok], ransacReprojThreshold=1.5)[0]) is not None:
                e = (M @ np.array([160, 90, 1]) - [160, 90]) / 3.2; v = (-e[0], -e[1], (np.hypot(M[0, 0], M[1, 0]) - 1) * 100)
        R.append(np.array(v) * fps / k)
    return np.array(R).reshape(-1, 3)


def held(R, stab, step=.1):
    """the same movement as the stabiliser of the renderer leaves it: smoothed over stab[0] seconds. A short sway of the hand goes, a camera that swings out and back stays."""
    if not stab or len(R) < 3: return R
    s = stab[0] / step; k = int(3 * s) + 1; w = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2); one = np.convolve(np.ones(len(R)), w)[k:k + len(R)]
    return np.stack([np.convolve(R[:, j], w)[k:k + len(R)] / one for j in range(R.shape[1])], 1)


def turn(R, step=.1):
    """(what turns, speed before, speed after) when the camera goes one way for SPAN seconds and later the opposite way, both clearly; else None"""
    n = max(2, round(SPAN / step)); best = None
    if len(R) < 2 * n: return None
    A = np.array([np.median(R[i:i + n], 0) for i in range(len(R) - n + 1)])
    for k, (name, top) in enumerate((("left/right", PAN), ("up/down", TILT), ("in/out", ZOOM))):
        for i in range(len(A) - n):
            for x, y in ((A[i, k], m) for m in (A[i + n:, k].min(), A[i + n:, k].max())):
                if x * y < 0 and (z := min(abs(x), abs(y)) / top) > 1 and (best is None or z > best[0]): best = (z, name, round(float(x), 1), round(float(y), 1))
    return best and best[1:]


if __name__ == "__main__":
    c = cv2.VideoCapture(sys.argv[1]); fps = c.get(5); a, n = (float(x) for x in (sys.argv[2:4] + ["0", "5"][len(sys.argv) - 2:])[:2]); c.set(1, int(a * fps)); F = []
    while len(F) < n * fps and (r := c.read())[0]: F.append(cv2.resize(cv2.cvtColor(r[1], 6), (320, 180), interpolation=3))
    R = travel(F, fps); print(np.round(R, 1)); print("TURNS BACK" if turn(R) else "one direction", turn(R) or "")
