"""Finds a logo, a name or a badge that somebody laid over the picture: it stands still while the picture behind it moves.

    python mark.py <video> [start second] [seconds]      one piece
    python mark.py plan <film dir> [finished film]       every piece of a plan on the finished film, or on the source, inside the crop and outside it
The owner allows (2026-12-28) to take the inner part of a beautiful clip and leave the edge with the mark out: see `why_not`.
Needs a moving picture. On a tripod shot everything stands still, there only the eye can tell (step 2, look at every clip at full size)."""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np

W, H, N = 960, 540, 9      # size to look at, pictures per piece
GAP = .01      # least distance between the crop and a mark, part of the width
DENSE, SPREAD = .75, 1.1      # part of a small box that stands still, and % of the whole picture. Three real marks: .83 to .98 and .70 to .96 %; five films with more than 200 shots: no false alarm


def still(P):
    """(% of the picture that stands still with an edge in it, density of its thickest spot, where)"""
    D = [(g := cv2.cvtColor(cv2.resize(p, (W, H), interpolation=cv2.INTER_AREA), 6).astype(np.float32)) - cv2.GaussianBlur(g, (0, 0), 4) for p in P]; m, s = np.mean(D, 0), np.std(D, 0)
    hit = ((np.abs(m) > 5) & (s < np.abs(m) * .35)).astype(np.float32); d = cv2.boxFilter(hit, -1, (41, 21)); y, x = np.unravel_index(d.argmax(), d.shape); return float(hit.mean() * 100), float(d.max()), (int(x), int(y))


def found(P):
    """'' or the place of the mark in words"""
    a, d, (x, y) = still(P)
    if d < DENSE or a > SPREAD: return ""
    return f"{('upper', 'middle', 'lower')[min(2, y * 3 // H)]} {('left', 'centre', 'right')[min(2, x * 3 // W)]}"


def piece(path, t=0, seconds=4.9):
    c = cv2.VideoCapture(str(path)); f = c.get(5) or 30; P = []; a, step = round(t * f) + 2, max(1, int((seconds * f - 5) / (N - 1))); c.set(1, a)
    for k in range(step * (N - 1) + 1):
        if not c.grab(): break
        if k % step == 0: P.append(c.retrieve()[1])
    return P


def window(crop, w, h):
    """x, y, width, height of the part of a w x h picture that a crop [left, top, width] keeps, 16:9; the renderer cuts the same way"""
    if not crop: return 0, 0, w, h
    k = int(crop[2] * w); return int(crop[0] * w), max(0, min(int(crop[1] * h), h - k * 9 // 16)), k, k * 9 // 16


def why_not(logo, crop, right, aspect=16 / 9):
    """'' when a clip with a mark may be used, else the reason. The mark has to lie wholly outside the crop, the licence has to allow changes and the author has to be named in the credits.
    logo = {"boxes": [[left, top, right, bottom], ...] in parts of the picture, "name": what it says}; plain words = a mark that stays visible"""
    if not isinstance(logo, dict) or not logo.get("boxes"): return f"visible mark: {logo}"
    w, h = 10000, round(10000 / aspect); x, y, a, b = window(crop, w, h); g = GAP * w
    for l, t, r, d in logo["boxes"]:
        if l * w - g < x + a and r * w + g > x and t * h - g < y + b and d * h + g > y: return f"the crop still touches the mark {logo.get('name', '')} at {[l, t, r, d]}"
    if not re.search(r"\bCC[ -]?(BY|0)\b|creative commons|public domain", right.get("license", ""), re.I) or re.search(r"\bND\b|no ?deriv", right.get("license", ""), re.I): return f"the mark may be left out only when the licence allows changes: {right.get('license') or 'not named'}"
    return "" if right.get("creator") else "the author of a clip whose mark is left out has to be named in the credits"


def _one(a):
    *q, crop = a; P = piece(*q)
    if len(P) < 5: return "", ""
    if not crop: return (w := found(P)), w
    x, y, a, b = window(crop, P[0].shape[1], P[0].shape[0]); return found([p[y:y + b, x:x + a] for p in P]), found(P)


def faults(plan, film=None, known=()):
    """[(shot, place)] on the sources of a plan, or on the finished film. `known`: shots whose mark is written down in facts.json, there only the inside of the crop counts"""
    S = plan["shots"]; J = [(film, s["t0"], s["frames"] / 30, None) if film else (s["src"], s["source_in"], s["frames"] / 30 * s["speed"], s.get("crop")) for s in S]
    with ProcessPoolExecutor(5) as e: return [(s["n"], w) for s, (a, b) in zip(S, e.map(_one, J)) if (w := a or ("" if s["n"] in known else b))]


if __name__ == "__main__":
    if sys.argv[1] == "plan": print(faults(json.loads((Path(sys.argv[2]) / "03_STORY/plan.json").read_text(encoding="utf-8")), *sys.argv[3:]))
    else: P = piece(sys.argv[1], *map(float, sys.argv[2:])); print(still(P), found(P) or "no mark")
