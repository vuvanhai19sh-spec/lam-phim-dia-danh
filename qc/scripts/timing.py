"""Clock of a film: every shot runs a full 4.9 s, a sentence is spoken over its own shots, the time left is a pause. The pauses are spread evenly."""
from gate import FULL, FPS
LEAD, TAIL, LATE = .3, .2, 1.8      # least silence before and after a sentence inside its own shots; latest start after the picture came


def lay(lines, voice, more={}, at={}, tight=()):
    """lines: [{id, text}], voice: {id: seconds of the recording}, more: {id: shots beyond the least number}
    at: {id: second of the sentence at which its second shot has to come}, tight: ids of sentences that belong close to the one before
    Returns {total, lines, shots} for plan.json; the shots still need their clips"""
    P = FULL / FPS; v = [voice[l["id"]] for l in lines]; n = [-(-round((LEAD + d + TAIL) * FPS) // FULL) + more.get(l["id"], 0) for l, d in zip(lines, v)]; x = []
    top = [k * P - d - TAIL for k, d in zip(n, v)]; fixed = [P - at[l["id"]] if l["id"] in at else None for l in lines]; w = [3 if l["id"] in tight else 1 for l in lines] + [1]
    for l, f, t in zip(lines, fixed, top):
        if f is not None and not -1e-6 <= f <= t + 1e-6: raise ValueError(f"line {l['id']}: second shot at {at[l['id']]} s of the sentence is not possible, allowed {P - t:.1f} to {P:.1f}")
        x.append(LEAD if f is None else f)
    for _ in range(200):      # every pause as near as possible to its neighbours; tight ones shorter
        for i in range(len(x)):
            if fixed[i] is None: a = n[i - 1] * P - v[i - 1] - x[i - 1] if i else 0; b = n[i] * P - v[i] + (x[i + 1] if i + 1 < len(x) else 0); x[i] = min(max((w[i + 1] * b - w[i] * a) / (w[i] + w[i + 1]), LEAD), max(LEAD, min(LATE, top[i])))
    L, S = [], []
    for l, d, k, s in zip(lines, v, n, x):
        a = len(S) * P + s; L.append({**l, "t0": round(a, 3), "t1": round(a + d, 3)}); S += [dict(n=len(S) + j + 1, line=l["id"], t0=round((len(S) + j) * P, 3), frames=FULL) for j in range(k)]
    return dict(total=round(len(S) * P, 3), lines=L, shots=S)


def flow(lines, voice, chain, at={}, rest={}, least=.55):
    """Clock of a film whose shots may carry several short sentences. chain: one list of line ids per shot, in order; a sentence may run over several
    shots, a shot may hold several sentences. at: {id: second of the sentence at which its second shot comes}, rest: {id: weight of the pause AFTER the
    sentence} (1 plain, 2 twice as long, .4 close to the next one). Returns {total, lines, shots}; every shot is a full 4.9 s."""
    P = FULL / FPS; I = [l["id"] for l in lines]; v = [voice[i] for i in I]; own = {i: [k for k, c in enumerate(chain) if i in c] for i in I}; seq = [i for k, c in enumerate(chain) for i in c if own.get(i, [None])[0] == k]
    if seq != I: raise ValueError(f"chain does not follow the narration: {[(a, b) for a, b in zip(seq, I) if a != b][:3] or (len(seq), len(I))}")
    lo = [own[i][0] * P + LEAD for i in I]; hi = [(own[i][-1] + 1) * P - TAIL - d for i, d in zip(I, v)]; w = [rest.get(i, 1) for i in I]
    for k, i in enumerate(I):
        if i in at: lo[k], hi[k] = max(lo[k], own[i][1] * P - at[i]), min(hi[k], own[i][1] * P - at[i])
    for k in range(1, len(I)): lo[k] = max(lo[k], lo[k - 1] + v[k - 1] + least)      # what the sentences before and after leave free
    for k in range(len(I) - 2, -1, -1): hi[k] = min(hi[k], hi[k + 1] - v[k] - least)
    if bad := [f"line {i}: {lo[k] - hi[k]:.2f} s too little" for k, i in enumerate(I) if lo[k] > hi[k] + 1e-6]: raise ValueError("; ".join(bad))
    x = [(a + b) / 2 for a, b in zip(lo, hi)]; n = len(I)
    for _ in range(3000):      # every pause as near as possible to its weight
        for k in range(n):
            a = x[k - 1] + v[k - 1] if k else 0; b = x[k + 1] if k + 1 < n else len(chain) * P; p, q = (w[k - 1] if k else .3), (w[k] if k + 1 < n else 2); t = a + (b - a - v[k]) * p / (p + q); x[k] = min(max(t, lo[k], (a + least) if k else 0), hi[k], (b - v[k] - least) if k + 1 < n else hi[k])
    return dict(total=round(len(chain) * P, 3), lines=[{**l, "t0": round(t, 3), "t1": round(t + d, 3)} for l, t, d in zip(lines, x, v)], shots=[dict(n=k + 1, line=c[0], also=list(c[1:]), t0=round(k * P, 3), frames=FULL) for k, c in enumerate(chain)])
