"""Quality gate for every film of this channel. A film moves on only when its gate is green. This is the only copy; SKILL.md says how to use and extend it.

    python gate.py pre     <film dir>          before rendering: repeats, order, direction, place, source length, promises, colour
    python gate.py post    <film dir> <film>   after rendering: the finished file, frame by frame, plus viewing sheets
    python gate.py deliver <film dir> <film> <target.mp4>    copies only a film that passed `post` AND was viewed shot by shot

Reads   <film dir>/03_STORY/plan.json (shots, lines), 02_FOOTAGE/rights.json,
        <film dir>/facts.json   what each clip really shows (written after LOOKING at it), see references/files.md
        <film dir>/accept.json  {"CODE 12-13": {"false_alarm": "what is really in the picture", "proof": "<picture inside the film dir>"}}: only soft codes and only when the CHECK is wrong; a real fault is repaired, never explained
        <film dir>/review.json  {"film_md5": ..., "shots": {"1": "ok: ...", ...}} written while viewing _gate/view_*.jpg
Writes  <film dir>/_gate/. Every fault the owner or I find later becomes a new check here plus a case in test_gate.py."""
import difflib, hashlib, json, os, re, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import blend, colour as K, content as Y, frame as W, mark, opening as O, pace, rewind, steady

HERE = Path(__file__).resolve().parent; LOCAL = HERE.parent / "local/python.txt"
VENV = os.environ.get("FILM_QC_PYTHON") or (LOCAL.read_text(encoding="utf-8").strip() if LOCAL.exists() else sys.executable)      # the Python that has torch and open_clip
CLOCK = {"any": None, "day": 0, "sunset": 1, "dusk": 2, "night": 3, "dawn": 4, "morning": 5}      # a night may end in the next morning, never in the day before
HARD = {"OLD_FILM", "HDR", "LOGO", "CUT_AIR", "DULL_AIR", "TURNS_BACK", "SHAKY", "SMEARED", "BURNT", "MOOD_JUMP", "MIXED_LIGHT", "JUMP_OUT", "TOP_CUT", "LONG", "BRIEF", "LINE_SPILLS", "SHORT_SOURCE", "SOURCE_CUT", "BLENDED", "BACKWARDS", "NO_FACTS", "WRONG_PLACE", "TIME_BACK", "DUSK_BACK", "SAME_VIEW", "SAME_SPOT", "NO_VIEW", "STUTTER", "SKIPS", "LIFELESS", "UNEVEN", "DAMAGED", "REUSED_FRAMES", "SAME_INFO", "SAME_VIDEO", "TV", "NO_RIGHTS", "BLACK", "STRAY", "LENGTH", "NOT_THE_PLAN", "LOUDNESS",
        "PROMISE", "WRONG_NUMBER", "TINTED", "SKY_LOST", "CAST", "COLOUR_DRIFT", "COLOUR_TAGS", "NO_GRADE", "EXCUSES", "NO_GAP", "NO_ORIGIN", "NOT_FREE", "DEAD_AIR", "SLOW", "MAPS", "OFF_SUBJECT", "BORDER", "OPENING", "NO_ROUTE", "ROUTE", "HOP", "LIGHT",
        "NO_SET", "SET_SPLIT", "SET_THIN", "SET_ORDER", "SAME_ANGLE", "WHOLE", "FEW_CLOSE", "MANY_AERIAL", "FRAME", "END_HOLD", "PARTS", "AIR", "DOWN", "AWAY", "THING_BACK", "NOT_EVENING", "NIGHT_END", "CONTENT"}
COPIES, ALIVE = .03, .2      # film 15: 4 to 60 % copies looked frozen, sound clips have under 2.5 %; a still bank moved in 11 % of the picture, a calm sunset in 31 %
SPOT = 20      # matching points that prove one camera spot; true repeats of film 15 had 23 to 38, unrelated pairs 17 and less
SAME_BUILD = .5  # layout() from which two pictures alike in content are a repeat to the eye
TURNED = "the camera turns round inside the shot ({}: {:+.0f} then {:+.0f} %/s): it looks like the film is rewound"
MOOD, MOOD_TURN = 14, 21      # distance of the mean colour (Lab a, b) of two neighbours: inside one time of day, and where the day turns to evening. Film 17: the cuts the owner called "not one colour" had 17 to 34, the quiet ones 3 to 13
EXCUSES = 3      # more false alarms than this in one film: the check itself is wrong, repair it
MAXLEN, FPS = 4.9, 30
FULL = round(MAXLEN * FPS)      # every shot is one whole piece: not a frame more, not a frame less
GAP = 4.9      # take a piece, skip a piece: seconds of the source left out between two pieces of one online video
REST, REST_MAX, MEAN_REST, HOOK, HOOK_REST = 3.2, 4.8, 2.6, 30, 2.6      # seconds: longest plain pause, longest pause at a view worth it, average pause, and inside the first 30 s
SHAKE, HELD = steady.CALM, .5      # % of the width the camera wobbles around its own path, roll included. Film 17: every shot the owner called shaking had .28 and more on the finished film, the calm ones .16 and less. HELD: as much as the stabiliser of the renderer can take out without bending the picture; what is left is measured again on the film
KEYS = ("src", "source_in", "speed", "crop", "frames", "untagged")      # what the source measurement depends on
free = lambda t: bool(re.search(r"pexels|pixabay|mixkit|coverr|cc0|cc by|creative commons|public domain|own work", t, re.I)) and not re.search(r"\b(nc|nd|sa)\b|non-?commercial|no-?deriv|share-?alike", t, re.I)      # free to use, to cut and to earn with
load = lambda p, d=None: json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else d
size = lambda f: Path(f).stat().st_size if f and Path(f).is_file() else 0
sig = lambda s: hashlib.md5(json.dumps([s.get(k) for k in KEYS] + [size(s.get("src"))]).encode()).hexdigest()[:16]      # a file made anew under its old name is measured again
stamp = lambda D, *f: hashlib.md5(b"".join(Path(D, x).read_bytes() if Path(D, x).exists() else b"" for x in f) + b"".join(Path(__file__).with_name(x).read_bytes() for x in ("gate.py", "colour.py", "opening.py", "frame.py", "steady.py", "rewind.py"))).hexdigest()
PRE = ("03_STORY/plan.json", "03_STORY/script.json", "facts.json", "accept.json", "02_FOOTAGE/rights.json")


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        while b := f.read(1 << 22): h.update(b)
    return h.hexdigest()


def read(cmd, w, h, ch=1):
    q = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout; n = w * h * ch
    return np.frombuffer(q[:len(q) // n * n], np.uint8).reshape((-1, h, w) + ((3,) if ch == 3 else ()))


def motion(F, fps):
    """camera motion between the given pictures, % of the frame width per second: [pan (+ right), zoom (+ in)]"""
    S = cv2.SIFT_create(700); K = [S.detectAndCompute(f, None) for f in F]; R = []
    for (k1, d1), (k2, d2) in zip(K, K[1:]):
        try:
            m = [p for p, q in cv2.BFMatcher().knnMatch(d1, d2, k=2) if p.distance < .75 * q.distance]
            M, ok = cv2.estimateAffinePartial2D(np.float32([k1[p.queryIdx].pt for p in m]), np.float32([k2[p.trainIdx].pt for p in m]), ransacReprojThreshold=3)
            if ok.sum() < 8: raise ValueError
            R.append([-(M @ np.array([320, 180, 1]) - [320, 180])[0] / 6.4 * fps, (np.hypot(M[0, 0], M[1, 0]) ** fps - 1) * 100])
        except Exception: R.append([None, None])
    return R


def struck(G, j):
    """is the jump after picture j a flash and not a cut? Returns the tiles (6 x 8, True = the same drawing stands there before and after) or None. G: grey pictures 96 x 54 as rows.
    A cannon shot (Burj Khalifa): two pictures far brighter than both neighbours, and most tiles with a drawing come back in their old place. Behind a white flash laid over a cut stands another picture"""
    T = lambda x: x.reshape(6, 9, 8, 12).transpose(0, 2, 1, 3).reshape(48, -1); out = None
    for i in range(max(0, j - 3), j + 1):
        A = T(G[i]); tex = A.std(1) > 6; a = A - A.mean(1, keepdims=True)
        for k in range(max(i + 2, j + 1), min(j + 9, len(G))):
            if tex.sum() < 10 or G[i + 1:k].mean(1).max() - max(G[i].mean(), G[k].mean()) < 40: continue
            B = T(G[k]); b = B - B.mean(1, keepdims=True); ok = tex & ((a * b).sum(1) / np.sqrt((a * a).sum(1) * (b * b).sum(1) + 1e-6) > .8)
            if ok.sum() >= .5 * tex.sum() and (out is None or ok.sum() > out.sum()): out = ok
    return out


def jumps(F):
    """places where the picture changes completely: (hard cuts inside the material, flashes of a shot fired in one unbroken picture)"""
    if len(F) < 3: return [], []
    G = np.array([cv2.resize(f, (96, 54), interpolation=cv2.INTER_AREA) for f in F]).astype(np.float32).reshape(len(F), -1); D = np.abs(np.diff(G, axis=0)).mean(1); m = np.median(D); out = [], []
    for j in np.where(D > max(8, 5 * m))[0]:
        near = np.delete(D[max(0, j - 4):j + 5], j - max(0, j - 4)); r = np.corrcoef(G[j], G[j + 1])[0, 1] if G[j].std() > .01 and G[j + 1].std() > .01 else 0      # a plain white or black picture has no correlation at all
        if r < .7 or r < .97 and D[j] > 8 * max(np.median(near), 1) and D[j] > 4 * near.max(): out[struck(G, j) is not None].append(int(j))      # second case: a jump cut inside one scene, one single spike while the frames around it are calm
    return out


def cuts(F):
    """indices where the picture changes completely (hard cut inside the material)"""
    return jumps(F)[0]


def around(F):
    """the shot in its parts before and after a flash, without the white pictures: smoke hides half of the drawing for the rest of the shot, so sharpness is compared inside each part"""
    out, i = [], 0
    for j in jumps(F)[1]:
        if j + 1 - i > 8: out.append(F[i:j + 1])
        i = j + 3
    return out + [F[i:]] if len(F) - i > 8 or not out else out


def wobble(F, fps):
    """how far the camera shakes around its own smooth path, % of the frame width (steady.py)"""
    return steady.sway(steady.path([cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA) for f in F]), fps)


def lit(F):
    """a shot without its fade to black: in the dark the points to follow disappear and every movement measured there is invented"""
    m = np.array([f[::4, ::4].mean() for f in F]); k = len(F)
    while k > 1 and m[k - 1] < .6 * np.median(m): k -= 1
    return F[:k] if k > 60 else F


def repeated(G):
    """for every step between two pictures: is the second one only a copy (compression noise allowed) while its neighbours move?"""
    d = np.abs(np.diff(np.asarray(G, np.float32), axis=0)).mean((1, 2)); n = len(d); near = [np.percentile(d[max(0, k - 8):k + 9], 75) for k in range(n)]
    w = np.array([d[k] < .3 * min(max(d[max(0, k - 5):k], default=0), max(d[k + 1:k + 6], default=0), near[k]) for k in range(n)], bool)      # movement on both sides: a calm moment after a movement is no copy
    if n:      # held pictures at the start or the end have movement on one side only: there the step must be nearly nothing, a real calm camera still shows its grain
        top = np.percentile(d, 75)
        for order in (range(n), range(n - 1, -1, -1)):
            for k in order:
                if not (d[k] < .2 and d[k] < .15 * top): break
                w[k] = True
    return w


def alive(G, fps):
    """share of the picture that changes within one second; a tripod shot of still water looks like a photograph"""
    g = lambda k: cv2.resize(np.asarray(G[k:k + 3], np.float32).mean(0), (160, 90), interpolation=cv2.INTER_AREA); f = int(fps); ks = [int(x) for x in np.linspace(0, len(G) - f - 4, 4)] if len(G) > f + 4 else []
    return float(np.mean([(np.abs(g(k + f) - g(k)).reshape(9, 10, 16, 10).mean((1, 3)) > 1.5).mean() for k in ks])) if ks else 1.0


def probe(a):
    """what the shot will look like, measured on the source before anything is rendered"""
    s, D = a; c = cv2.VideoCapture(s["src"]); fps, w, h = c.get(5), int(c.get(3)), int(c.get(4)); u, v, k = s["crop"] or (None,) * 3
    if s["crop"]: W = int(k * w); H = W * 9 // 16; x, y = int(u * w), max(0, min(int(v * h), h - H))
    else: W = min(w, h * 16 // 9); H = W * 9 // 16; x, y = (w - W) // 2, (h - H) // 2
    need = s["frames"] / 30 * s["speed"]; pad = min(2 / fps, s["source_in"]); vf = f"{K.TAG + ',' if s.get('untagged') else ''}crop={W}:{H}:{x}:{y},scale=640:360:flags=area"
    cmd = lambda hw: ["ffmpeg", "-v", "error", *(["-hwaccel", "cuda"] if hw else []), "-ss", f"{s['source_in'] - pad:.4f}", "-i", s["src"], "-t", f"{need + pad + 8 / fps:.4f}", "-an", "-fps_mode", "passthrough", "-vf", vf, "-pix_fmt", "bgr24", "-f", "rawvideo", "-"]
    X = read(cmd(1), 640, 360, 3); X = X if len(X) > 2 else read(cmd(0), 640, 360, 3); F = np.array([cv2.cvtColor(x, 6) for x in X]) if len(X) else X; p = round(pad * fps); body = F[p:p + max(2, int(need * fps))]
    if len(body) < 2: return sig(s), dict(have=0, need=need * fps, cuts=[], motion=[], px=W)
    last = p + int(np.ceil((s["frames"] - 1) / 30 * s["speed"] * fps)) + 1; bad = [j for j in cuts(F) if p - 2 < j < last]      # one clean frame is needed on both sides
    t = np.linspace(0, len(body) - 1, 9).round().astype(int); t = np.array([x for x in t if not any(0 <= x - j <= 3 for j in jumps(body)[1])]); out = 8 / (s["frames"] / 30); parts = around(body)      # the white pictures of a cannon shot show nothing: not one of the nine
    for q, i in zip("abc", (.12, .5, .88)): j = int(i * (len(body) - 1)); cv2.imwrite(str(Path(D) / f"{sig(s)}_{q}.jpg"), body[j], [1, 90]); cv2.imwrite(str(Path(D) / f"{sig(s)}_{q}.png"), cv2.resize(X[p + j], (384, 216), interpolation=cv2.INTER_AREA))
    return sig(s), dict(have=int(len(F) - p), need=round(need * fps, 1), cuts=bad, blended=blend.blended(blend.small(blend.with_next(F, p, p + len(body), cuts(F))), max(3, round(.4 * s["speed"] * fps))), motion=motion(body[t], out), px=W, light=round(float(body[::5].mean())), border=border(body), tips=tips(body[t]), shake=wobble(body, fps * s["speed"]), back=rewind.turn(rewind.held(rewind.travel(body, fps * s["speed"]), s.get("stab"))), smear=min(steady.smear([steady.sharp(x) for x in y]) for y in parts), blown=round(max(steady.burnt(x) for y in parts for x in y[::5]), 1), copies=round(float(repeated(body).mean()), 3), skips=round(pace.skips(body), 2), alive=round(alive(body, fps / s["speed"]), 2))


def tip_cut(g):
    """does a narrow thing standing free against the sky (spire, statue, mast) run out of the top edge? Followed downward from the edge: narrow at the top, a sharp edge on both sides.
    Returns 0, or how calm the rest of the upper picture is (1 = plain sky)"""
    g = np.asarray(g, np.float32); run = None
    for y in range(1, 42, 4):
        r = g[y:y + 3].mean(0); w = np.lib.stride_tricks.sliding_window_view(np.pad(r, 45, mode="reflect"), 91); d = np.abs(r - np.median(w, 1)); e = np.abs(r[3:] - r[:-3]); on = np.flatnonzero(d > 9)
        q = [z for z in np.split(on, np.flatnonzero(np.diff(on) > 2) + 1) if len(z) and z[0] >= 4 and z[-1] <= len(r) - 5 and len(z) <= (30 if y < 9 else 60)]
        q = [(z[0], z[-1]) for z in q if d[z].max() > 14 and min(e[max(0, z[0] - 5):z[0] + 3].max(), e[max(0, z[-1] - 5):z[-1] + 3].max()) > 9]
        run = q if run is None else [k for k in q if any(k[0] <= z[1] + 3 and k[1] >= z[0] - 3 for z in run)]
        if not run: return 0.
    return float(np.mean([(np.abs(np.diff(cv2.blur(g[y:y + 4], (3, 4))[1])) < 2.5).mean() for y in (1, 9, 17, 25, 33)]))


ZOOMS = (1, 1.02, 1.04, 1.06, 1.08, 1.1)


def tips(F):
    """for nine pictures of the shot: the smallest zoom of the renderer that cuts the tip off (9 when none does) and how calm the sky is.
    A camera that stands still sees the tip in one place and clouds in nine: the middle value of the nine pictures keeps the building and wipes the clouds away (Burj Khalifa: a gap between racing clouds above the spire was taken for a cut tip)"""
    out = []; low = [np.asarray(g, np.float32)[len(g) * 3 // 5:].ravel() for g in F]
    if len(F) > 4 and min(x.std() for x in low) > 1 and min(np.corrcoef(low[0], x)[0, 1] for x in low[1:]) > .97: F = [np.median(np.asarray(F), 0).astype(np.uint8)] * len(F)
    for g in F:
        h, w = g.shape; out.append(next(([z, round(c, 2)] for z in ZOOMS if (c := tip_cut(g if z == 1 else cv2.resize(cv2.getRectSubPix(g, (int(w / z), int(h / z)), ((w - 1) / 2, (h - 1) / 2)), (640, 360), interpolation=cv2.INTER_AREA)))), [9, 0]))
    return out


def top_cut(s, fact, cut):
    """the top of the landmark stays inside from the first to the last picture. Against plain sky this is measured and needs no label (.97: a wall in front of clouds gives .96); otherwise for the views that facts.json calls whole or that show the spire or the statue"""
    named = fact.get("whole") or not fact.get("inside") and any(w in x.lower() for x in fact.get("shows", ()) for w in ("spire", "statue"))      # inside a building there is no sky: the carved band beside a niche was taken for the tip of the statue (Porto new); question 19 looks at it
    k = len(cut); held = s["stab"][1] if s.get("stab") else 1; return [j for j, (z, calm) in enumerate(cut) if (named or calm >= .97) and z <= .02 + held * (1 + s.get("push", 0) / 100 * s["frames"] / 30 * j / max(1, k - 1))]


def border(F):
    """sides of the picture where the source brings a black edge of its own: dark in every row of every frame, with a normal picture right beside it"""
    F = np.asarray(F)[::5]; e = dict(left=(F[:, :, 0], F[:, :, 5]), right=(F[:, :, -1], F[:, :, -6]), top=(F[:, 0], F[:, 5]), bottom=(F[:, -1], F[:, -6]))
    return [k for k, (a, b) in e.items() if np.percentile(a, 97) < 45 and np.percentile(b, 97) > np.percentile(a, 97) + 70]


def same_view(A, B):
    """matching points that agree on one view: > 45 means the same thing from the same spot"""
    (k1, d1), (k2, d2) = A, B
    if d1 is None or d2 is None or len(k1) < 20 or len(k2) < 20: return 0
    m = [p for p, q in cv2.BFMatcher().knnMatch(d1, d2, k=2) if p.distance < .72 * q.distance]
    if len(m) < 20: return 0
    P, Q = np.float32([k1[p.queryIdx].pt for p in m]), np.float32([k2[p.trainIdx].pt for p in m]); ok = cv2.findHomography(P, Q, cv2.RANSAC, 4)[1]
    if ok is None: return 0
    ok = ok.ravel() > 0; spots = min(len({(int(x // 4), int(y // 4)) for x, y in X[ok]}) for X in (P, Q))
    return int(ok.sum()) if spots >= 8 else spots      # fluted columns: 64 points of one picture all fell on ONE spot of another building (film 21); eight true repeats have 15 to 179 different spots


def views(a):
    f, g = a; r = lambda p: cv2.SIFT_create(900).detectAndCompute(cv2.imread(p, 0), None); G = [r(x) for x in g]; F = [r(x) for x in f]
    return [same_view(x, y) for x in F for y in G]


def join(m, end, s=None):
    """pan and zoom next to the cut: the last (end) or first third of the shot, after the corrections the renderer applies (stab [0, z] = held still, push = slow zoom)"""
    if s and s.get("stab") and s["stab"][0] == 0 and any(x[0] is not None for x in m):
        # held around the middle of the camera's path, but only as far as the margin of the zoom reaches: at both ends of a long path the camera still moves
        step = s["frames"] / 30 / len(m); p = np.cumsum([0] + [(x[0] or 0) * step for x in m]); room = (s["stab"][1] - 1) * 46
        v = np.diff(p + np.clip((p.max() + p.min()) / 2 - p, -room, room)) / step; m = [x if x[0] is None else [float(y), x[1]] for x, y in zip(m, v)]
    m = [x for x in (m[-3:] if end else m[:3]) if x[0] is not None]; v = np.mean(m, 0) if m else np.zeros(2)
    return v + [0, s.get("push", 0)] if s else v


def sharp(a):
    """fine detail against coarse detail in the most detailed parts of the picture, best of the given frames"""
    c = cv2.VideoCapture(a[0]); out = []; cv2.setNumThreads(1)
    for i in a[1]:
        c.set(1, i); g = cv2.resize(cv2.cvtColor(c.read()[1], 6), (1280, 720), interpolation=3).astype(np.float32); b, m = (cv2.GaussianBlur(g, (0, 0), z) for z in (1., 4.)); f, m = (cv2.resize(z, (16, 9), interpolation=3).ravel() for z in ((g - b) ** 2, (b - m) ** 2)); k = m > np.percentile(m, 60)
        out.append(float(np.percentile(np.sqrt(f[k] / (m[k] + 1.5)), 85)))
    return max(out)


def three_drone(q, info, first):
    """after the introduction (first = its number of shots, all drone since the frame of 2026-12-26) never three drone shots in a row; the last shots of the introduction do not count"""
    return q[0] > first and all(info[n]["drone"] for n in q)


def turns(M, q, add, limit=2.5):
    """camera direction across a cut: M = (motion next to the cut in shot a, in shot b)"""
    x, y = M
    if x[0] * y[0] < 0 and min(abs(x[0]), abs(y[0])) > limit: add("PAN_REVERSED", q, f"camera {x[0]:+.0f} then {y[0]:+.0f} %/s")
    if x[1] * y[1] < 0 and min(abs(x[1]), abs(y[1])) > limit: add("ZOOM_REVERSED", q, f"zoom {x[1]:+.0f} then {y[1]:+.0f} %/s")


def analyse(D, S):
    G = D / "_gate"; T = G / "stills"; T.mkdir(parents=True, exist_ok=True); C = load(G / "probe23.json", {}); todo = [s for s in S if sig(s) not in C]
    if todo:
        with ProcessPoolExecutor(6) as e: C.update(e.map(probe, [(s, str(T)) for s in todo]))
        (G / "probe23.json").write_text(json.dumps(C), encoding="utf-8")
    return C


def light(f): return "drawn" if f.get("map") else "inside" if f.get("inside") else {"sunset": "warm", "dusk": "warm", "dawn": "warm", "night": "night"}.get(f.get("time"), "day")


def on(s, line): return line == s["line"] or line in s.get("also", ())      # one shot may carry several short sentences


COUNT = "one two three four five six seven eight nine ten eleven twelve".split()
def numbered(text):
    """things a sentence names by their number: "the number two tram", "tram 2", "line four": [("tram", "2")]"""
    n = rf"(\d+|{'|'.join(COUNT)})"; k = "(tram|bus|train|line|ferry|pier|gate|platform)"; x = text.lower()
    R = [(t, c) for c, t in re.findall(rf"\bnumber {n} {k}\b", x)] + re.findall(rf"\b{k} (?:number )?{n}\b", x)
    return [(t, str(COUNT.index(c) + 1) if c in COUNT else c) for t, c in R]


def facts(FA, s): return {**FA["clips"].get(s["file"], {}), **FA.get("shots", {}).get(str(s["n"]), {})}


def stills(D, s): return [cv2.imread(str(Path(D) / "_gate/stills" / f"{sig(s)}_{q}.png")) for q in "abc"]


def crop_fits(s):
    """does the 16:9 crop [left, top, width part] stay inside the source picture"""
    if not s.get("crop") or not s.get("source_size"): return True
    (u, v, k), (w, h) = s["crop"], s["source_size"]; return u + k <= 1.001 and int(k * w) * 9 // 16 <= h


def grades(D, S):
    """the correction of every shot, solved from its own source; <film dir>/colour.json {"file": {...}} overrides single values chosen by eye"""
    D = Path(D); FA = load(D / "facts.json"); H = load(D / "colour.json", {})
    if bad := [f"shot {s['n']} {s['file']}: crop {s['crop']} is taller or wider than the picture, largest width part {min(1 - s['crop'][0], s['source_size'][1] * 16 / 9 / s['source_size'][0]):.3f}" for s in S if not crop_fits(s)]: raise SystemExit("\n".join(bad))
    analyse(D, S)
    for s in S: s["grade"] = K.solve(stills(D, s), light(facts(FA, s)), **H.get(s["file"], {}))
    return S


def glow(q):
    """how much daylight is left: the brightest tenth of the upper half of the corrected picture (what the viewer gets), best of its pictures"""
    return max(float(np.percentile(cv2.cvtColor(x[:x.shape[0] // 2], cv2.COLOR_BGR2LAB)[..., 0], 90)) / 2.55 for x in q)


def colours(D, S, FA):
    """what the corrected shots will look like, before rendering: {n: (light, faults, numbers, brightness of the first and the last picture)}"""
    out = {}
    for s in S:
        a, c = stills(D, s), light(facts(FA, s)); z = K.grade(a, s["grade"]) if s.get("grade") else None; out[s["n"]] = (c, *no_sky(facts(FA, s), *K.judge(a, z, c)), [float(cv2.cvtColor(x, 6).mean()) for x in (z[0], z[-1])], glow(z) if facts(FA, s).get("time") == "dusk" else None, W.light(z), K.mood(z), K.lively(z)) if z else (c, [("NO_GRADE", "no colour correction recorded in the plan")], None, None)
        out[s["n"]] = (c, out[s["n"]][1] + old_film(a), *out[s["n"]][2:])
        if z and c == "day" and not facts(FA, s).get("down"): out[s["n"]] = (c, out[s["n"]][1] + near_cyan(K.stats(z)), *out[s["n"]][2:])
    return out


def old_film(F):
    """owner, 2026-12-29: no old films. A black and white picture has no colour anywhere (98 of 100 points under 2; films of 1898 to 1906 have .1, the greyest colour clip 4.8)"""
    x = K.lab(K.flat(F)); c = float(np.percentile(np.hypot(x[:, 1], x[:, 2]), 98)); return [("OLD_FILM", "black and white picture: the owner wants no old films, show the place as it is today")] if c < 2 else []


def no_sky(fact, faults, stats):
    """facts.json `down`: the lens looks straight down, there is no sky in the picture. Bluish paving in the shade is not a sky of the wrong colour (Statue of Liberty: star fort from above)"""
    if fact.get("no_white"): faults, stats = [x for x in faults if x[0] != "CAST"], {**stats, "wa": None, "wb": None} if stats else stats      # `no_white`: the only pale thing is green copper in the sun
    if not fact.get("down"): return faults, stats
    return [x for x in faults if x[0] not in ("SKY_COLOUR", "SKY_LOST")], {**stats, "sky": None} if stats else stats


def near_cyan(b):
    """the finished film shows a blue 0 to 9 degrees greener than the forecast, a pale blue (a road, haze) the most: film 18, 16 shots measured. So gate 1 keeps that distance from the limit of 240"""
    top = 249 if (b.get("skyC") or 0) < 18 else 243
    return [("SKY_COLOUR", f"sky or road hue {b['sky']:.0f}: the finished film will be up to {top - 240} lower, at least {top} wanted: less green, more blue")] if b.get("sky") and 240 <= b["sky"] < top else []


def colour_faults(S, Q, add):
    for s in S:
        for c, t in Q[s["n"]][1]: add(c, [s["n"]], t)
    for a, b in zip(S, S[1:]):
        x, y = Q[a["n"]], Q[b["n"]]
        if x[0] == y[0] == "day" and x[2] and y[2] and (t := K.jump(x[2], y[2])): add("COLOUR_JUMP", [a["n"], b["n"]], t)
        if len(x) > 3 and x[3] and y[3] and abs(x[3][1] - y[3][0]) > 88: add("BRIGHT_JUMP", [a["n"], b["n"]], f"hard jump in brightness, {x[3][1]:.0f} to {y[3][0]:.0f}")      # forecast of the check on the finished film (90)


def mood_faults(S, FA, M):
    """Pictures side by side have to feel like one light, also where no rule of `jump` applies (haze, gold, dusk). M = {n: mean a, b of the corrected picture}. Indoor shots are left out: a lamp is a lamp"""
    out = []; fact = {s["n"]: facts(FA, s) for s in S}; q = [s["n"] for s in S if s["n"] in M and light(fact[s["n"]]) not in ("inside", "drawn")]
    for a, b in zip(q, q[1:]):
        same = fact[a].get("time") == fact[b].get("time"); d = float(np.hypot(*np.subtract(M[a], M[b])))
        if b == a + 1 and d > (top := MOOD if same else MOOD_TURN): out.append(("MOOD_JUMP", (a, b), f"the colour of the light jumps by {d:.0f} (limit {top}): " + " then ".join("a %+.0f b %+.0f" % tuple(M[n]) for n in (a, b))))
    air = [n for n in q if n <= FA.get("opening", 0)]
    if air and (d := max(M[n][1] for n in air) - min(M[n][1] for n in air)) > MOOD: out.append(("MIXED_LIGHT", tuple(air), f"the introduction mixes warm and cold pictures: b from {min(M[n][1] for n in air):+.0f} to {max(M[n][1] for n in air):+.0f}, limit {MOOD}"))
    return out


def dusk_faults(S, Q, add):
    """between two dusk shots the sky may only get darker"""
    low = None
    for s in S:
        v = Q[s["n"]][4] if len(Q[s["n"]]) > 4 else None
        if v is None: continue
        if low and v > low[1] + 15: add("DUSK_BACK", [low[0], s["n"]], f"evening gets lighter again, {low[1]:.0f} to {v:.0f}")
        elif not low or v < low[1]: low = (s["n"], v)


def layout(A, B):
    """do two shots put light and dark in the same places? best match of the blurred pictures, small shifts allowed; true repeats of films 9 and 15 had .54 to 1, different views of one thing .47 and less"""
    small = lambda x: cv2.GaussianBlur(cv2.resize(cv2.imdecode(np.fromfile(x, np.uint8), 0), (64, 36), interpolation=3), (0, 0), 1.2).astype(np.float32); wide = lambda x: cv2.copyMakeBorder(x, 4, 4, 7, 7, cv2.BORDER_REFLECT)
    A = [wide(small(x)) for x in A if Path(x).exists()]; B = [small(x) for x in B if Path(x).exists()]
    return max((float(cv2.matchTemplate(x, y, cv2.TM_CCOEFF_NORMED).max()) for x in A for y in B), default=1)


def likeness(content, place):
    """CLIP calls nearly every two pictures of ONE landmark alike (day wall and night wall: .90). A viewer sees a repeat when the picture is also built the same way."""
    return content if content < .88 or place >= SAME_BUILD else .87


def pictures(D, S):
    """for every pair of shots: likeness of content (CLIP) and points of one identical view (SIFT)"""
    G = D / "_gate"; T = G / "now"; shutil.rmtree(T, ignore_errors=True); T.mkdir(); n = len(S)
    for s in S:
        for q in "abc":
            f = G / "stills" / f"{sig(s)}_{q}.jpg"
            if f.exists(): shutil.copy(f, T / f"{s['n']:03d}_{q}.jpg")
    subprocess.run([VENV, str(Path(__file__).with_name("clipvec.py")), str(T), str(G / "clip.npy")], check=True, stderr=subprocess.DEVNULL)
    names = sorted(x.stem for x in T.glob("*.jpg")); E = np.load(G / "clip.npy"); own = np.array([int(x[:3]) for x in names]); L = E @ E.T; P = {}
    for a in range(1, n + 1):
        for b in range(a + 1, n + 1): P[a, b] = float(L[np.ix_(own == a, own == b)].max()) if (own == a).any() and (own == b).any() else 0
    look = [k for k, v in P.items() if v > .8]; f = lambda n: [str(T / f"{n:03d}_{q}.jpg") for q in "abc"]
    with ProcessPoolExecutor(6) as e: V = dict(zip(look, map(max, e.map(views, [(f(a), f(b)) for a, b in look], chunksize=8))))
    return {k: likeness(v, layout(f(k[0]), f(k[1])) if v >= .88 else 0) for k, v in P.items()}, V


def video_id(s, R):
    u = R.get(s["clip"], {}).get("url", ""); m = re.search(r"v=([\w-]{11})|/video/(?:[\w-]*?)(\d{5,})", u); return (m[1] or m[2]) if m else s["src"]


LIGHTS = ("gold", "blue", "grey", "sunset", "dusk", "night", "morning")      # what the sky does; "none" when no sky and no sunlight tell it, "inside" indoors
def route(S, N, FA):
    """The film is one walk. facts.json: route = the stages in order, and for every clip `zone` (one of the stages) and `light`. Nothing here can be accepted."""
    fact = {s["n"]: facts(FA, s) for s in S}; R = FA.get("route") or []; q = [s["n"] for s in S if s["n"] > FA.get("opening", 3)]; out = []
    if len(R) < 3 or len(set(R)) < len(R): return [("NO_ROUTE", (0,), "write in facts.json the stages of the walk in order, each once, at least three")]
    if bad := [n for n in q if fact[n].get("zone") not in R or fact[n].get("light") not in (*LIGHTS, "none", "inside")]: return [("NO_ROUTE", tuple(bad), "zone or light not written, or not one of the allowed words")]
    at = {n: R.index(fact[n]["zone"]) for n in q}
    for a, b in zip(q, q[1:]):
        if at[b] < at[a]: out.append(("ROUTE", (a, b), f"the walk goes back from '{R[at[a]]}' to '{R[at[b]]}'"))
    runs = []; [runs[-1].append(n) if runs and at[runs[-1][-1]] == at[n] else runs.append([n]) for n in q]
    for r in runs:
        if len(r) < 2: out.append(("HOP", (r[0],), f"one single shot at '{R[at[r[0]]]}': the viewer jumps there and away again"))
        sky = [(n, fact[n]["light"]) for n in r if fact[n]["light"] not in ("none", "inside")]
        for (a, x), (b, y) in zip(sky, sky[1:]):
            if x != y: out.append(("LIGHT", (a, b), f"{x} light turns {y} inside one stage '{R[at[a]]}'"))
    sky = [(n, fact[n]["light"]) for n in q if fact[n]["light"] not in ("none", "inside")]; seen = []; [seen.append(x) for _, x in sky if not seen or seen[-1] != x]
    for x in {x for x in seen if seen.count(x) > 1} - {"blue", "grey"}: out.append(("LIGHT", tuple(n for n, y in sky if y == x), f"{x} light comes back after it was gone: the day jumps"))      # clouds may come and go between two stages, a low sun may not
    return out


SIZE = {"toàn": 0, "wide": 0, "trung": 1, "medium": 1, "cận": 2, "close": 2}
WHOLE_AIR, LIVELY = .85, 18      # share of the source picture an introduction shot keeps, least colourfulness


def air_faults(S, FA, V):
    """The introduction shows the most beautiful pictures from the air. A piece cut out of a flight looks like a satellite map: no horizon, no movement felt, grey and soft. V = {n: colourfulness of the corrected picture}"""
    out = []
    for s in S:
        n = s["n"]; k = (s.get("crop") or [0, 0, 1])[2]
        if n > FA.get("opening", 3): continue
        if k < WHOLE_AIR: out.append(("CUT_AIR", (n,), f"only {k:.0%} of the drone picture is used, at least {WHOLE_AIR:.0%}: show the whole flight or take another one"))
        if n in V and V[n] < LIVELY: out.append(("DULL_AIR", (n,), f"grey picture in the introduction ({V[n]:.0f}, at least {LIVELY}): take a sunnier flight"))
    return out


SIDES, HEIGHTS = ("front", "back", "left", "right", "top", "low"), ("aerial", "elevated", "eye", "ground")
WHOLE, CLOSE, AERIAL, HOLD = .34, .2, .45, (5, 10)      # share of shots with the whole landmark, of close-ups, of aerials; seconds of picture after the last word


def coverage(S, N, FA, lines):
    """The owner's plan (GIAO AN RAW): the WHOLE film is one frame, far to near and day to night, and inside it every subject is used up:
    wide, medium, close, from changing angles. The parts of the road are checked in frame.py. For every shot after the opening facts.json has `set` (the subject), `side`, `height` and, when the whole landmark is seen, `whole`"""
    fact = {s["n"]: facts(FA, s) for s in S}; size = {x["no"]: SIZE.get(x["size"].lower()) for x in N}; q = [s["n"] for s in S if s["n"] > FA.get("opening", 3)]; out = []; far = {x["no"]: W.level(x["size"], fact.get(x["no"], {})) for x in N}      # the whole landmark from the air and a wide view from the ground are two distances
    if bad := [n for n in q if not fact[n].get("set") or fact[n].get("side") not in SIDES or fact[n].get("height") not in HEIGHTS or size.get(n) is None]: return [("NO_SET", tuple(bad), "subject (set), side, height or size not written, or not one of the allowed words")]
    runs = []; [runs[-1].append(n) if runs and fact[runs[-1][-1]]["set"] == fact[n]["set"] else runs.append([n]) for n in q]; seen = {}
    for r in runs:
        name = fact[r[0]]["set"]; z = [size[n] for n in r]
        if name in seen: out.append(("SET_SPLIT", (*seen[name], *r), f"'{name}' was left and comes back: finish one subject, then go to the next"))
        seen[name] = r
        if len(r) < 2 or len({far[n] for n in r}) < 2: out.append(("SET_THIN", tuple(r), f"'{name}' has {'one shot' if len(r) < 2 else 'one shot size'}: show it wide, medium, close"))
        elif len(r) > 2 and 2 not in z: out.append(("SET_THIN", tuple(r), f"'{name}' has {len(r)} shots and no close-up"))
        d = [x for x in (b - a for a, b in zip(z, z[1:])) if x]; turn = sum(a * b < 0 for a, b in zip(d, d[1:]))
        if turn > 1: out.append(("SET_ORDER", tuple(r), f"'{name}' jumps between near and far {turn} times: go one way, turn at most once"))
    for a, b in zip(q, q[1:]):
        if (size[a], fact[a]["side"], fact[a]["height"]) == (size[b], fact[b]["side"], fact[b]["height"]): out.append(("SAME_ANGLE", (a, b), "same size, same side, same height as the shot before"))
    w = [n for n in q if fact[n].get("whole")]; share = lambda x: len(x) / max(1, len(q))
    if share(w) > WHOLE: out.append(("WHOLE", tuple(w), f"the whole landmark fills {share(w):.0%} of the shots, limit {WHOLE:.0%}: show its parts"))
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        if {a, b, c, d} <= set(w): out.append(("WHOLE", (a, b, c, d), "the whole landmark four times in a row"))
    if share([n for n in q if size[n] == 2]) < CLOSE: out.append(("FEW_CLOSE", (0,), f"close-ups are {share([n for n in q if size[n] == 2]):.0%} of the film, at least {CLOSE:.0%}"))
    if share(h := [n for n in q if fact[n]["height"] == "aerial"]) > AERIAL: out.append(("MANY_AERIAL", tuple(h), f"aerials are {share(h):.0%}, limit {AERIAL:.0%}"))
    if len(q) >= 12:      # the frame over the whole film
        for k in range(4):
            part = q[len(q) * k // 4:len(q) * (k + 1) // 4]
            if gone := {0, 1, 2} - {size[n] for n in part}: out.append(("FRAME", (part[0], part[-1]), f"quarter {k + 1} of the film has no {'/'.join(('wide', 'medium', 'close')[x] for x in sorted(gone))} shot"))
        if len(u := {fact[n]["side"] for n in q}) < 5: out.append(("FRAME", (0,), f"only {len(u)} of 6 sides used in the whole film: {', '.join(sorted(u))}"))
        if size[q[-1]]: out.append(("FRAME", (q[-1],), "the journey has to end wide"))
    if lines and not HOLD[0] <= (e := S[-1]["t0"] + S[-1]["frames"] / FPS - lines[-1]["t1"]) <= HOLD[1]: out.append(("END_HOLD", (S[-1]["n"],), f"picture runs {e:.1f} s after the last word, {HOLD[0]} to {HOLD[1]} wanted"))
    return out


def elsewhere(E, lines, S):
    """an approved sentence may itself leave the landmark ("here he is, a few streets away"). facts.json: {"words": the exact words, "lines": [lines told there]}. Returns (shots that may be away, what is wrong)"""
    if not E: return set(), None
    ids = [l["id"] for l in lines]; told = [i for i, l in enumerate(lines) if E["words"].lower() in l["text"].lower()]
    if not told: return set(), f"elsewhere: the narration never says \"{E['words']}\""
    q = sorted(ids.index(x) for x in E["lines"])
    if q != list(range(q[0], q[-1] + 1)) or not 0 <= q[0] - told[0] <= 1: return set(), f"elsewhere: lines {', '.join(E['lines'])} do not follow the sentence that says \"{E['words']}\""
    return {s["n"] for s in S if any(x in E["lines"] for x in (s["line"], *s.get("also", ())))}, None
def story(S, N, FA, R, P, V, C, lines, Q=None):
    """all rules that need the plan only. Returns [(code, shots, text)]"""
    out = []; add = lambda c, n, t: out.append((c, tuple(n), t)); fact = {s["n"]: facts(FA, s) for s in S}; info = {x["no"]: x for x in N}
    for s in S:
        n = s["n"]; d = s["frames"] / 30; f = fact[n]; c = C[sig(s)]; m = [x[0] for x in c["motion"] if x[0] is not None]
        if s["frames"] > FULL: add("LONG", [n], f"{d:.2f} s, a shot is {MAXLEN} s")
        if s["frames"] < FULL: add("BRIEF", [n], f"{d:.2f} s, a shot is {MAXLEN} s: let it run on, the rest is a pause in the narration")
        if c["have"] < c["need"] - .5: add("SHORT_SOURCE", [n], f"source has {c['have']} frames, needs {c['need']}")
        if z := top_cut(s, f, c.get("tips", ())): add("TOP_CUT", [n], f"the top of the landmark is cut off by the edge in {len(z)} of 9 pictures: another piece, crop or less zoom")
        if c.get("skips", 0) > .15: add("SKIPS", [n], f"{c['skips']:.0%} of the steps follow a rhythm of left-out pictures, the movement ticks: repair the clip with pace.py")
        if c.get("copies", 0) > COPIES: add("STUTTER", [n], f"{c['copies']:.0%} of the source pictures are copies, the motion jerks: repair the clip with even.py")
        if c.get("alive", 1) < ALIVE: add("LIFELESS", [n], f"only {c['alive']:.0%} of the picture moves: it looks like a photograph")
        if c["cuts"]: add("SOURCE_CUT", [n], f"the source itself cuts inside the piece (frame {c['cuts'][:3]})")
        if c.get("border"): add("BORDER", [n], f"black edge of the source at the {', '.join(c['border'])}: crop it away")
        if s["speed"] <= 0 or f.get("backwards"): add("BACKWARDS", [n], "clip runs backwards")
        elif s["speed"] < .3 or s["speed"] > 1.05: add("SPEED", [n], f"speed {s['speed']}")
        if m and max(map(abs, m)) > 28 and max(map(abs, m)) > 3 * np.median(np.abs(m)) + 5: add("WHIP", [n], f"camera jerks ({max(map(abs, m)):.0f} %/s)")
        if c.get("blended"): add("BLENDED", [n], blend.SAYS.format(" and ".join(c["blended"])))
        if c.get("back"): add("TURNS_BACK", [n], TURNED.format(*c["back"]))
        if c.get("shake", 0) > (top := HELD if s.get("stab") else SHAKE): add("SHAKY", [n], f"the source shakes ({c['shake']:.2f} %, limit {top}{' with the stabiliser' * bool(s.get('stab'))}): look for a calm piece with steady.py")
        if c.get("smear", 1) < steady.SMEAR: add("SMEARED", [n], f"the picture goes soft and sharp again with the shaking ({c['smear']:.2f}, limit {steady.SMEAR})")
        if c.get("blown", 0) > steady.BLOWN: add("BURNT", [n], f"{c['blown']:.0f} % of the source picture is burnt out, limit {steady.BLOWN:.0f}: no correction brings it back, crop or take another piece")
        if c["px"] < 760: add("SOFT", [n], f"only {c['px']} source pixels across")
        if not R.get(s["clip"], {}).get("license_url"): add("NO_RIGHTS", [n], "no licence record")
        elif not free(R[s["clip"]].get("license", "")): add("NOT_FREE", [n], f"licence is not a free one: {R[s['clip']].get('license') or 'not named'}")
        if not f.get("place") or not f.get("time") or not f.get("proof"): add("NO_FACTS", [n], f"{s['file']}: place, time or proof not recorded"); continue
        need = [p for l in (s["line"], *s.get("also", ())) for p in FA["need"].get(l, FA["need"]["*"])]
        if f["place"] not in need: add("WRONG_PLACE", [n], f"line {s['line']} needs {'/'.join(need)}, clip shows {f['place']}")
        if f.get("tv"): add("TV", [n], "TV or news footage")
        if f.get("logo") and (w := mark.why_not(f["logo"], s.get("crop"), R.get(s["clip"], {}))): add("LOGO", [n], w)
        if f["proof"] == "title": add("PLACE_UNPROVEN", [n], f"{s['file']}: place known from the clip title only")
    for l, must in FA.get("must", {}).items():      # what the sentence promises has to be in the picture
        q = [s["n"] for s in S if on(s, l)]; seen = {x for n in q for x in fact[n].get("shows", [])}
        if q and (gone := [m for m in must if m not in seen]): add("PROMISE", q, f"line {l} speaks of {', '.join(gone)}: no shot shows it")
        if q and (bad := [(t, k, fact[n].get("reads")) for t, k in numbered(next((x["text"] for x in lines if x["id"] == l), "")) for n in q if t in fact[n].get("shows", []) and k not in re.findall(r"\d+", str(fact[n].get("reads", "")))]): add("WRONG_NUMBER", q, "; ".join(f"line {l} says {t} number {k}, the sign in the picture reads {r or 'nothing that was written down (facts: reads)'}" for t, k, r in bad))
    if one := FA.get("landmark"):      # one film, one landmark
        off = [s["n"] for s in S if one not in fact[s["n"]].get("shows", [])]; away, why = elsewhere(FA.get("elsewhere"), lines, S)
        if why: add("OFF_SUBJECT", off or [S[0]["n"]], why)
        if bad := [n for n in off if n not in away]: add("OFF_SUBJECT", bad, f"the film is about {one}: it is not in the picture")
        elif len(off) > .2 * len(S): add("OFF_SUBJECT", off, f"{len(off)} of {len(S)} shots are away from {one}: at most a fifth of the film, also when the narration says so")
    for l in lines:      # a sentence may end before its pictures, never after them
        q = [s for s in S if on(s, l["id"])]
        if q and (l["t0"] < q[0]["t0"] - .05 or l["t1"] > q[-1]["t0"] + q[-1]["frames"] / FPS + .05): add("LINE_SPILLS", [s["n"] for s in q], f"line {l['id']} is spoken {l['t0']:.1f}-{l['t1']:.1f} s, its pictures run {q[0]['t0']:.1f}-{q[-1]['t0'] + q[-1]['frames'] / FPS:.1f} s")
    rest = [(a["id"], b["t0"] - a["t1"], a["t1"]) for a, b in zip(lines, lines[1:])]; shot = lambda t: next((s["n"] for s in S if t < s["t0"] + s["frames"] / FPS), S[-1]["n"])
    for l, d, t in rest:      # a pause belongs to a view worth looking at; everywhere else it is dead air
        if d > (top := REST_MAX if l in FA.get("rest", {}) else HOOK_REST if t < HOOK else REST) + .02: add("DEAD_AIR", [shot(t)], f"{d:.1f} s of silence after line {l}, limit {top}")
    if rest and (m := np.mean([d for _, d, _ in rest])) > MEAN_REST: add("SLOW", [0], f"average pause {m:.1f} s, limit {MEAN_REST}")
    if len(h := [s["n"] for s in S if fact[s["n"]].get("map")]) > 2: add("MAPS", h, "at most two maps in one film")
    if Q: colour_faults(S, Q, add); dusk_faults(S, Q, add)
    clock = [(s["n"], CLOCK[fact[s["n"]].get("time", "any")]) for s in S]; high = (0, 0)
    for n, t in clock:
        if t is None: continue
        if t < high[1]: add("TIME_BACK", [high[0], n], "time of day runs backwards")
        else: high = (n, t)
    for g, r in FA.get("scenes", {}).items():
        h = [s["n"] for s in S if r["lines"][0] <= s["line"] <= r["lines"][1]]; q = {fact[n].get("season", "summer") for n in h} - {"any"}
        if len(q) > 1: add("SEASON", [n for n in h if fact[n].get("season", "summer") not in ("any", r.get("season", "summer"))], f"scene '{g}' mixes {'/'.join(sorted(q))} clothes")
        q = {fact[n].get("spot") for n in h} - {None}
        if r.get("spot") and q - {r["spot"]}: add("SCENE_BROKEN", [n for n in h if fact[n].get("spot") not in (None, r["spot"])], f"scene '{g}' leaves {r['spot']}")
    for a, b in zip(S, S[1:]):
        q = [a["n"], b["n"]]; turns((join(C[sig(a)]["motion"], 1, a), join(C[sig(b)]["motion"], 0, b)), q, add, 2)      # stricter than on the film: the source is only a forecast
        if video_id(a, R) == video_id(b, R): add("SAME_VIDEO", q, "two pieces of one video side by side")
    for k in range(len(S) - 2):
        q = [S[k + j]["n"] for j in range(3)]; z = [info[n] for n in q]
        if len({i["group"] for i in z}) == 1: add("THREE_ALIKE", q, f"three shots about '{z[0]['group']}' in a row")
        if three_drone(q, info, FA.get("opening", 4)): add("THREE_DRONE", q, "three drone shots in a row")
        if k < len(S) - 3 and len({W.level(info[S[k + j]["n"]]["size"], fact[S[k + j]["n"]]) for j in range(4)}) == 1 and q[0] > FA.get("opening", 4): add("SAME_SIZE", q + [S[k + 3]["n"]], f"four '{z[0]['size']}' shots in a row")
    if any("view" in f for f in fact.values()):
        spots = {}
        for n, f in fact.items():
            if f.get("view"): spots.setdefault(f["view"].strip().lower(), []).append(n)
            else: add("NO_VIEW", [n], "write in facts.json where the camera stands and what it faces")
        for k, h in spots.items():
            if len(h) > 1: add("SAME_SPOT", h, f"one camera position twice: {k}")
    else: add("NO_VIEW", [S[0]["n"]], "no shot has a view (camera position and direction) in facts.json")
    for i, a in enumerate(S):
        for b in S[i + 1:]:
            q = (a["n"], b["n"]); s0, s1 = a["source_in"], b["source_in"]; e = lambda s: s["source_in"] + s["frames"] / 30 * s["speed"]; t = difflib.SequenceMatcher(None, info[q[0]]["info"].lower(), info[q[1]]["info"].lower()).ratio()
            if a["src"] == b["src"] and max(s0, s1) < min(e(a), e(b)): add("REUSED_FRAMES", q, "the same seconds of footage twice")
            if t > .8: add("SAME_INFO", q, f"both shots say: {info[q[0]]['info']}")
            if V.get(q, 0) >= SPOT: add("SAME_VIEW", q, f"same thing from the same spot ({V[q]} matching points)")
            elif P[q] >= .88: add("LOOKALIKE", q, f"pictures look alike ({P[q]:.2f})")
    online = {}; [online.setdefault(video_id(s, R), []).append(s) for s in S if re.search("youtu", R.get(s["clip"], {}).get("url", ""))]
    for q in (q for q in online.values() if len(q) > 1):
        if none := [s["n"] for s in q if "origin" not in fact[s["n"]]]: add("NO_ORIGIN", none, "several pieces of one video: write in facts.json at which second of the video each file begins"); continue
        q = sorted((fact[s["n"]]["origin"] + s["source_in"], s["frames"] / 30 * s["speed"], s["n"]) for s in q)
        for (t0, d, a), (t1, _, b) in zip(q, q[1:]):
            if t1 < t0 + d: add("REUSED_FRAMES", sorted((a, b)), "the same seconds of one video twice, in two files")
            elif t1 - t0 < MAXLEN + GAP: add("NO_GAP", sorted((a, b)), f"pieces begin {t1 - t0:.1f} s apart in the video: a full piece of {MAXLEN} s and a skipped {GAP} s need {MAXLEN + GAP:.1f}")
    for sub, top in FA.get("limits", {}).items():
        h = [s["n"] for s in S if sub in fact[s["n"]].get("shows", [])]; runs = [h[0]] if h else []; [runs.append(y) for x, y in zip(h, h[1:]) if y - x > 2]
        if len(runs) > top: add("SUBJECT_BACK", h, f"'{sub}' comes back {len(runs)} separate times, limit {top}")
    return out


def tags(film):
    k = ("color_range", "color_space", "color_transfer", "color_primaries"); t = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=" + ",".join(k), "-of", "json", str(film)], stdout=-1).stdout)["streams"][0]; return [t.get(x) for x in k]


def hdr(src):
    """a source in HDR (PQ or HLG): shown without tone mapping it is grey and flat, and no correction of the plan brings the true colours back"""
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", str(src)], stdout=-1, text=True).stdout.strip().strip(",") in ("smpte2084", "arib-std-b67")


def false_alarm(D, x):
    """owner 2026-12-29: "a fault has to be repaired before the film is handed over". A reason is not enough: only a mistake of the check itself, with the picture that proves it"""
    return isinstance(x, dict) and len(str(x.get("false_alarm", ""))) > 12 and bool(x.get("proof")) and (D / x["proof"]).is_file()


def settle(D, found, name):
    """split into blocking and proven false alarms, print, save"""
    ok = load(D / "accept.json", {}); key = lambda c, n: f"{c} {'-'.join(map(str, n))}"; block, passed = [], []
    for c, n, t in found: (passed if c not in HARD and false_alarm(D, ok.get(key(c, n))) else block).append((c, n, t))
    if len(passed) > EXCUSES: block.append(("EXCUSES", (0,), f"{len(passed)} false alarms, limit {EXCUSES}: repair the check"))
    old = [k for k in ok if k not in {key(c, n) for c, n, _ in found} and k.split()[0] in SOFT[name]]
    for c, n, t in block: print("BLOCK ", key(c, n), "|", t, "| a reason does not count, repair the shot" if key(c, n) in ok else "")
    for c, n, t in passed: print("accept", key(c, n), "|", ok[key(c, n)])
    if old: print("accept.json entries no longer needed:", old)
    print(f"{name.upper()}: {'PASS' if not block else f'{len(block)} BLOCKING'}, {len(passed)} accepted"); return not block, [[key(c, n), t, ok[key(c, n)]] for c, n, t in passed]


SOFT = {"pre": {"SPEED", "WHIP", "SOFT", "PLACE_UNPROVEN", "SEASON", "SCENE_BROKEN", "PAN_REVERSED", "ZOOM_REVERSED", "THREE_ALIKE", "THREE_DRONE", "SAME_SIZE", "LOOKALIKE", "SUBJECT_BACK", "SKY_COLOUR", "GAUDY", "EXPOSURE", "CLIPPED", "COLOUR_JUMP", "BRIGHT_JUMP"}, "post": {"BLURRY", "SKY_COLOUR", "GAUDY", "EXPOSURE", "COLOUR_JUMP", "FROZEN", "SOFT_CUT", "BRIGHT_JUMP", "PAN_REVERSED", "ZOOM_REVERSED"}}


def pre(D):
    PL = load(D / "03_STORY/plan.json"); S = PL["shots"]; N = load(next(D.glob("story*.json")))["shots"]; FA = load(D / "facts.json", {"clips": {}, "need": {"*": []}}); R = load(D / "02_FOOTAGE/rights.json", {}); C = analyse(D, S); P, V = pictures(D, S)
    L = load(D / "03_STORY/script.json", {}).get("lines", []); part = {l["id"]: l.get("part") for l in L}; FA["opening"] = max(O.SHOTS, sum(part.get(s["line"]) == "air" for s in S)); Q = colours(D, S, FA)      # the opening is as long as the introduction from the air
    found = Y.script(load(D / "03_STORY/script.json", {})) + W.script(L or PL["lines"]) + W.shots(S, N, {s["n"]: facts(FA, s) for s in S}, L or PL["lines"], {s["n"]: C[sig(s)]["motion"] for s in S}, {n: x[5] for n, x in Q.items() if len(x) > 5}) + mood_faults(S, FA, {n: x[6] for n, x in Q.items() if len(x) > 6}) + air_faults(S, FA, {n: x[7] for n, x in Q.items() if len(x) > 7})
    found += [("HDR", tuple(s["n"] for s in S if s["src"] == f), "the source is HDR: take the SDR version of the same video") for f in dict.fromkeys(s["src"] for s in S) if hdr(f)]
    found += story(S, N, FA, R, P, V, C, PL["lines"], Q) + route(S, N, FA) + coverage(S, N, FA, PL["lines"]) + [("OPENING", (1,), t) for t in O.faults(PL, N)] + [("LOGO", (n,), f"a mark stands on the source, {w}: write its box into facts.json and take the inner part, or another clip") for n, w in mark.faults(PL, known={s["n"] for s in S if isinstance(facts(FA, s).get("logo"), dict)})]; ok, acc = settle(D, found, "pre")
    (D / "_gate/pre.json").write_text(json.dumps(dict(ok=ok, stamp=stamp(D, *PRE), accepted=acc, found=found), ensure_ascii=False, indent=1), encoding="utf-8"); return ok


def require_pre(D):
    """called by the renderer: no green gate for exactly this plan, no render"""
    g = load(Path(D) / "_gate/pre.json", {})
    if not g.get("ok") or g.get("stamp") != stamp(D, *PRE): raise SystemExit("GATE: run `gate.py pre` on this plan and clear every BLOCK before rendering")


def uneven(G):
    """share of steps that are much longer or shorter than their neighbours: a speed like .65 of a 60 picture clip shown without steps in between gives 1, 1, 2, 1, 1, 2"""
    d = np.abs(np.diff(np.asarray(G, np.float32), axis=0)).mean((1, 2)); l = np.array([np.median(d[max(0, k - 4):k + 5]) for k in range(len(d))]); return float((np.abs(d - l) > .35 * l).mean()) if len(d) else 0.


def moving(G):
    """how far the fastest tenth of the points moves in one step, in shares of the width: film 20, a drone standing still in the air was called jerky because of its grain, while a boat before a still camera really jumped (30 pictures a second saved as 25)"""
    R = []
    for a, b in zip(G[:61], G[1:61]):
        if (p := cv2.goodFeaturesToTrack(a, 400, .01, 8)) is None: continue
        q, k, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21)); v = (q - p)[k == 1].reshape(-1, 2)
        if len(v): R.append(np.percentile(np.hypot(*v.T), 90))
    return float(np.median(R)) / G[0].shape[1] if R else 0.


def damaged(film):
    """a finished file can carry broken data that a player shows as torn blocks: every picture is decoded in software and nothing may be reported"""
    e = subprocess.run(["ffmpeg", "-v", "error", "-i", str(film), "-map", "0", "-f", "null", "-"], capture_output=True).stderr.decode("utf-8", "replace").strip().split("\n"); return e[0][:160]


def moves(F, last=False):
    """faults in the movement of one finished shot (grey pictures 384 x 216, 30 a second). Used on every rendered piece before the film is put together (pieces.py) and again on the film"""
    out = []; F = list(F); add = lambda c, x: out.append((c, x))
    if (z := wobble(lit(F), 30)) > SHAKE: add("SHAKY", f"the camera shakes on the finished film ({z:.2f} %, limit {SHAKE})")
    if z := rewind.turn(rewind.travel(lit(F), 30)): add("TURNS_BACK", TURNED.format(*z))
    if z := [w for w in blend.blended(blend.small(F)) if not last or w == "start"]: add("BLENDED", blend.SAYS.format(" and ".join(z)))      # the last shot fades out on purpose
    w = repeated(F); run = max((len(z) for z in "".join("x" if y else " " for y in w).split()), default=0)
    if w.mean() > COPIES or run > 2 or w[0] or w[-1]: add("STUTTER", f"{int(w.sum())} of {len(w)} pictures are copies, up to {run} in a row" + ", the first or last picture is held" * bool(w[0] or w[-1]))
    if (z := uneven(F)) > .2 and moving(F) > .00013: add("UNEVEN", f"{z:.0%} of the steps are much longer or shorter than their neighbours: the motion jerks")
    if (z := alive(F, 30)) < ALIVE: add("LIFELESS", f"only {z:.0%} of the picture moves")
    return out


def post(D, film):
    PL = load(D / "03_STORY/plan.json"); S = PL["shots"]; L = {l["id"]: l["text"] for l in PL["lines"]}; found = []; add = lambda c, n, t: found.append((c, tuple(n), t)); G = D / "_gate"
    W, H = 384, 216; mid = []; q = subprocess.Popen(["ffmpeg", "-v", "error", "-hwaccel", "auto", "-i", str(film), "-an", "-vf", f"scale={W}:{H}:flags=area,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); sound = subprocess.Popen(["ffmpeg", "-hide_banner", "-nostats", "-i", str(film), "-vn", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    small, want, keep = [], {}, {}; at = lambda s: round(s["t0"] * 30)
    for s in S:
        for j, r in enumerate((0, .12, .5, .88, 1)): want.setdefault(at(s) + int(r * (s["frames"] - 1)), []).append((s["n"], j))
        for j in range(9): want.setdefault(at(s) + round(j / 8 * (s["frames"] - 1)), []).append((s["n"], 10 + j))
    while len(b := q.stdout.read(W * H * 3)) == W * H * 3:
        x = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        for k in want.get(len(small), []): keep[k] = x
        y = cv2.cvtColor(x, 6); mid.append(y); small.append(cv2.resize(y, (96, 54), interpolation=cv2.INTER_AREA))
    q.wait(); q.stdout.close()
    if e := damaged(film): add("DAMAGED", [0], f"the file does not decode cleanly: {e}")
    Z = np.array(small).astype(np.float32).reshape(len(small), -1); d = np.r_[0, np.abs(np.diff(Z, axis=0)).mean(1)]; total = at(S[-1]) + S[-1]["frames"]; corr = lambda i, j: float(np.corrcoef(Z[i], Z[j])[0, 1])
    if len(Z) != total: add("LENGTH", [0], f"film has {len(Z)} frames, plan {total}"); return settle(D, found, "post")[0]
    if n := int((Z[:-45].mean(1) < 5).sum()): add("BLACK", [0], f"{n} black frames")
    sift = cv2.SIFT_create(900)
    for s in S:
        n, i, e = s["n"], at(s), at(s) + s["frames"]; m = np.median(d[i + 1:e]); inner = [j for j in range(i + 1, e) if d[j] > max(8, 5 * m) and corr(j - 1, j) < .7 and struck(Z[i:e], j - 1 - i) is None]
        for c, x in moves(mid[i:e], s is S[-1]): add(c, [n], x)
        if inner: add("STRAY", [n], f"another picture inside the shot at {inner[0] / 30:.2f} s")
        if (d[i + 1:e] < .01).sum() > 3: add("FROZEN", [n], f"{int((d[i + 1:e] < .01).sum())} frozen frames")
        if n > 1 and d[i] < 3 * max(m, .5) and corr(i - 1, i) > .8: add("SOFT_CUT", [n - 1, n], "no clear cut here: dissolve or the cut sits at the wrong frame")
        if n > 1 and abs(Z[i - 1].mean() - Z[i].mean()) > 90: add("BRIGHT_JUMP", [n - 1, n], "hard jump in brightness")
        f = G / "stills" / f"{sig(s)}_b.jpg"; y = cv2.imread(str(f), 0)
        if y is None: add("NOT_THE_PLAN", [n], "shot was never probed"); continue
        g = cv2.resize(cv2.cvtColor(keep[n, 2], 6), (640, 360)); c = max(same_view(sift.detectAndCompute(cv2.resize(cv2.imread(str(G / "stills" / f"{sig(s)}_{k}.jpg"), 0), (640, 360)), None), sift.detectAndCompute(g, None)) for k in "abc"); z = np.corrcoef(cv2.resize(y, (48, 27), interpolation=3).ravel(), cv2.resize(g, (48, 27), interpolation=3).ravel())[0, 1]
        if c < 12 and z < .75: add("NOT_THE_PLAN", [n], f"the film shows something else than the plan here ({c} points, {z:.2f})")
    FA = load(D / "facts.json"); Q = {}
    for s in S:      # colour once more, on the film itself: against the forecast (wrong matrix, range or missing correction) and against its neighbours
        n = s["n"]; j = (1, 2) if s is S[-1] else (1, 2, 3); F = [keep[n, i] for i in j]; a = K.grade(stills(D, s), s["grade"]); m, w = (np.mean([K.lab(K.flat([x])).mean(0) for x in y], 0) for y in (F, a[:len(j)])); g = np.abs(m - w)
        if (q := K.burnt(F)) > K.BURNT: add("BURNT", [n], f"{q:.0f} % of the picture is burnt white, limit {K.BURNT}")
        if g[0] > 6 or g[1] > 3.5 or g[2] > 5: add("COLOUR_DRIFT", [n], "film differs from the planned colour: L %+.0f a %+.0f b %+.0f" % tuple(m - w))
        c = light(facts(FA, s)); Q[n] = (c, *no_sky(facts(FA, s), [x for x in K.judge(F[:1], F[:1], c, K.stats(F))[0] if x[0] != "CAST"], K.stats(F)))      # whites are judged in gate 1, where the source shows what is white (sunlit roofs are not); COLOUR_DRIFT ties the film to that forecast
    colour_faults(S, Q, add); found += mood_faults(S, FA, {s["n"]: K.mood([keep[s["n"], i] for i in (1, 2, 3)]) for s in S}); t = tags(film)
    if t != ["tv", "bt709", "bt709", "bt709"]: add("COLOUR_TAGS", [0], f"the file must say tv, bt709, bt709, bt709, it says {t}: players would guess the colours")
    with ProcessPoolExecutor(6) as e: Y = list(e.map(sharp, [(str(film), [at(s) + int(q * (s["frames"] - 1)) for q in (.2, .5, .8)]) for s in S]))
    for s, y in zip(S, Y):
        if y < .28: add("BLURRY", [s["n"]], f"nothing in the picture is sharp ({y:.2f}, limit .28)")
    big = lambda n: [cv2.resize(cv2.cvtColor(keep[n, 10 + j], 6), (640, 360)) for j in range(9)]
    for s in S:
        if z := top_cut(dict(frames=s["frames"]), facts(FA, s), [(1, c) if (c := tip_cut(g)) else (9, 0) for g in big(s["n"])]): add("TOP_CUT", [s["n"]], f"the top of the landmark is cut off by the edge in {len(z)} of 9 pictures")
    with ProcessPoolExecutor(6) as e: M = list(e.map(motion, [big(s["n"]) for s in S], [8 / ((s["frames"] - 1) / 30) for s in S]))
    for s, t, x, y in zip(S, S[1:], M, M[1:]): turns((join(x, 1), join(y, 0)), [s["n"], t["n"]], add)
    for t in O.seen(film, PL.get("title") or dict(name="?", country="?"))[0]: add("OPENING", [1], t)
    for n, w in mark.faults(PL, film): add("LOGO", [n], f"a mark stands on the finished picture, {w}")
    r = sound.communicate()[1]; I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); T = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    if abs(I + 14) > 1 or T > -1: add("LOUDNESS", [0], f"{I} LUFS, peak {T} dB")
    rows = []; last = None
    for s in S:
        z = np.hstack([keep[s["n"], j] for j in (0, 2, 4)]); bar = np.full((40, z.shape[1], 3), 24, np.uint8); t = " / ".join(L[l] for l in (s["line"], *s.get("also", ())) if l != last) or "..."; last = (s["line"], *s.get("also", ()))[-1]
        cv2.putText(bar, f"{s['n']}  {int(s['t0']) // 60}:{s['t0'] % 60:04.1f}  {s['file']}", (6, 15), 0, .45, (0, 230, 255), 1, cv2.LINE_AA); cv2.putText(bar, t.encode("ascii", "replace").decode()[:150], (6, 33), 0, .42, (255, 255, 255), 1, cv2.LINE_AA); rows.append(np.vstack([bar, z]))
    [f.unlink() for f in G.glob("view_*.jpg")]
    for k in range(0, len(rows), 12):
        r = rows[k:k + 12]; r += [r[0] * 0] * (12 - len(r)); cv2.imwrite(str(G / f"view_{k // 12 + 1}.jpg"), np.vstack([np.hstack(r[j:j + 2]) for j in range(0, 12, 2)]), [1, 88])
    ok, acc = settle(D, found, "post"); (G / "post.json").write_text(json.dumps(dict(ok=ok, film_md5=md5(film), stamp=stamp(D, *PRE), accepted=acc), ensure_ascii=False, indent=1), encoding="utf-8"); print("view", len(range(0, len(rows), 12)), "sheets in", G, "| film md5", md5(film)); return ok


def deliver(D, film, target):
    require_pre(D); g = load(D / "_gate/post.json", {}); v = load(D / "review.json", {}); m = md5(film); S = load(D / "03_STORY/plan.json")["shots"]
    if not g.get("ok") or g.get("film_md5") != m or g.get("stamp") != stamp(D, *PRE): raise SystemExit("GATE: this exact file has not passed `gate.py post`")
    if v.get("film_md5") != m: raise SystemExit("GATE: review.json is not about this exact file: view the sheets again")
    bad = [s["n"] for s in S if not v["shots"].get(str(s["n"]), "").startswith("ok: ")]
    if bad: raise SystemExit(f"GATE: shots not viewed or not ok: {bad}")
    q = load(D / "_gate/speech.json", {})
    if not q.get("ok") or q.get("film_md5") != m: raise SystemExit("GATE: the speech check (speech.py) is missing or not green for this exact file")
    k = load(D / "_gate/pack.json", {})
    if not k.get("ok") or k.get("film_md5") != m or k.get("packaging_md5") != md5(D / "packaging.json"): raise SystemExit("GATE: title, chapters and Shorts (pack.py) are missing or not green for this exact file")
    c = load(D / "_gate/check.json", {})
    if not c.get("ok") or c.get("film_md5") != m: raise SystemExit("GATE: the whole examination (check.py) is missing or not green for this exact file")
    if Path(target).exists() and md5(target) != m: raise SystemExit(f"GATE: {target} exists and is another film: use a new name")
    shutil.copy2(film, target); assert md5(target) == m; print("DELIVERED", target); [print("tell the owner:", *x) for x in load(D / "_gate/pre.json")["accepted"] + g["accepted"]]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); c, D = sys.argv[1], Path(sys.argv[2]).resolve()
    if c == "pre": sys.exit(0 if pre(D) else 1)
    if c == "post": require_pre(D); sys.exit(0 if post(D, Path(sys.argv[3])) else 1)
    if c == "deliver": deliver(D, Path(sys.argv[3]), Path(sys.argv[4]))
