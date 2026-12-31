"""Colour of one film: the correction of every shot (a 3D LUT) and the numbers that say whether it is right.

Lesson of Porto film 9: "make the average grey" read yellow stone as a colour cast and painted clouds pink, a white sky cream and a sunset purple.
So: white balance only from what is really white in the picture, only as far as the edge of an allowed box, blue skies stay blue, nothing is matched by the mean.

cls: "day" daylight outside, "inside", "warm" sunset and dusk, "night", "drawn" a map: its colours are chosen, not corrected."""
import cv2, numpy as np

TAG = "setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"      # said aloud where a file or an encoder leaves it out
BOX = dict(a=(-1.5, 1.5), b=(-5., 5.))      # Lab: where the whites of a daylight shot may sit
BURNT = 4      # % of the corrected picture that is flat white (L over 95). Film 17: the shots the owner called burnt had 5 to 17, all others 3 and less
SKY = (248., 268.)      # Lab hue of a natural blue sky
lab = lambda x: cv2.cvtColor(np.ascontiguousarray(x, np.float32).reshape(1, -1, 3), cv2.COLOR_RGB2LAB)[0]
rgb = lambda x: cv2.cvtColor(np.ascontiguousarray(x, np.float32).reshape(1, -1, 3), cv2.COLOR_LAB2RGB)[0].clip(0, 1)
flat = lambda F: np.concatenate([f[::3, ::3, ::-1].reshape(-1, 3) for f in F]).astype(np.float32) / 255      # BGR pictures to RGB pixels
hue = lambda X: np.degrees(np.arctan2(X[:, 2], X[:, 1])) % 360


def whites(X):
    """clouds, white walls, white shirts: bright and almost without colour"""
    c = np.hypot(X[:, 1], X[:, 2]); w = (X[:, 0] > max(62, np.percentile(X[:, 0], 88))) & (X[:, 0] < 99) & (c < 17); h = hue(X)      # only the brightest eighth
    return w & ~((h > 212) & (h < 290) & (c > 5)) if blue(X).mean() > .06 else w      # under a blue sky the pale strip near the horizon is sky, not white


def honest(X):
    """a cast colours everything: where a good part of the picture is truly grey there is no cast, a cream wall is just cream"""
    return ((np.hypot(X[:, 1], X[:, 2]) < 4.5) & (X[:, 0] > 30) & (X[:, 0] < 98)).mean() > .15


def blue(X): c = np.hypot(X[:, 1], X[:, 2]); h = hue(X); return (h > 212) & (h < 305) & (c > 9) & (X[:, 0] > 45)


def stats(F):
    X = lab(flat(F)); w = whites(X); top = lab(flat([f[:len(f) // 2] for f in F])); s = blue(top); c = np.hypot(X[:, 1], X[:, 2]); q = lambda v, m: round(float(np.median(v[m])), 1) if m.mean() > .025 else None; r = lambda v: round(float(v), 1)
    return dict(L=r(np.median(X[:, 0])), lo=r(np.percentile(X[:, 0], 2)), hi=r(np.percentile(X[:, 0], 98)), C=r(c.mean()), wa=q(X[:, 1], w), wb=q(X[:, 2], w), sky=q(hue(top), s), skyC=q(np.hypot(top[:, 1], top[:, 2]), s), crushed=r((X[:, 0] < 2).mean() * 100), burnt=r((X[:, 0] > 98.5).mean() * 100))


def apply(x, p):
    """x: RGB pixels 0..1, p: the correction"""
    y = np.clip(x ** 2.2 * np.float32(p["wb"]), 0, 1) ** (1 / 2.2); X = lab(y); L = X[:, 0]; t = np.clip((L - p["lo"]) / (p["hi"] - p["lo"]), 0, 1) ** p["gamma"]; N = 2 + 94 * t
    N = N + p["contrast"] * 100 * (t - .5) * (1 - np.abs(2 * t - 1)); N = (1 - p["mix"]) * L + p["mix"] * N; N = np.where(N > 70, 70 + (N - 70) * (p["roof"] - 70) / 30, N); k = np.clip((N + 8) / (L + 8), .6, 1.5) ** .8
    c = np.hypot(X[:, 1], X[:, 2]); h = hue(X); m = np.clip((h - 205) / 20, 0, 1) * np.clip((318 - h) / 20, 0, 1) * np.clip((c - 5) / 9, 0, 1) * np.clip((L - 38) / 18, 0, 1); to = np.clip(h, *SKY); h = h + (to - h) * m * p["sky"]
    c = c * k * p["sat"]; c = np.where(c > 45, 45 + (c - 45) * p["tame"], c); c = c * (1 - p["clean"] * np.clip((30 - N) / 22, 0, 1)); g = np.radians(h); return rgb(np.stack([N, c * np.cos(g), c * np.sin(g)], 1))


def solve(F, cls, **hand):
    """the smallest correction that brings a shot into the family of the film"""
    x = flat(F); p = dict(wb=[1., 1., 1.], lo=0., hi=100., gamma=1., contrast=0., mix=0., sat=1., sky=0., tame=1., clean=0., roof=100.); s = stats(F)
    if cls == "day" and s["wa"] is not None and not honest(lab(x)):
        a, b = np.clip(s["wa"], *BOX["a"]), np.clip(s["wb"], *BOX["b"])
        if (a, b) != (s["wa"], s["wb"]):
            X = lab(x); i = np.median(X[whites(X)], 0); u, v = rgb(np.array([i, [i[0], a, b]])) ** 2.2; g = v / u; p["wb"] = (g / (g @ [.2126, .7152, .0722])).clip(.82, 1.22).round(4).tolist()
    goal = dict(day=50, inside=44, warm=None, night=None).get(cls); L = s["L"]
    if goal: p.update(lo=min(s["lo"], 12) * .7, hi=max(min(s["hi"] + 5, 100), 82), mix=.8, contrast=.05 if s["hi"] - s["lo"] < 75 else 0); m = np.clip((L - p["lo"]) / (p["hi"] - p["lo"]), .06, .95); want = np.clip((L + (.45 if L > 28 else .7) * (goal - L) - 2) / 94, .06, .95); p["gamma"] = float(np.clip(np.log(want) / np.log(m), .5, 1.3))
    if cls == "day": p.update(sky=.6 if s["sky"] is None or 240 <= s["sky"] <= 274 else 1, tame=.8, sat=float(np.clip((13 / max(s["C"], 1)) ** .35, .84, 1.14)))
    if (lab(x)[:, 0] > 96).mean() > .02: p["roof"] = 92.      # a white sky becomes a light grey one instead of a hole in the picture; what is burnt in the source stays limited by steady.BLOWN
    p.update({k: v for k, v in hand.items() if k in p})
    W = whites(lab(x))      # the same white pixels all the way: choosing them again after each step runs away from the truth
    for _ in range(4 if cls == "day" and "wb" not in hand and W.mean() > .025 and not honest(lab(x)) else 0):      # the tone curve moves the whites a little: measure again on the corrected picture
        i = np.median(lab(apply(x[W], p)), 0); a, b = np.clip(i[1], *BOX["a"]), np.clip(i[2], *BOX["b"])
        if abs(a - i[1]) + abs(b - i[2]) < .3: break
        u, v = rgb(np.array([i, [i[0], a, b]])) ** 2.2; g = np.array(p["wb"]) * v / u; p["wb"] = (g / (g @ [.2126, .7152, .0722])).clip(.75, 1.3).tolist()
    return {k: ([round(float(q), 4) for q in v] if isinstance(v, (list, tuple)) else round(float(v), 4)) for k, v in p.items()}


def grade(F, p): return [(apply(f[..., ::-1].reshape(-1, 3).astype(np.float32) / 255, p).reshape(f.shape)[..., ::-1] * 255).round().astype(np.uint8) for f in F]


def burnt(F): return float((lab(flat(F))[:, 0] > 95).mean() * 100)
def lively(F):
    """how colourful the picture is (Hasler and Suesstrunk): a sunny landmark from the air has 22 to 40, a grey zoomed-in map view 14"""
    q = []
    for x in F: b, g, r = (cv2.resize(x, (384, 216), interpolation=cv2.INTER_AREA)[..., i].astype(np.float32) for i in range(3)); u, v = r - g, (r + g) / 2 - b; q.append(float(np.hypot(u.std(), v.std()) + .3 * np.hypot(u.mean(), v.mean())))
    return round(float(np.median(q)), 1)


def mood(F): return [round(float(v), 1) for v in lab(flat(F))[:, 1:].mean(0)]


def cube(p, path, n=33):
    g = np.linspace(0, 1, n, dtype=np.float32); b, G, r = np.meshgrid(g, g, g, indexing="ij"); y = apply(np.stack([r, G, b], -1).reshape(-1, 3), p)
    with open(path, "w") as f: f.write(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(q) for q in y) + "\n")


def cube_filter(s, folder):
    """ffmpeg filter that gives a shot its correction; the cube file is named after its values, so a changed value is a new file"""
    import hashlib, json, os
    from pathlib import Path
    f = Path(folder); f.mkdir(parents=True, exist_ok=True); f = f / f"{hashlib.md5(json.dumps(s['grade'], sort_keys=True).encode()).hexdigest()[:16]}.cube"
    if not f.exists():
        t = f.with_suffix(f".{os.getpid()}"); cube(s["grade"], t)
        try: os.replace(t, f)
        except PermissionError:      # Windows: another process is making the same table at this moment
            t.unlink(missing_ok=True)
            if not f.exists(): raise
    return (f",{TAG}" if s.get("untagged") else "") + ",format=gbrp10le,lut3d=file='" + f.as_posix().replace(":", "\\:") + "':interp=tetrahedral"


def judge(src, film, cls, s=None):
    """faults of one shot. src and film: the same moments before and after the correction"""
    a, b = s or stats(src), stats(film); out = []; X, Y = lab(flat(src)), lab(flat(film)); c0 = np.hypot(X[:, 1], X[:, 2])
    if len(X) == len(Y):
        m = (c0 < 8) & (X[:, 0] > 40) & (X[:, 0] < 98)      # greys, clouds, white walls of the source
        if m.mean() > .03:
            u, v = X[m, 1:].mean(0), Y[m, 1:].mean(0)
            if np.hypot(*v) > np.hypot(*u) + 3.5: out.append(("TINTED", f"the correction colours what was neutral: a {u[0]:+.0f} b {u[1]:+.0f} became a {v[0]:+.0f} b {v[1]:+.0f}"))
        dark = (X[:, 0] < 22) & (c0 < 9)
        if dark.mean() > .1 and np.hypot(*Y[dark, 1:].mean(0)) > np.hypot(*X[dark, 1:].mean(0)) + 5: out.append(("TINTED", "the correction colours the shadows"))
        purple = lambda Z: (hue(Z) > 280) & (hue(Z) < 352) & (np.hypot(Z[:, 1], Z[:, 2]) > 3.5); q = float(((X[:, 0] < 30) & purple(Y) & ~purple(X)).mean())
        if q > .08: out.append(("TINTED", f"shadows turned purple ({q:.0%} of the picture)"))
        T, U = (lab(flat([f[:len(f) // 2] for f in F])) for F in (src, film)); q = float(((T[:, 0] > 60) & (T[:, 1] < 3) & (U[:, 1] > T[:, 1] + 2.5) & (U[:, 1] > 3.5) & (np.hypot(U[:, 1], U[:, 2]) < 22)).mean())
        if cls == "day" and q > .045: out.append(("TINTED", f"clouds or pale sky turned pink ({q:.0%} of the upper half)"))
        k = blue(X) & (hue(X) > 236)      # true blue, not the green-blue of a colour cast
        if cls == "day" and k.mean() > .06 and not (blue(Y)[k].mean() > .6): out.append(("SKY_LOST", f"only {blue(Y)[k].mean():.0%} of the blue sky or water is still blue"))
        T, U = (lab(flat([f[:len(f) // 2] for f in F])) for F in (src, film)); k = (hue(T) > 225) & (hue(T) < 300) & (np.hypot(T[:, 1], T[:, 2]) > 14) & (T[:, 0] > 12)      # a deep blue sky may be darker than `blue` accepts
        if cls == "day" and k.mean() > .12:
            u, v, l = np.median(np.hypot(T[k, 1], T[k, 2])), np.median(np.hypot(U[k, 1], U[k, 2])), np.median(U[k, 0])
            if u > 26 and v < 20 and l < 46: out.append(("SKY_LOST", f"a deep blue sky became slate grey: colour {u:.0f} to {v:.0f} at lightness {l:.0f}, a dark sky needs 20"))
    if cls == "day":
        w = whites(X)      # the pixels that were white in the source, followed into the film
        if len(X) == len(Y) and w.mean() > .025 and not honest(Y):
            u = np.median(Y[w], 0)
            if not (abs(u[1]) <= 3.2 and abs(u[2]) <= 7.5): out.append(("CAST", f"whites are not white: a {u[1]:+.0f} b {u[2]:+.0f}"))
        if b["sky"] is not None and not 240 <= b["sky"] <= 276: out.append(("SKY_COLOUR", f"sky hue {b['sky']:.0f}, natural is 240 to 276"))
        if b["C"] > 24: out.append(("GAUDY", f"colours too strong ({b['C']:.0f})"))
        if not 30 <= b["L"] <= 72: out.append(("EXPOSURE", f"median lightness {b['L']:.0f}, daylight needs 30 to 72"))
    if (q := max(burnt([f]) for f in film)) > BURNT: out.append(("BURNT", f"{q:.0f} % of the picture is burnt white, limit {BURNT}"))
    if cls != "day" and b["hi"] < 45: out.append(("EXPOSURE", f"too dark to read (median {b['L']:.0f}, brightest {b['hi']:.0f})"))
    if b["crushed"] > a["crushed"] + 8 or b["burnt"] > a["burnt"] + 5: out.append(("CLIPPED", f"black {a['crushed']:.0f} to {b['crushed']:.0f} %, burnt {a['burnt']:.0f} to {b['burnt']:.0f} %"))
    return out, b


def jump(x, y):
    """two daylight shots side by side must look like one day"""
    out = []; d = lambda k: abs(x[k] - y[k]) if x[k] is not None and y[k] is not None else 0
    if d("sky") > 20: out.append(f"sky hue {x['sky']:.0f} then {y['sky']:.0f}")
    if d("L") > 30: out.append(f"lightness {x['L']:.0f} then {y['L']:.0f}")
    if d("wb") > 11 or d("wa") > 5: out.append(f"white a {x['wa']:+.0f} b {x['wb']:+.0f} then a {y['wa']:+.0f} b {y['wb']:+.0f}")
    if max(x["C"], y["C"]) > 3 * min(x["C"], y["C"]) and max(x["C"], y["C"]) > 18: out.append(f"colour strength {x['C']:.0f} then {y['C']:.0f}")
    return ", ".join(out)
