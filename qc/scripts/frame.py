"""The shape of EVERY landmark film (owner, 2026-12-26). references/frame.md explains it with all earlier corrections of the owner.

    air      introduction: drone only, the most beautiful pictures first, not one shot from the ground
    down     the camera comes down to medium shots and pushes slowly towards the landmark
    enter    through the gate, over the edge, onto it
    through  further in, step by step (optional)
    inside   the heart of the place
    out      looking out from it while the evening comes (optional)
    night    the last sentence, then the whole landmark at night

    python frame.py <script.json>     BEFORE the owner reads the narration: is the order of the sentences this road?
The part of a shot is the part of its sentence, so the pictures can not be labelled past the rule."""
import json, sys
import cv2, numpy as np

PARTS = ("air", "down", "enter", "through", "inside", "out", "night"); NEEDED = ("air", "down", "enter", "inside", "night")
WIDE, MEDIUM = ("toàn", "wide"), ("trung", "medium"); LOW = {"aerial": 0, "elevated": 1, "eye": 2, "ground": 3}
PUSH = .4      # % per second the picture grows: the slowest move forward a viewer notices
DAY, WARM, NIGHT = 50, .12, 30      # film 17: false sunsets had brightness 54 to 62 with 0 to 1 % warm sky; 13 true ones were darker than 50 or had 18 % and more; night views lie between 10 and 26


def light(q):
    """(brightness 0-100, share of warm sky) of the corrected pictures: what the viewer sees, not what a label says"""
    h = [cv2.cvtColor(x, cv2.COLOR_BGR2LAB).astype(float) for x in q]; up = [x[:int(x.shape[0] * .6)] for x in h]
    return float(np.mean([x[..., 0].mean() for x in h]) / 2.55), float(max(((x[..., 1] + x[..., 2] - 256 > 14) & (x[..., 0] > 90)).mean() for x in up))


LEVEL = ("a close shot", "a medium shot", "a wide shot", "the whole landmark from the air")
def level(size, fact):
    """how far away we are, 0 to 3. Going closer may be quick, going away takes one step at a time"""
    s = size.lower(); return 3 if s in WIDE and fact.get("whole") and fact.get("height") == "aerial" else 2 if s in WIDE else 1 if s in MEDIUM else 0


def script(lines):
    """[(code, line ids, text)]; every line of script.json has `part` (one of PARTS) and `place` (the one physical place it speaks of)"""
    if bad := [l["id"] for l in lines if l.get("part") not in PARTS or not l.get("place")]: return [("PARTS", tuple(bad), f"part ({', '.join(PARTS)}) or place not written in script.json")]
    out = []; at = [PARTS.index(l["part"]) for l in lines]
    if gone := [p for p in NEEDED if p not in {l["part"] for l in lines}]: out.append(("PARTS", (0,), f"the film has no part {', '.join(gone)}"))
    for a, b, x, y in zip(lines, lines[1:], at, at[1:]):
        if y < x: out.append(("PARTS", (a["id"], b["id"]), f"the narration goes back from '{a['part']}' to '{b['part']}': change the order of the sentences, the pictures can not repair it"))
    road = [l for l in lines if l["part"] not in ("air", "out", "night")]; seen = []      # out and night may come back to a place once more: that is the answer to the question
    for l in road:
        if seen and seen[-1] == l["place"]: continue
        if l["place"] in seen: out.append(("PARTS", (l["id"],), f"the narration comes back to '{l['place']}': say everything about a place while we are there"))
        seen.append(l["place"])
    if not any(l["part"] == "air" and l["text"].rstrip().endswith("?") for l in lines): out.append(("PARTS", (0,), "the question of the film belongs in the introduction"))
    return out


def shots(S, N, fact, lines, C=None, Q=None):
    """[(code, shots, text)]: do the pictures keep to the road? fact = {n: facts}, C = {n: measured (pan, zoom)}, Q = {n: light(...)}"""
    if script(lines): return []      # first the order of the sentences
    part = {l["id"]: l["part"] for l in lines}; info = {x["no"]: x for x in N}; q = {p: [s["n"] for s in S if part[s["line"]] == p] for p in PARTS}; size = {n: x["size"].lower() for n, x in info.items()}; push = {s["n"]: s.get("push", 0) for s in S}; out = []; add = lambda c, n, t: out.append((c, tuple(n), t))
    if bad := [n for n in q["air"] if not info[n].get("drone") or fact[n].get("height", "aerial") != "aerial"]: add("AIR", bad, "the introduction is drone only, down to its last shot")
    d = q["down"]; h = [LOW.get(fact[n].get("height"), 9) for n in d]
    if len(d) < 2: add("DOWN", d or [0], "coming down takes at least two shots")
    else:
        for a, b, x, y in zip(d, d[1:], h, h[1:]):
            if y < x: add("DOWN", (a, b), "the camera goes up again: it only comes down here")
        if h[-1] < 2: add("DOWN", (d[-1],), "the last shot before the entrance stands on the ground")
        if not any(size[n] in MEDIUM for n in d): add("DOWN", d, "no medium shot")
        if C and not any(z > PUSH for n in d for z in [np.median([m[1] or 0 for m in C[n]]) + push[n] if C[n] else push[n]]): add("DOWN", d, "no shot moves towards the landmark: take one that does, or give one a slow push")
    if bad := [n for p in ("enter", "through", "inside") for n in q[p] if fact[n].get("height") == "aerial" or fact[n].get("whole")]: add("AWAY", bad, "we are already there: no view from the air and no view of the whole landmark until we look out again")
    runs = []; [runs.append([n]) if not runs or info[runs[-1][-1]]["group"] != info[n]["group"] else runs[-1].append(n) for p in ("down", "enter", "through", "inside") for n in q[p]]; seen = {}
    for r in runs:
        g = info[r[0]]["group"]
        if g in seen: add("THING_BACK", (*seen[g], *r), f"'{g}' was left and comes back, whatever the subject is called in facts.json")
        seen[g] = r
    lev = {s["n"]: level(size[s["n"]], fact[s["n"]]) for s in S}; o = [s["n"] for s in S]
    for a, b in zip(o, o[1:]):
        if lev[b] > lev[a] + 1: add("JUMP_OUT", (a, b), f"from {LEVEL[lev[a]]} straight out to {LEVEL[lev[b]]}: one step back at a time, put a size in between")
    late = [s["n"] for s in S if fact[s["n"]].get("time") in ("sunset", "dusk", "night")]
    if bad := [n for n in late if Q and Q.get(n) and Q[n][0] > DAY and Q[n][1] < WARM]: add("NOT_EVENING", bad, "written down as evening, but the picture is as bright as day and nothing in it is warm: " + ", ".join(f"{n}: {Q[n][0]:.0f}, {Q[n][1]:.0%}" for n in bad))
    e = q["night"]
    if len(e) < 2: add("NIGHT_END", e or [0], "night falls in at least two shots")
    if bad := [n for n in e if fact[n].get("time") not in ("sunset", "dusk", "night")]: add("NIGHT_END", bad, "the last part is evening and night, no daylight and no next morning")
    n = S[-1]["n"]
    if fact[n].get("time") != "night" or not fact[n].get("whole") or size[n] not in WIDE or (Q and Q.get(n) and Q[n][0] > NIGHT): add("NIGHT_END", (n,), "the last picture is the whole landmark, wide, at night" + (f"; measured brightness {Q[n][0]:.0f}, limit {NIGHT}" if Q and Q.get(n) else ""))
    return out


if __name__ == "__main__":
    L = [{"id": l.get("line_id"), **l} for l in json.load(open(sys.argv[1], encoding="utf-8"))["lines"]]; F = script(L)
    for c, n, t in F: print("BLOCK ", c, "-".join(map(str, n)), "|", t)
    print("FRAME:", "PASS" if not F else f"{len(F)} BLOCKING"); sys.exit(bool(F))
