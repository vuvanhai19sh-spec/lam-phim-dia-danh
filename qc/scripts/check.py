"""The whole examination of a finished film in one command: python check.py <film dir> <film> [other sizes of the same film ...]
Runs every gate, reads every log and every file, and lists what still has to be looked at. Writes _gate/check.json; `gate.py deliver` refuses a film without it.
It exists because faults came through steps that were done by hand and forgotten once: one place for all of them, no part can be left out."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import gate

HERE = Path(__file__).parent
WORDS = re.compile(r"traceback|\w*error\b|denied|error while|corrupt|invalid data|\bfailed\b", re.I)


def logs(D):
    """a step that broke and was passed over: error words in any log written since the plan"""
    since = (D / "03_STORY/plan.json").stat().st_mtime; out = []
    for f in [*D.glob("*.log"), *D.glob("*.err")]:
        if f.stat().st_mtime >= since:
            hit = [l.strip()[:160] for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if WORDS.search(l)]
            if hit: out.append(("LOG_ERROR", f"{f.name}: {hit[-1]}"))
    return out


def shape(f):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,nb_frames", "-of", "json", str(f)], capture_output=True, text=True).stdout or "{}").get("streams", [])
    return {s["codec_type"]: (float(s.get("duration", 0)), int(s.get("nb_frames", 0) or 0)) for s in r}


def files(film, others):
    """picture and sound equally long, every file whole, every other size the same film"""
    out = []; a = shape(film)
    if not {"video", "audio"} <= set(a): return [("STREAMS", f"{Path(film).name}: picture or sound is missing")]
    for f in [film, *others]:
        b = shape(f)
        if not {"video", "audio"} <= set(b): out.append(("STREAMS", f"{Path(f).name}: picture or sound is missing")); continue
        if abs(b["video"][0] - b["audio"][0]) > .1: out.append(("STREAMS", f"{Path(f).name}: picture {b['video'][0]:.2f} s, sound {b['audio'][0]:.2f} s"))
        if b["video"][1] != a["video"][1]: out.append(("OTHER_FILM", f"{Path(f).name}: {b['video'][1]} pictures, the film has {a['video'][1]}"))
        if Path(f).stat().st_mtime + 1 < Path(film).stat().st_mtime: out.append(("OTHER_FILM", f"{Path(f).name} is older than the film"))
        if f != film and (e := gate.damaged(f)): out.append(("DAMAGED", f"{Path(f).name}: {e}"))
    return out


def run(name, *args):
    p = subprocess.run([sys.executable, str(HERE / name), *map(str, args)], capture_output=True); t = (p.stdout + p.stderr).decode("utf-8", "replace").strip()
    return p.returncode, t


def main(D, film, *others):
    D, film = Path(D).resolve(), Path(film).resolve(); others = [Path(o).resolve() for o in others]; gate.require_pre(D); bad = []; m = gate.md5(film); G = D / "_gate"
    jobs = {"post": ("gate.py", "post", D, film), "speech": ("speech.py", D, film), "ends": ("ends.py", D, film, G), "pack": ("pack.py", D, film)}
    with ThreadPoolExecutor(5) as p:
        R = {k: p.submit(run, *v) for k, v in jobs.items()}; F = p.submit(files, film, others); R = {k: v.result() for k, v in R.items()}; bad += F.result()
    for k, (code, text) in R.items():
        lines = text.splitlines(); print(f"{k:7}", "ok " if code == 0 else "RED", lines[-1][:150] if lines else ""); [print("       ", l[:220]) for l in lines if l.startswith(("BLOCK", "accept", "REPORT"))]
        if code: bad.append(("RED", f"{k} is not green: {lines[-1][:200] if lines else 'no answer'}"))
    bad += logs(D); S = gate.load(D / "03_STORY/plan.json")["shots"]; old = gate.load(G / "check.json", {}); seen = set(old.get("shots", [])); now = [gate.sig(s) for s in S]
    new = [s["n"] for s, x in zip(S, now) if x not in seen]
    for c, t in bad: print("BLOCK ", c, "|", t)
    print("LOOK AT: all sheets in _gate (view_*.jpg, ends_*.jpg, and big_*.jpg for names, stickers and signs)" + (f"; new or changed shots: {new}" if new else "; no shot changed since the last check"))
    (G / "check.json").write_text(json.dumps(dict(ok=not bad, film_md5=m, faults=bad, others={o.name: gate.md5(o) for o in others}, shots=now if not bad else sorted(seen)), indent=1), encoding="utf-8")
    print(f"CHECK: {'PASS' if not bad else f'{len(bad)} BLOCKING'} | film md5 {m}"); return not bad


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); sys.exit(0 if main(*sys.argv[1:]) else 1)
