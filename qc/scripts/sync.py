"""Which words fall on which picture?   python sync.py <film dir>     (needs only 03_STORY/plan.json, so run it BEFORE rendering)
One line per shot: number, clip, second of the shot at which the first word comes, the words spoken over it. The time inside a sentence is shared by letters."""
import json, sys
from pathlib import Path


def words(plan):
    """[(shot, first second, [words])]"""
    W = []
    for l in plan["lines"]:
        n, p = max(len(l["text"]), 1), 0
        for w in l["text"].split(): W.append((l["t0"] + (l["t1"] - l["t0"]) * p / n, w)); p += len(w) + 1
    S = plan["shots"]; out = []
    for s, e in zip(S, [x["t0"] for x in S[1:]] + [plan["total"]]):
        q = [(t, w) for t, w in W if s["t0"] <= t < e]; out.append((s, round(q[0][0] - s["t0"], 1) if q else None, [w for _, w in q]))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for s, t, w in words(json.loads((Path(sys.argv[1]) / "03_STORY/plan.json").read_text(encoding="utf-8"))): print(f"{s['n']:3} {s.get('file', ''):12} {'-' if t is None else t:>4}  {' '.join(w)}")
