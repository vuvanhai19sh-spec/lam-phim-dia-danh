"""B6-B8 repetition audit of a shot chain: camera language and content, plus time logic.
    python engine/sequence_audit.py <project> [chain.json]      -> 03_STORY/audit.json
Reads 03_STORY/chain.json {line id: [clip ids]} (or the file given), 02_FOOTAGE/attributes.json and similar_pairs.json."""
import json, sys
from collections import Counter
from pathlib import Path
CLOCK = {"Dawn": 0, "Day": 1, "Sunset": 2, "Night": 3}
AERIAL = ("Aerial high", "Aerial low")


def audit(P, chain):
    F = P / "02_FOOTAGE"; A = json.loads((F / "attributes.json").read_text(encoding="utf-8")); sp = F / "similar_pairs.json"; sim = {frozenset(p[:2]): p[2:] for p in json.loads(sp.read_text(encoding="utf-8"))} if sp.exists() else {}
    S = [(k, i) for k, v in chain.items() for i in v]; W = [[] for _ in S]; miss = [i for _, i in S if i not in A]
    if miss: raise SystemExit(f"no attributes for {miss}")
    a = [A[i] for _, i in S]; cam = lambda x: (x["height"], x["angle"], x["direction"]); look = lambda x: (x["size"], x["height"], x["angle"])
    def flag(n, code, sev, text): W[n].append({"code": code, "severity": sev, "text": text})
    for n in range(len(S)):
        if n >= 2 and cam(a[n]) == cam(a[n - 1]) == cam(a[n - 2]): flag(n, "CAM3", "error", "3 in a row with the same height, angle and direction")
        if n >= 4 and sum(look(x) == look(a[n]) for x in a[n - 4:n + 1]) >= 3: flag(n, "LOOK3of5", "error", "same size, height and angle 3 times in 5 shots")
        if n >= 3 and all(x["height"] in AERIAL and x["size"] == "Wide" for x in a[n - 3:n + 1]): flag(n, "AERIAL4", "error", "4 wide aerials in a row")
        if n >= 2 and a[n]["direction"] == a[n - 1]["direction"] == a[n - 2]["direction"] != "Static": flag(n, "DIR3", "warn", "3 moves in the same direction")
        if n >= 2 and all(x["direction"] == "Static" for x in a[n - 2:n + 1]): flag(n, "STILL3", "warn", "3 static shots in a row")
        if n and look(a[n]) == look(a[n - 1]) and a[n]["composition"] == a[n - 1]["composition"]: flag(n, "NEIGHBOUR", "warn", "same size, height, angle and composition as the shot before")
        for back in range(1, 5):
            if n - back < 0: break
            i, j = S[n][1], S[n - back][1]; v = sim.get(frozenset((i, j)))
            if i == j: flag(n, "SAMECLIP", "error" if back == 1 else "warn", f"same clip as shot {n - back + 1}")
            elif v and (v[0] >= .92 or v[0] >= .87 and v[1] >= .85): flag(n, "PICTURE", "error" if back <= 2 else "warn", f"looks like shot {n - back + 1} (content {v[0]}, layout {v[1]})")
        if n >= 3 and len({x["subject"] for x in a[n - 3:n + 1]}) == 1: flag(n, "SUBJECT4", "warn", "same subject 4 times in a row")
        if n and a[n]["time"] in CLOCK and a[n - 1]["time"] in CLOCK and CLOCK[a[n]["time"]] < CLOCK[a[n - 1]["time"]] and not a[n].get("time_ok"): flag(n, "TIME", "warn", f"goes back from {a[n - 1]['time']} to {a[n]['time']}")
        if a[n]["season"] == "Snow": flag(n, "SEASON", "error", "snow in a dry/green film")
    c = lambda f: dict(Counter(x[f] for x in a).most_common()); all_w = [w for x in W for w in x]
    return {"shots": len(S), "unique_clips": len({i for _, i in S}), "errors": sum(w["severity"] == "error" for w in all_w), "warnings": sum(w["severity"] == "warn" for w in all_w), "codes": dict(Counter(w["code"] for w in all_w)), "aerial_pct": round(100 * sum(x["height"] in AERIAL for x in a) / len(a)),
            "spread": {f: c(f) for f in ("size", "height", "angle", "direction", "composition", "time", "season")}, "missing_sizes": [s for s in ("Wide", "Medium", "Close-up", "Detail") if s not in c("size")], "missing_angles": [s for s in ("Front", "Side", "Diagonal", "Top-down", "High-angle", "Low-angle") if s not in c("angle")],
            "shots_table": [{"scene": n + 1, "line": S[n][0], "clip": S[n][1], **{k: a[n].get(k) for k in ("size", "height", "angle", "direction", "movement", "composition", "subject", "action", "time", "season")}, "warnings": W[n]} for n in range(len(S))]}


if __name__ == "__main__":
    P = Path(sys.argv[1]); f = Path(sys.argv[2]) if len(sys.argv) > 2 else P / "03_STORY" / "chain.json"; r = audit(P, json.loads(f.read_text(encoding="utf-8")))
    (P / "03_STORY" / ("audit.json" if len(sys.argv) < 3 else f"audit_{f.stem}.json")).write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
    print({k: v for k, v in r.items() if k != "shots_table"}); [print(x["scene"], x["line"], x["clip"], [w["code"] + ": " + w["text"] for w in x["warnings"]]) for x in r["shots_table"] if x["warnings"]]
