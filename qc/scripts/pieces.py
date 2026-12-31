"""Every rendered shot by the measures of gate 2, before sound and film are put together: python pieces.py <film dir> <list.txt>
list.txt is the concat list of ffmpeg, one line `file 'x.mp4'` for every shot in the order of the plan (a dissolve pair is one file). Results are kept in _gate/pieces.json, so only new shots are measured.
Niagara: three whole exports only to learn that a handful of shots shook, jerked or were too dark. `onshot.py` could have told it, but it had to be started by hand and I forgot it."""
import json, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
import gate as g, colour as K


def one(a):
    f, n, cls, last = a; X = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-an", "-vf", "scale=384:216:flags=area,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE).stdout, np.uint8).reshape(-1, 216, 384, 3)
    j = [int(q * (len(X) - 1)) for q in ((.12, .5) if last else (.12, .5, .88))]; F = [X[i] for i in j]; b = K.stats(F); out = g.moves([cv2.cvtColor(x, 6) for x in X], last)
    return n, out + [x for x in K.judge(F[:1], F[:1], cls, b)[0] if x[0] in ("EXPOSURE", "BURNT")]


def main(D, listing):
    D = Path(D).resolve(); S = g.load(D / "03_STORY/plan.json")["shots"]; FA = g.load(D / "facts.json"); keep = D / "_gate/pieces.json"; C = g.load(keep, {}); todo, now, k = [], {}, 0
    for f in re.findall(r"file '(.+?)'", Path(listing).read_text(encoding="utf-8")):
        s = S[k]; f = Path(listing).parent / f; n = s["n"]; left = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout) * 30)
        while left > 1: left -= S[k]["frames"]; k += 1
        now[n] = key = f"{f.name} {g.light(g.facts(FA, s))}"
        if key not in C: todo.append((str(f), n, g.light(g.facts(FA, s)), s is S[-1]))
    with ProcessPoolExecutor(6) as e:
        for n, r in e.map(one, todo): C[now[n]] = r
    keep.write_text(json.dumps({k: C[k] for k in now.values()}, ensure_ascii=False), encoding="utf-8"); bad = [(n, *x) for n, key in now.items() for x in C[key]]
    for n, c, t in bad: print("BLOCK ", c, n, "|", t)
    print(f"PIECES: {f'{len(bad)} BLOCKING' if bad else 'PASS'}, {len(todo)} of {len(now)} measured"); return not bad


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); sys.exit(0 if main(*sys.argv[1:3]) else 1)
