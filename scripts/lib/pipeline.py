"""One entry for the whole film. Every step calls the working module and refuses to run when what it needs is missing or not approved.
    python engine/pipeline.py <project> status | check | approve "<owner's words>"
check = B3-B8 on the current chain: classify new clips, match intents, measure quality, compare pictures, audit. Downloading and editing stay locked
until approvals.json holds the owner's approval of the exact storyboard (hash of chain + script)."""
import hashlib, json, os, subprocess, sys
from datetime import datetime
from pathlib import Path
E = Path(__file__).resolve().parent; _c = E.parent.parent; _c = json.loads(next(x for x in (_c / "config.json", _c / "config.example.json") if x.exists()).read_text(encoding="utf-8")); VENV = _c["venv"]; ENV = {**os.environ, "HF_HOME": _c["hf_home"], "HF_HUB_OFFLINE": "1", "PYTHONIOENCODING": "utf-8"}
sys.path.insert(0, str(E))


def run(py, mod, *a): r = subprocess.run([py, str(E / f"{mod}.py"), *map(str, a)], env=ENV, capture_output=True, text=True, encoding="utf-8"); print(f"[{mod}]", (r.stdout.strip().splitlines() or [r.stderr[-300:]])[0][:240]); r.returncode and sys.exit(f"{mod} failed: {r.stderr[-400:]}")
def stamp(P): return hashlib.sha256((P / "03_STORY" / "chain.json").read_bytes() + (P / "03_STORY" / "script.json").read_bytes()).hexdigest()[:16]
def approved(P): f = P / "approvals.json"; return f.exists() and any(x["storyboard"] == stamp(P) for x in json.loads(f.read_text(encoding="utf-8")))
def require_approval(P):
    if not (P / "03_STORY" / "chain.json").exists() or not approved(P): sys.exit("LOCKED: the owner has not approved this storyboard. No download, no edit.")
    f = P / "02_FOOTAGE" / "rights.json"; R = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}; bad = [i for v in json.loads((P / "03_STORY" / "chain.json").read_text(encoding="utf-8")).values() for i in v if R.get(i, {}).get("commercial_use") != "Yes" or not R[i].get("license_url")]
    if bad: sys.exit(f"LOCKED: no licence evidence for {bad}")


def check(P):
    F, S = P / "02_FOOTAGE", P / "03_STORY"; chain = json.loads((S / "chain.json").read_text(encoding="utf-8")); spare = json.loads((S / "spare.json").read_text(encoding="utf-8")) if (S / "spare.json").exists() else {}
    ids = list(dict.fromkeys(i for d in (chain, spare) for v in d.values() for i in v)); done = json.loads((F / "clip_check.json").read_text(encoding="utf-8")) if (F / "clip_check.json").exists() else {}
    todo = [i for i in ids if i not in done]; todo and run(VENV, "checkclips", F, *todo); run(VENV, "similar", F, *ids); run(sys.executable, "shotclass", P, *ids); run(VENV, "intent", P, "match"); run(sys.executable, "sequence_audit", P)


def status(P):
    S, F = P / "03_STORY", P / "02_FOOTAGE"; rows = [("B1 narration", S / "script.json"), ("B2-B3 visual intent", S / "intent.json"), ("B4 library", F / "library.json"), ("B4 intent match", S / "intent_match.json"), ("B5 quality", F / "clip_check.json"), ("B5 attributes", F / "attributes.json"), ("B6 picture pairs", F / "similar_pairs.json"), ("B7 chain", S / "chain.json"), ("B8 audit", S / "audit.json"), ("rights", F / "rights.json")]
    for n, f in rows: print("ok  " if f.exists() else "MISS", n)
    print("B10 owner approval:", "yes" if approved(P) else "NO - download and edit locked")


if __name__ == "__main__":
    P = Path(sys.argv[1]).resolve(); c = sys.argv[2]
    if c == "approve": f = P / "approvals.json"; L = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []; L.append({"storyboard": stamp(P), "words": sys.argv[3], "at": datetime.now().isoformat(timespec="minutes")}); f.write_text(json.dumps(L, indent=1, ensure_ascii=False), encoding="utf-8"); print("recorded")
    else: {"status": status, "check": check}[c](P)
