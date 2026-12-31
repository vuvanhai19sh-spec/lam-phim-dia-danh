"""Pilot measurement (style guide v0.2). Reads 03_STORY/shotlist.json and 02_FOOTAGE/assets.json, writes 05_EXPORT/pilot_report.json.

Counted by the tool: runtime, shots, lengths, sources, rights coverage, neighbours, shots without a job.
Counted by a reviewer in 05_EXPORT/review.json: repeated compositions, narration/picture mismatches, unsupported claims.
Retention stays null until YouTube Analytics has data. Nothing is estimated.

    python engine/measure.py <project_dir>
"""
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

JOBS = {"place", "detail", "evidence", "space", "change", "contrast", "bridge"}
VERIFIED = {"own_work", "reviewed", "public_domain_claim", "stated_on_commons"}


def measure(project: Path) -> dict:
    shots = json.loads((project / "03_STORY" / "shotlist.json").read_text(encoding="utf-8"))["shots"]
    assets = {a["source_id"]: a for a in json.loads((project / "02_FOOTAGE" / "assets.json").read_text(encoding="utf-8"))}
    review_file = project / "05_EXPORT" / "review.json"
    review = json.loads(review_file.read_text(encoding="utf-8")) if review_file.exists() else {}
    foot = [s for s in shots if s.get("source_id")]
    lens = [round(s["t1"] - s["t0"], 2) for s in shots]
    ok = [s for s in foot if assets.get(s["source_id"], {}).get("rights") in VERIFIED and assets[s["source_id"]].get("licence_evidence")]
    q = st.quantiles(lens, n=10)
    return {
        "runtime_s": round(shots[-1]["t1"], 2), "shots": len(shots), "median_shot_s": st.median(lens),
        "shot_length": {"min": min(lens), "p10": round(q[0], 2), "p90": round(q[8], 2), "max": max(lens),
                        "histogram": dict(sorted(Counter(f"{int(x)}-{int(x) + 1} s" for x in lens).items()))},
        "unique_sources": len({s["source_id"] for s in foot}), "own_graphics": len(shots) - len(foot),
        "verified_rights_pct": round(100 * len(ok) / len(foot), 1),
        "over_4_9_s": [s["n"] for s in shots if s["t1"] - s["t0"] > 4.9 + 0.02],
        "neighbours_same_source": [b["n"] for a, b in zip(shots, shots[1:]) if a.get("source_id") and a.get("source_id") == b.get("source_id")],
        "shots_without_job": [s["n"] for s in shots if s.get("job") not in JOBS],
        "share_by_source_pct": {k: round(100 * v / len(shots)) for k, v in Counter(s.get("source_id", "graphic") for s in shots).most_common()},
        "repeated_compositions": review.get("repeated_compositions"), "narration_mismatches": review.get("narration_mismatches"),
        "unsupported_claims": review.get("unsupported_claims"), "reviewer": review.get("reviewer"),
        "retention_30s": review.get("retention_30s"), "retention_at_turns": review.get("retention_at_turns")}


if __name__ == "__main__":
    p = Path(sys.argv[1])
    r = measure(p)
    (p / "05_EXPORT").mkdir(exist_ok=True)
    (p / "05_EXPORT" / "pilot_report.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
    print(json.dumps(r, indent=1))
