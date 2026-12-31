"""First and last frame of every shot of the finished film: python ends.py <film dir> <film.mp4> <out folder>
A stranger, a jump or a half finished movement at a cut shows here first.
Also big_*.jpg: three moments of every shot, large enough to see a sticker, a name on a van or a sign (on the small sheets nobody can)."""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np

D, film, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
S = json.loads((D / "03_STORY/plan.json").read_text(encoding="utf-8"))["shots"]
first = [round(s["t0"] * 30) for s in S]; want = {f: (s["n"], "first") for f, s in zip(first, S)} | {f + s["frames"] - 1: (s["n"], "last") for f, s in zip(first, S)}
mid = {f + round((s["frames"] - 1) * k): s["n"] for f, s in zip(first, S) for k in (.1, .5, .9)}; big = []
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", film, "-an", "-vf", "scale=960:540", "-fps_mode", "passthrough", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=10 ** 7)
x, i = [], 0


def sheet():
    global big, page
    page += 1; y = big + [big[0] * 0] * (-len(big) % 12); cv2.imwrite(str(out / f"big_{page}.jpg"), np.vstack([np.hstack(y[j:j + 3]) for j in range(0, 12, 3)]), [1, 88]); big = []


page = 0
for f in out.glob("big_*.jpg"): f.unlink()
while len(b := p.stdout.read(1555200)) == 1555200:
    if i in want:
        m = np.frombuffer(b, np.uint8).reshape(540, 960, 3); m = cv2.resize(m, (400, 225), interpolation=3); cv2.putText(m, "%d %s" % want[i], (6, 20), 0, .6, (0, 255, 255), 1, 16); x.append(m)
    if i in mid:
        m = np.frombuffer(b, np.uint8).reshape(540, 960, 3).copy(); cv2.putText(m, str(mid[i]), (10, 34), 0, 1, (0, 255, 255), 2, 16); big.append(m)
        if len(big) == 12: sheet()
    i += 1
if big: sheet()
for k in range(0, len(x), 54):
    y = x[k:k + 54]; y += [y[0] * 0] * (-len(y) % 6)
    cv2.imwrite(str(out / f"ends_{k // 54 + 1}.jpg"), np.vstack([np.hstack(y[j:j + 6]) for j in range(0, len(y), 6)]), [1, 85])
print(len(x), "frames of", len(S), "shots")
