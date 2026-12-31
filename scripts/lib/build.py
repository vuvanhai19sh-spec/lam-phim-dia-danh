"""Cappadocia film from the approved storyboard (60 shots).   python build.py plan | stills | video | audio | mux"""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = Path(__file__).resolve().parent; sys.path.insert(0, str(P)); import pipeline
S = P / "02_FOOTAGE" / "source"; E = P / "04_EDIT"; W, H, FPS = 2560, 1440, 30; J = lambda f: json.loads((P / f).read_text(encoding="utf-8"))
OPEN, PAUSE, TAIL, LEAD, MAX = 4.5, 4.0, 8.0, .35, 4.9
REAL = set()      # clips that must keep real speed; 24/25 fps clips run at 30 so no frame is doubled
START = {1: 1.0, 41: 7.4, 43: 11.6, 45: 3.8, 54: .1, 58: 19.0, 30: .1, 23: .15, 47: .1}
CROP = {45: (.30, .30, .68), 58: (.07, .19, .52), 43: (0, .02, 1), 54: (0, .42, 1)}      # x, y, width as fractions of the clip
DARK = {4, 5, 56}; WARM = {2, 6, 14, 52, 53, 54, 55, 57, 58, 59, 60}; DISSOLVE = {57: 24}      # frames of cross-dissolve INTO this shot (night to the next morning)


def meta(i): return J("02_FOOTAGE/assets.json")[i]["measured"]


def plan():
    import soundfile as sf; sys.path.insert(0, "D:/claude mới/src/render"); import chatterbox_voice as cv
    C, T, SB = J("03_STORY/chain.json"), {x["id"]: x for x in J("03_STORY/script.json")["lines"]}, J("03_STORY/storyboard.json"); (E / "voice_paced").mkdir(exist_ok=True); t = 0.0; n = 0; shots, lines = [], []
    for k, ids in C.items():
        if k == "00": room = OPEN
        else:
            x, sr = sf.read(str(E / "voice" / f"{k}.wav"), dtype="float32"); en = T[k]["text"]; gaps = sorted(cv.gaps(x, sr, -40, .12), key=lambda g: -g[1])[: sum(en.count(c) for c in ".,") - 1]; out, p = [], 0
            for a, L in sorted(gaps): m = int((a + L / 2) * sr); out += [x[p:m], np.zeros(int(.22 * sr), np.float32)]; p = m      # a longer breath only where the voice already pauses
            y = np.concatenate([*out, x[p:]]); sf.write(str(E / "voice_paced" / f"{k}.wav"), y, sr); say = len(y) / sr; lines.append({"id": k, "t0": round(t + LEAD, 3), "t1": round(t + LEAD + say, 3), "text": en}); room = say + (TAIL if k == "24" else PAUSE)
        d = [room / len(ids)] * len(ids)
        if k == "24": d = [(room - MAX) / (len(ids) - 1)] * (len(ids) - 1) + [MAX]
        for i, q in zip(ids, d):
            n += 1; f0, f1 = round(t * FPS), round((t + q) * FPS); w, h, fr, D = meta(i); fps = eval(fr); sp = 1.0 if i in REAL or fps > 26 else FPS / 25; need = (f1 - f0) / FPS * sp; pre = DISSOLVE.get(n, 0) / FPS * sp
            if n in START: s0 = START[n]
            else: s0 = max(pre, (D - need) / 2)
            assert SB[n - 1]["clip"] == i and s0 + need <= D - .03, (n, i, s0, need, D); assert q <= MAX + .01, (n, q)
            shots.append({"n": n, "line": k, "t0": f0 / FPS, "t1": f1 / FPS, "frames": f1 - f0, "clip": i, "src_t": round(s0, 3), "speed": sp, "crop": CROP.get(n), "height": SB[n - 1]["height"], "size": SB[n - 1]["size"], "what": SB[n - 1]["description"]}); t += q
    (P / "03_STORY" / "shotlist.json").write_text(json.dumps({"total": shots[-1]["t1"], "lines": lines, "shots": shots}, indent=1, ensure_ascii=False), encoding="utf-8")
    sp = sum(x["t1"] - x["t0"] for x in lines); print(len(shots), "shots", shots[-1]["t1"], "s; speech", round(sp, 1), "s;", round(241 / sp * 60), "words/min; shots", min(s["frames"] for s in shots) / FPS, "to", max(s["frames"] for s in shots) / FPS)


data = lambda: J("03_STORY/shotlist.json")


def frames(s, only=None, pre=0):
    w, h = meta(s["clip"])[:2]; x, y, cw = s["crop"] or (None, 0, 1); bw = w * cw; bh = bw * 9 / 16
    if bh > h: bh = h; bw = h * 16 / 9
    x0 = min(w * x, w - bw) if x is not None else (w - bw) / 2; y0 = min(h * y, h - bh) if x is not None else (h - bh) / 2
    vf = f"crop={int(bw) // 2 * 2}:{int(bh) // 2 * 2}:{int(x0)}:{int(y0)},settb=1/90000,setpts=(PTS-STARTPTS)/{s['speed']},fps={FPS},scale={W}:{H}:flags=lanczos,format=bgr24"
    t = max(0, s["src_t"] - pre / FPS * s["speed"]) + (0 if only is None else only * s["frames"] / FPS * s["speed"]); N = s["frames"] + pre if only is None else 1
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(S / f"{s['clip']}.mp4"), "-an", "-vf", vf, "-frames:v", str(N), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); got = 0
    while got < N:
        b = r.stdout.read(W * H * 3)
        if len(b) < W * H * 3: raise RuntimeError(f"shot {s['n']} ran out of source after {got}/{N} frames")
        got += 1; yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    r.stdout.close(); r.wait()


def look(s):
    """half-strength correction measured on the middle frame, so clips sit together but dawn, dusk and dark stay as filmed"""
    m = next(frames(s, .5))[::6, ::6].astype(np.float32); n = s["n"]; k = .12 if n in WARM or n in DARK else .4; mean = m.reshape(-1, 3).mean(0); gain = np.clip((mean.mean() / mean) ** k, .85, 1.18)
    g = (m * gain) @ np.array([.114, .587, .299], np.float32); lo, hi = np.percentile(g, (.5, 99.5)); lo = min(lo, 24); hi = max(hi, 195); med = np.clip((np.median(g) - lo) / (hi - lo), .08, .9); target = .24 if n in DARK else .38 if n in WARM else .43
    gam = float(np.clip(np.log(target) / np.log(med), .75, 1.3)); st = .5 if n in WARM or n in DARK else .65; x = np.arange(256, dtype=np.float32); lut = []
    for c in range(3): y = np.clip((x * gain[c] - lo) / (hi - lo), 0, 1) ** gam; y = y + .08 * (y - .5) * (1 - np.abs(2 * y - 1)); lut.append((1 - st) * x + st * (5 + y * 245))
    if n == 5: lut = [q * k for q, k in zip(lut, (.72, .62, .56))]      # day-lit clip under "in the dark": brought down to blue hour
    return np.stack(lut, 1).clip(0, 255).astype(np.uint8).reshape(1, 256, 3)


VIG = None
def grade(f, lut):
    global VIG
    if VIG is None: yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = np.repeat(np.clip(1.02 - .22 * np.hypot((xx / W - .5) * 1.1, yy / H - .5) ** 2.2, 0, 1)[..., None], 3, 2)
    return cv2.multiply(cv2.LUT(f, lut), VIG, dtype=cv2.CV_8U)


TITLE = None
def title(f, t):
    """small place name over the picture, seconds 3 to 6 (owner 2026-12-23)"""
    global TITLE; c = J("03_STORY/script.json")["title_card"]; a = float(np.clip(min((t - c["in"]) / .6, (c["out"] - t) / .6), 0, 1))
    if a <= 0: return f
    if TITLE is None:
        im = Image.new("L", (W, H)); sh = Image.new("L", (W, H)); ft = ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", 74); txt = c["text"]; sp = 13; wd = sum(ft.getlength(q) + sp for q in txt) - sp; x = (W - wd) / 2
        for q in txt: ImageDraw.Draw(im).text((x, H * .80), q, font=ft, fill=255); ImageDraw.Draw(sh).text((x, H * .80), q, font=ft, fill=255); x += ft.getlength(q) + sp
        TITLE = [np.asarray(q, np.float32)[..., None] / 255 for q in (im, sh.filter(ImageFilter.GaussianBlur(16)))]
    y0, y1 = int(H * .74), int(H * .92); g = f.copy(); z = g[y0:y1].astype(np.float32); z = z * (1 - .75 * a * np.clip(TITLE[1][y0:y1] * 1.4, 0, 1)); m = TITLE[0][y0:y1] * a * .96; g[y0:y1] = (z * (1 - m) + 248 * m).astype(np.uint8); return g


def stills():
    im = []
    for s in data()["shots"]:
        lut = look(s)
        for q in (.03, .95):
            t = s["t0"] + q * s["frames"] / FPS; f = cv2.resize(title(grade(next(frames(s, q)), lut), t), (400, 225), interpolation=cv2.INTER_AREA); x = Image.fromarray(f[:, :, ::-1]); ImageDraw.Draw(x).text((5, 4), f"{s['n']}  {t:.1f}s", fill="yellow", stroke_width=1, stroke_fill="black"); im.append(x)
    for part in range(0, len(im), 60):
        q = im[part:part + 60]; sh = Image.new("RGB", (2400, 225 * -(-len(q) // 6)))
        for i, x in enumerate(q): sh.paste(x, (i % 6 * 400, i // 6 * 225))
        sh.save(E / f"stills_{part // 60 + 1}.jpg", quality=86)


def video():
    ss = data()["shots"]; tot = sum(s["frames"] for s in ss); n = 0; hold = []
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-color_range", "tv", str(E / "picture.mp4")], stdin=subprocess.PIPE)
    for q, s in enumerate(ss):
        lut = look(s); pre = DISSOLVE.get(s["n"], 0); nxt = DISSOLVE.get(ss[q + 1]["n"], 0) if q + 1 < len(ss) else 0; it = frames(s, pre=pre)
        for k, f in enumerate(it):
            g = grade(f, lut)
            if k < pre: a = (k + 1) / (pre + 1); g = cv2.addWeighted(hold[k], 1 - a, g, a, 0)
            elif k - pre >= s["frames"] - nxt:
                if k - pre == s["frames"] - nxt: hold = []
                hold.append(g); continue
            left = (tot - n) / FPS; g = title(g, n / FPS)
            if left < 1.5: g = (g * (left / 1.5)).astype(np.uint8)
            enc.stdin.write(g.tobytes()); n += 1
        print(s["n"], round(n / FPS, 1), flush=True)
    enc.stdin.close(); enc.wait(); print("frames", n, "of", tot)


def audio():
    """voice, one music track, quiet place sound; balloon and horses use the sound recorded in their own clips"""
    sys.path.insert(0, str(Path(__file__).parent)); import mixer as M, sound_library as SL, soundfile as sf
    from scipy.signal import resample_poly, butter, sosfilt; from scipy.ndimage import uniform_filter1d
    d = data(); tot = d["total"]; SR = M.SR; N = int(tot * SR); v = np.zeros(N, np.float32)
    for x in d["lines"]: y, sr = sf.read(str(E / "voice_paced" / f"{x['id']}.wav"), dtype="float32"); y = resample_poly(y, SR // 1000, sr // 1000).astype(np.float32); a = int(x["t0"] * SR); v[a:a + len(y)] += y[:N - a]
    v *= .5 / np.abs(v).max(); rng = np.random.default_rng(5); rms = lambda x: x / (np.sqrt(np.mean(x ** 2)) + 1e-9); bp = lambda x, a, b: sosfilt(butter(2, (a, b), "band", fs=SR, output="sos"), x); lib = {i["id"]: i["path"] for i in SL.items()}
    wind = rms(M.loop_to(SL.load(lib["synth_wind_gust_2"]), N)); swell = lambda per, ph: .7 + .3 * np.sin(2 * np.pi * np.arange(N) / SR / per + ph); town = rms(bp(rng.standard_normal(N), 90, 700)) * swell(6.1, 0); room = rms(bp(rng.standard_normal(N), 60, 260))
    birds = rms(M.loop_to(SL.load(lib["sfx_birds"]), N)); G = {k: np.zeros(N, np.float32) for k in ("wind", "town", "room", "birds")}; own = np.zeros(N, np.float32); db = lambda q: 10 ** (q / 20)
    fan = rms(SL.load(str(E / "own_15335971.wav"))[int(.6 * SR): int(6.6 * SR)]); horse = rms(SL.load(str(E / "own_15423435.wav"))[int(3.2 * SR): int(8 * SR)])
    def put(sig, t, dur, lev, fin=.15, fout=.5): a = int(t * SR); m = min(int(dur * SR), N - a, len(sig)); z = sig[:m] * db(lev); e = np.ones(m); i, o = int(fin * SR), int(fout * SR); e[:i] = np.linspace(0, 1, i); e[-o:] *= np.linspace(1, 0, o); own[a:a + m] += (z * e).astype(np.float32)
    for s in d["shots"]:
        a, b, n = int(s["t0"] * SR), int(s["t1"] * SR), s["n"]
        if n in (41, 43): G["room"][a:b] = db(-46)
        elif n in (46, 47): G["room"][a:b] = db(-44)
        elif s["line"] == "20": G["town"][a:b] = db(-43); G["wind"][a:b] = db(-50)
        elif "Aerial" in s["height"]: G["wind"][a:b] = db(-38)
        else: G["wind"][a:b] = db(-43); G["birds"][a:b] = db(-46) if n in (16, 26, 28, 29, 36, 45, 49, 52) else 0
    T = {s["n"]: s["t0"] for s in d["shots"]}; fl = M.loop_to(fan.astype(np.float32), int(12 * SR)); put(fl, T[6] - .1, T[8] - T[6] + .4, -33); put(fl, T[8] + .5, 1.6, -38, .3, .9); put(fl[SR:], T[10] + .3, 1.3, -42, .3, .8); put(fl[2 * SR:], T[12] + .4, 1.4, -42, .3, .8); put(fl[3 * SR:], T[58] + .4, 1.5, -40, .3, .8); put(horse, T[45], T[46] - T[45] + .2, -34, .25, .4)
    sm = lambda q: uniform_filter1d(q, int(.6 * SR)); foley = wind * sm(G["wind"]) + town * sm(G["town"]) + room * sm(G["room"]) + birds * sm(G["birds"]) + own; L = {x["id"]: x for x in d["lines"]}
    pauses = [(x["t1"] + .5, y["t0"] - .5, 2.5) for x, y in zip(d["lines"], d["lines"][1:])]; big = [(L["04"]["t1"] + .3, L["05"]["t0"], 2), (L["22"]["t1"] + .2, L["23"]["t0"], 2), (L["24"]["t1"] + .3, tot, 4)]
    mus = M.music_bed("D:/Nhạc nền/STORY WRITER - FANTASY LEGENDS PACK/Story Writer FULL TRACK LOOPABLE.mp3", tot, level_db=-20, fade_in=2.0, fade_out=5.0, swells=pauses + big)
    print(M.mix(E, v, mus, foley.astype(np.float32), np.zeros(N, np.float32)))


def mux():
    f = lambda t: f"{int(t // 3600):02d}:{int(t // 60) % 60:02d}:{int(t) % 60:02d},{int(t % 1 * 1000):03d}"; out = []
    for x in data()["lines"]:
        w = x["text"].split(); k = max(1, -(-len(x["text"]) // 84)); size = -(-len(w) // k); t = x["t0"]
        for i in range(0, len(w), size): c = " ".join(w[i:i + size]); e = min(x["t1"] + .1, t + (x["t1"] - x["t0"]) * len(c) / len(x["text"]) + .08); out.append(f"{len(out) + 1}\n{f(t)} --> {f(e)}\n{c}\n"); t = e
    (P / "05_EXPORT").mkdir(exist_ok=True); (P / "05_EXPORT" / "subtitles_en.srt").write_text("\n".join(out), encoding="utf-8"); o = P / "05_EXPORT" / "rough_cut_1440p.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(E / "picture.mp4"), "-i", str(E / "mix.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(o)], check=True); print(o, round(o.stat().st_size / 1e6), "MB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); pipeline.require_approval(P)
    for step in sys.argv[1:]: globals()[step]()
