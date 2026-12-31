"""python -m brain <project folder> thinking | design | sequence | status [--profile destination]

Files in the folder: script.json, thinking.json, design.json, sequence.json. A stage runs only when the stage before it passed on exactly the files present now,
so nobody can search footage before the scenes are thought through and the shots are designed."""
import argparse, hashlib, json, sys
from pathlib import Path
from pydantic import TypeAdapter, ValidationError
from . import checks, schema as S
ORDER = ["thinking", "design", "sequence"]; ROOT = Path(__file__).resolve().parents[1]


def read(P, name, T): return TypeAdapter(T).validate_json((P / f"{name}.json").read_bytes())
def digest(P, upto, prof): return hashlib.sha256(prof.model_dump_json().encode() + b"".join((P / f"{n}.json").read_bytes() for n in ["script", *ORDER[: ORDER.index(upto) + 1]])).hexdigest()[:16]
def gates(P): f = P / "gates.json"; return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
def passed(P, stage, prof): return gates(P).get(stage, {}).get("digest") == digest(P, stage, prof) if (P / f"{stage}.json").exists() else False


def run(P, stage, prof):
    i = ORDER.index(stage)
    for before in ORDER[:i]:
        if not passed(P, before, prof): return [checks.F("ERROR", "LOCKED", before, f"Bước {before} chưa đạt hoặc đã bị sửa sau khi đạt")]
    try:
        sc, th = read(P, "script", S.Script), read(P, "thinking", list[S.Thought]); sh = read(P, "design", list[S.Shot]) if i > 0 else None; cl = read(P, "sequence", list[S.Clip]) if i > 1 else None
    except FileNotFoundError as e: return [checks.F("ERROR", "FILE_MISSING", Path(e.filename).name, "Thiếu file")]
    except ValidationError as e: return [checks.F("ERROR", "BAD_DATA", ".".join(map(str, x["loc"])), x["msg"]) for x in e.errors()]
    r = [lambda: checks.thinking(sc, th), lambda: checks.design(sc, th, sh, prof), lambda: checks.sequence(sc, th, sh, cl, prof)][i](); g = gates(P); g.pop(stage, None)
    if not any(x["severity"] == "ERROR" for x in r): g[stage] = {"digest": digest(P, stage, prof), "warnings": len(r)}
    (P / "gates.json").write_text(json.dumps(g, indent=1), encoding="utf-8"); (P / f"check_{stage}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8"); return r


def main(a=None):
    sys.stdout.reconfigure(encoding="utf-8"); p = argparse.ArgumentParser(); p.add_argument("project", type=Path); p.add_argument("stage", choices=[*ORDER, "status"]); p.add_argument("--profile", default="destination"); a = p.parse_args(a)
    prof = S.Profile.model_validate_json((ROOT / "profiles" / f"{a.profile}.json").read_bytes())
    if a.stage == "status": [print(s, "PASS" if passed(a.project, s, prof) else "NOT PASSED") for s in ORDER]; return 0
    r = run(a.project, a.stage, prof); bad = sum(x["severity"] == "ERROR" for x in r); [print(x["severity"], x["code"], "|", x["at"], "|", x["text"]) for x in r]; print("PASS" if not bad else "BLOCKED", f"errors {bad}, warnings {len(r) - bad}"); return 1 if bad else 0
