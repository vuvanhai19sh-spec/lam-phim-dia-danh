"""Sound library: owner music + SFX, CC0 packs and Commons downloads, plus SFX synthesised from CC0 grains.

Owner request 2026-12-11: "nếu các hành động và sự việc có âm thanh thì rõ ràng hơn chân thực hơn". Every on-screen
action or event should be heard (chain running out, anchor scraping the seabed, a cable snapping, a map marker landing).
When the library lacks a sound, add it (tools/sfx_fetch.py for Commons; synth() below builds physical sounds from
the Kenney CC0 grains) without asking the owner.

Roots (scanned by `index()`; licence recorded per file):
  D:/Nhạc nền                          music packs, licence "owner_supplied" (owner provided; no licence file)
  D:/sfx                               one-shot SFX, licence "owner_supplied"
  assets/sound/downloaded/kenney/*     Kenney impact / sci-fi / interface packs, CC0 (License.txt in each pack)
  assets/sound/downloaded/commons/*    Wikimedia Commons, PD / CC0 / CC BY (<file>.license.json)
  assets/sound/synth/                  our own renders from CC0 grains, CC0

    python src/audio/sound_library.py index          # -> assets/sound/library.json (duration, onset, loudness, tags)
    python src/audio/sound_library.py synth          # -> assets/sound/synth/*.wav
    python src/audio/sound_library.py find <tag>     # list matches
"""
from __future__ import annotations

import json, re, subprocess, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SND = ROOT / "assets" / "sound"; LIB = SND / "library.json"; SYN = SND / "synth"
ROOTS = [(Path("D:/Nhạc nền"), "music", "owner_supplied"), (Path("D:/sfx"), "sfx", "owner_supplied"),
         (SND / "downloaded" / "kenney", "sfx", "CC0"), (SND / "downloaded" / "commons", "sfx", None), (SYN, "sfx", "CC0")]
EXT = {".wav", ".mp3", ".ogg", ".flac", ".m4a"}
SR = 48000

# documentary-fit tags by file-name keyword; "cartoon" sounds are indexed but never auto-picked (doc_ok False)
TAGS = [
    (r"whoosh|swish|swipe|zoom in", ["whoosh", "transition"]), (r"reverse (whoosh|cymbal)", ["riser", "transition"]),
    (r"riser|uplifter", ["riser"]), (r"downlifter|tape stop", ["downlifter"]),
    (r"cinematic hit|hard hit|boom impact|horror hit", ["hit", "impact"]), (r"impactPunch", ["punch"]), (r"braam", ["braam", "impact"]),
    (r"sub drop|lowFrequency_explosion", ["sub", "impact"]), (r"suspense sting|dun dun", ["sting"]),
    (r"impactMetal|impactPlate|impactTin|impactBell", ["metal", "impact"]), (r"impactMining", ["metal", "stone", "impact"]),
    (r"impactWood|impactPlank", ["wood", "impact"]), (r"impactGlass", ["glass", "impact"]),
    (r"explosion", ["explosion"]), (r"thunder", ["thunder", "rumble"]),
    (r"ocean|waves", ["sea", "ambience"]), (r"underwater|hydrophone", ["underwater", "ambience"]), (r"rain", ["rain", "ambience"]),
    (r"wind", ["wind", "ambience"]), (r"stream", ["water", "ambience"]), (r"bubble", ["water", "bubble"]),
    (r"ship.?horn", ["ship", "horn"]), (r"siren|alarm", ["alarm"]), (r"heartbeat", ["tension"]), (r"clock ticking", ["tick", "tension"]),
    (r"typing|keyboard", ["typing", "ui"]), (r"click|toggle|select|tap|switch|glass_0|tick", ["ui", "click"]),
    (r"camera shutter|camera flash", ["camera"]), (r"glitch|computerNoise|error", ["glitch", "data"]),
    (r"countdown|beep|confirmation|maximize|minimize|open_|close_|scroll|drop_|bong", ["ui", "beep"]),
    (r"engine|thruster", ["engine"]), (r"forceField", ["hum", "electric"]), (r"laser", ["laser"]),
    (r"footstep", ["footstep"]), (r"door", ["door"]),
    (r"chain_rattle", ["chain", "metal"]), (r"metal_scrape", ["scrape", "metal"]), (r"cable_snap", ["snap", "metal", "impact"]),
    (r"tension_creak", ["creak", "metal", "tension"]), (r"sonar", ["sonar", "underwater"]), (r"seabed_bed", ["underwater", "ambience"]),
    (r"splash", ["splash", "water"]), (r"radio_static", ["static", "radio"]), (r"data_hum", ["hum", "electric", "data"]),
    (r"Clock_ticking", ["tick", "tension"]), (r"MainsBrum|mains_hum", ["hum", "electric", "mains"]), (r"Air_duster|gas_hiss", ["hiss", "gas"]),
    (r"wind_gust", ["wind", "cold", "ambience"]), (r"ice_crackle", ["ice", "crackle"]), (r"breaker_clunk", ["breaker", "metal", "impact"]),
    (r"alarm_tone", ["alarm", "warning"]), (r"turbine_whine", ["turbine", "engine", "hum"]),
    (r"relay_click", ["relay", "ui", "click"]), (r"data_blip", ["blip", "data", "ui"]), (r"scan_sweep", ["scan", "data"]),
    (r"mask_wipe", ["wipe", "whoosh", "transition"]), (r"depth_push", ["push", "whoosh", "transition"]), (r"focus_pull", ["focus", "shimmer"]),
    (r"underline_draw", ["pen", "draw"]), (r"leader_tick", ["leader", "ui", "beep"]), (r"milestone_thud", ["milestone", "impact"]),
    (r"spotlight_dim", ["dim", "downlifter"]), (r"sub_hit", ["sub", "impact"]), (r"riser_", ["riser"]), (r"page_lift", ["paper", "page"]),
    (r"unit_trip", ["trip", "powerdown"]), (r"gas_hiss", ["hiss", "gas"]), (r"doc_stamp", ["stamp", "paper", "impact"]),
    (r"transformer_buzz", ["hum", "electric", "transformer"]),
]
CARTOON = re.compile(r"8-bit|air horn|applause|crickets|ba dum|bike horn|boing|bonk|cartoon|cash|censor|coin|fail|fanfare|game over|"
                     r"harp|hit hurt|jump|level up|like|magic|pickup|pop|power up|sad trombone|slide whistle|spring|success|ta-da|"
                     r"victory|wobble|wrong|record scratch|rewind|laser|slime|church|gong|drum roll|cymbal crash|ding|bubble|"
                     r"notification|message|news intro|phone|door knock|birds|campfire|alarm clock|jingle|pluck|bong", re.I)
MUSIC_MOOD = {"weird things at night": ["tense", "dark", "mystery"], "polaris": ["ambient", "sci-fi", "tech", "calm"],
              "military honor": ["cinematic", "epic"], "spinner": ["tech", "drive", "cyberpunk"], "story writer": ["warm", "story"],
              "rainy day in bed": ["soft", "indie"], "vacation overtime": ["light"], "dance party": ["dance"],
              "space cat swing": ["swing"], "summer festival": ["dance"]}
DOC_MUSIC = {"weird things at night", "polaris", "military honor", "spinner", "story writer"}


def load(path, sr=SR):
    """any audio -> mono float32 at sr (ffmpeg decode)"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def analyse(x, sr=SR):
    a = np.abs(x); dur = len(x) / sr
    if not len(x): return {"dur": 0.0}
    hop = int(0.01 * sr); n = max(1, len(x) // hop); env = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(env); on = np.where(db > db.max() - 20)[0]
    spec = np.abs(np.fft.rfft(x[: min(len(x), sr * 4)])); f = np.fft.rfftfreq(min(len(x), sr * 4), 1 / sr)
    return {"dur": round(dur, 3), "peak_dbfs": round(float(20 * np.log10(a.max() + 1e-9)), 1),
            "rms_dbfs": round(float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)), 1),
            "onset_s": round(float(on[0] * 0.01), 3) if len(on) else 0.0, "peak_s": round(float(np.argmax(env) * 0.01), 3),
            "centroid_hz": round(float((spec * f).sum() / (spec.sum() + 1e-9)), 0)}


def tags_for(name):
    out = []
    for pat, tg in TAGS:
        if re.search(pat, name, re.I): out += [t for t in tg if t not in out]
    return out


def index():
    items = []
    for base, kind, lic0 in ROOTS:
        if not base.exists(): continue
        for p in sorted(base.rglob("*")):
            if p.suffix.lower() not in EXT: continue
            lic, attr = lic0, None
            if lic0 is None:
                j = p.with_name(p.name + ".license.json")
                if not j.exists(): continue
                L = json.loads(j.read_text(encoding="utf-8")); lic, attr = L["licence"], L.get("attribution")
            name = p.stem; low = str(p).lower()
            try: a = analyse(load(p))
            except Exception as e: print("skip", p, e); continue
            it = {"id": re.sub(r"[^a-z0-9]+", "_", f"{base.name}_{p.relative_to(base).with_suffix('')}".lower()).strip("_"),
                  "path": str(p), "kind": kind, "licence": lic, "attribution": attr, **a}
            if kind == "music":
                key = next((k for k in MUSIC_MOOD if k in low), None)
                it.update(tags=MUSIC_MOOD.get(key, []), track=key, loop="loop" in name.lower(), full="full track" in name.lower(), doc_ok=key in DOC_MUSIC)
            else:
                it.update(tags=tags_for(name) or ["misc"], doc_ok=not CARTOON.search(name))
            items.append(it)
    SND.mkdir(parents=True, exist_ok=True)
    LIB.write_text(json.dumps({"sr": SR, "items": items}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"library: {len(items)} items ({sum(i['kind'] == 'music' for i in items)} music) -> {LIB}")


_lib = None
def items():
    global _lib
    if _lib is None: _lib = json.loads(LIB.read_text(encoding="utf-8"))["items"]
    return _lib


def find(*tags, kind="sfx", doc_only=True, max_dur=None):
    return [i for i in items() if i["kind"] == kind and all(t in i["tags"] for t in tags) and (i["doc_ok"] or not doc_only)
            and (max_dur is None or i["dur"] <= max_dur)]


def pick(*tags, seed=0, **kw):
    c = find(*tags, **kw)
    if not c: raise KeyError(f"no sound for {tags}; add one (tools/sfx_fetch.py or sound_library.synth)")
    return sorted(c, key=lambda i: i["id"])[seed % len(c)]


# ---------------------------------------------------------------- synth: physical sounds from CC0 grains
def _norm(y, db=-3.0): return (y / (np.abs(y).max() + 1e-9) * 10 ** (db / 20)).astype(np.float32)


def _shift(x, semis):
    """resample pitch shift (speed changes with pitch, as with a real smaller / larger object)"""
    r = 2 ** (semis / 12); idx = np.arange(0, len(x) - 1, r); return np.interp(idx, np.arange(len(x)), x).astype(np.float32)


def _lp(x, hz, sr=SR, order=4):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(order, hz, btype="low", fs=sr, output="sos"), x)


def _bp(x, lo, hi, sr=SR, order=4):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(order, [lo, hi], btype="band", fs=sr, output="sos"), x)


def _reverb(x, sr=SR, t60=1.2, wet=0.3, seed=1):
    rng = np.random.default_rng(seed); n = int(t60 * sr); ir = rng.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n)
    from scipy.signal import fftconvolve
    w = np.zeros(len(x) + n); c = fftconvolve(x, ir)[: len(x) + n]; w[:len(c)] = c; w /= np.abs(w).max() + 1e-9
    return np.concatenate([x, np.zeros(n)]) * (1 - wet) + w * wet * np.abs(x).max()


def synth():
    SYN.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(11)
    K = SND / "downloaded" / "kenney" / "impact-sounds" / "Audio"
    grains = {g: [load(p) for p in sorted(K.glob(f"{g}_*.ogg"))] for g in ("impactMetal_light", "impactMetal_medium", "impactMetal_heavy",
                                                                           "impactPlate_light", "impactPlate_heavy", "impactTin_medium", "impactMining")}
    import soundfile as sf
    def put(y, x, at): a = int(at * SR); n = min(len(x), len(y) - a); y[a:a + n] += x[:n]
    # chain running out: ~14 links / s accelerating, alternating light/medium metal grains, random pitch
    for k in range(3):
        y = np.zeros(int(2.6 * SR)); t = 0.05; rate = 9.0
        while t < 2.2:
            g = grains["impactMetal_light" if rng.random() < 0.6 else "impactTin_medium"]
            put(y, _shift(g[rng.integers(len(g))], rng.uniform(-2, 5)) * rng.uniform(0.4, 1.0), t)
            rate = min(22.0, rate * 1.06); t += 1 / rate * rng.uniform(0.7, 1.3)
        sf.write(str(SYN / f"chain_rattle_{k}.wav"), _norm(_reverb(y, t60=0.6, wet=0.2, seed=k)), SR)
    # anchor / steel dragging on the seabed: band noise with a slow grinding AM + sparse stone ticks, underwater low-pass
    for k in range(2):
        n = int(4.0 * SR); tt = np.arange(n) / SR
        noise = _bp(rng.standard_normal(n), 120, 2200) * (0.55 + 0.45 * np.sin(2 * np.pi * (1.3 + 0.4 * k) * tt + rng.uniform(0, 6)) ** 2)
        y = noise * 0.5
        for t in np.sort(rng.uniform(0.1, 3.7, 16)):
            g = grains["impactMining"]; put(y, _shift(g[rng.integers(len(g))], rng.uniform(-6, 0)) * 0.6, t)
        y = _lp(y, 1600) * np.minimum(1, np.minimum(tt / 0.4, (4.0 - tt) / 0.6))
        sf.write(str(SYN / f"metal_scrape_{k}.wav"), _norm(y), SR)
    # cable under tension: low creak (pitch-gliding filtered pulse train), then the snap
    n = int(2.2 * SR); tt = np.arange(n) / SR; f0 = 38 + 25 * tt
    ph = 2 * np.pi * np.cumsum(f0) / SR; pulses = (np.sin(ph) > 0.97).astype(float) * rng.uniform(0.5, 1, n)
    creak = _bp(pulses, 200, 1800) * np.minimum(1, tt / 0.5)
    sf.write(str(SYN / "tension_creak_0.wav"), _norm(creak), SR)
    for k in range(2):
        y = np.zeros(int(2.4 * SR)); put(y, _shift(grains["impactMetal_heavy"][k], -5) * 1.0, 0.0)
        put(y, _shift(grains["impactPlate_heavy"][k], -3) * 0.7, 0.01)
        tt = np.arange(int(0.9 * SR)) / SR; put(y, np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 5) * 0.8, 0.0)   # body thump
        tail = _bp(rng.standard_normal(int(1.2 * SR)), 900, 5000) * np.exp(-np.arange(int(1.2 * SR)) / SR * 6) * 0.25   # fibre whip
        put(y, tail, 0.02)
        sf.write(str(SYN / f"cable_snap_{k}.wav"), _norm(_reverb(_lp(y, 6000), t60=1.4, wet=0.25, seed=k)), SR)
    # seabed ambience: brown noise, low-passed, slow swell, rare bubbles
    n = int(20 * SR); tt = np.arange(n) / SR
    brown = np.cumsum(rng.standard_normal(n)); brown -= _lp(brown, 3); y = _lp(brown, 380) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * tt))
    for t in rng.uniform(0.5, 19, 9):
        bl = int(0.08 * SR); bt = np.arange(bl) / SR; f = 600 + 900 * bt / 0.08
        put(y, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-bt * 40) * 0.15 * np.abs(y).max(), t)
    sf.write(str(SYN / "seabed_bed_0.wav"), _norm(y, -6), SR)
    # sonar ping: 1.5 kHz sine, fast attack, long reverb
    tt = np.arange(int(0.35 * SR)) / SR; ping = np.sin(2 * np.pi * 1500 * tt) * np.exp(-tt * 9) * np.minimum(1, tt / 0.004)
    sf.write(str(SYN / "sonar_ping_0.wav"), _norm(_reverb(ping, t60=2.0, wet=0.45)), SR)
    # splash (anchor hits the water): noise burst, band-shaped, falling cutoff
    n = int(1.4 * SR); tt = np.arange(n) / SR; y = rng.standard_normal(n) * np.exp(-tt * 4.5) * np.minimum(1, tt / 0.01)
    y = _bp(y, 250, 7000) * 0.7 + _lp(y, 300) * 1.2
    sf.write(str(SYN / "splash_0.wav"), _norm(y), SR)
    # radio / phone line static for the quoted voice
    n = int(6 * SR); y = _bp(rng.standard_normal(n), 400, 4000) * 0.3 + (rng.random(n) > 0.9995) * rng.standard_normal(n) * 2
    sf.write(str(SYN / "radio_static_0.wav"), _norm(y, -12), SR)
    # data hum (fibre / network shots): 100 Hz + harmonics with slight flutter
    n = int(6 * SR); tt = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * 100 * h * tt * (1 + 0.002 * np.sin(2 * np.pi * 0.3 * tt))) / h ** 1.5 for h in (1, 2, 3, 5))
    sf.write(str(SYN / "data_hum_0.wav"), _norm(y, -10), SR)
    # EP_009 (winter grid): cold wind gusts, ice crackle, breaker clunk, two-tone control-room alarm, turbine whine
    for k in range(2):   # wind: pink-ish noise through a slowly sweeping band-pass, gusting envelope
        n = int(12 * SR); tt = np.arange(n) / SR; w = rng.standard_normal(n)
        env = 0.45 + 0.55 * _lp(np.abs(rng.standard_normal(n)), 0.35) / 0.8
        lo = _bp(w, 180, 900) * 0.9; hi = _bp(w, 900, 3200) * 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * (0.11 + 0.05 * k) * tt))
        y = (lo + hi) * np.clip(env, 0.2, 1.5) * np.minimum(1, np.minimum(tt / 1.0, (12 - tt) / 1.0))
        sf.write(str(SYN / f"wind_gust_{k}.wav"), _norm(y, -6), SR)
    for k in range(2):   # ice forming / cracking: sparse sharp ticks (resonant), a few longer cracks
        n = int(4 * SR); y = np.zeros(n)
        for t in np.sort(rng.uniform(0.05, 3.8, 40 + 20 * k)):
            ln = int(rng.uniform(0.004, 0.03) * SR); tk = rng.standard_normal(ln) * np.exp(-np.arange(ln) / ln * 6)
            put(y, _bp(tk, rng.uniform(1500, 3000), 9000) * rng.uniform(0.2, 1.0), t)
        for t in rng.uniform(0.3, 3.4, 3):
            ln = int(0.25 * SR); cr = rng.standard_normal(ln) * np.exp(-np.arange(ln) / SR * 18)
            put(y, _bp(cr, 400, 6000) * 0.9, t)
        sf.write(str(SYN / f"ice_crackle_{k}.wav"), _norm(_reverb(y, t60=0.5, wet=0.15, seed=k)), SR)
    for k in range(2):   # breaker / contactor opening: heavy metal clack + low thump + short arc buzz
        y = np.zeros(int(1.6 * SR)); put(y, _shift(grains["impactMetal_heavy"][k + 1], -7), 0.0)
        tt = np.arange(int(0.5 * SR)) / SR; put(y, np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 9) * 0.9, 0.0)
        bz = np.sign(np.sin(2 * np.pi * 120 * tt[: int(0.12 * SR)])) * np.exp(-tt[: int(0.12 * SR)] * 30) * 0.15; put(y, _bp(bz, 150, 3000), 0.005)
        sf.write(str(SYN / f"breaker_clunk_{k}.wav"), _norm(_reverb(y, t60=0.9, wet=0.2, seed=k)), SR)
    tt = np.arange(int(1.6 * SR)) / SR   # control-room warning: two-tone, soft square, 4 pulses
    f = np.where((tt * 2.5).astype(int) % 2 == 0, 880, 660); tone = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * ((tt * 5) % 1 < 0.8)
    sf.write(str(SYN / "alarm_tone_0.wav"), _norm(_lp(tone, 4000) * np.minimum(1, (1.6 - tt) / 0.2), -8), SR)
    n = int(8 * SR); tt = np.arange(n) / SR   # steam turbine: 60 Hz family + blade-pass whine + air noise
    y = sum(np.sin(2 * np.pi * 60 * h * tt) / h ** 1.2 for h in (1, 2, 3, 4)) * 0.6 + np.sin(2 * np.pi * 1380 * tt * (1 + 0.003 * np.sin(2 * np.pi * 0.2 * tt))) * 0.08
    y = y + _bp(rng.standard_normal(n), 300, 2500) * 0.12
    sf.write(str(SYN / "turbine_whine_0.wav"), _norm(y * np.minimum(1, np.minimum(tt / 0.5, (8 - tt) / 0.5)), -8), SR)
    print("synth ->", SYN, len(list(SYN.glob("*.wav"))), "files")


def synth_grid():
    """EP_009 v3 variety set (owner 2026-12-12: "sfx rất nhiều ... tối đa 2 lần trên 1 video"): every action family gets
    4-10 distinct files so the 2-uses-per-file cap can hold. All rendered here from CC0 Kenney grains or pure DSP -> CC0."""
    import soundfile as sf
    SYN.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(2026)
    K = SND / "downloaded" / "kenney" / "impact-sounds" / "Audio"; KI = SND / "downloaded" / "kenney" / "interface-sounds" / "Audio"
    G = lambda pat: [load(p) for p in sorted(K.glob(pat))]
    heavy, medium, light, plate = G("impactMetal_heavy_*.ogg"), G("impactMetal_medium_*.ogg"), G("impactMetal_light_*.ogg"), G("impactPlate_*.ogg")
    soft = G("impactSoft_*.ogg") or G("impactPunch_medium_*.ogg")
    def put(y, x, at): a = int(at * SR); n = min(len(x), len(y) - a); y[a:a + n] += x[:n] if n > 0 else 0
    def env(n, a=0.005, r=None):
        t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4))
        return e * (np.exp(-t * r) if r else 1)
    def w(name, y, db=-3.0): sf.write(str(SYN / f"{name}.wav"), _norm(y, db), SR)
    for k in range(6):   # breaker / contactor variants (2..7)
        y = np.zeros(int(1.6 * SR)); put(y, _shift(heavy[k % len(heavy)], rng.uniform(-9, -4)), 0.0)
        put(y, _shift(plate[(k * 3) % len(plate)], rng.uniform(-6, 0)) * rng.uniform(0.2, 0.5), rng.uniform(0.003, 0.02))
        tt = np.arange(int(0.5 * SR)) / SR; put(y, np.sin(2 * np.pi * rng.uniform(40, 60) * tt) * np.exp(-tt * rng.uniform(7, 12)) * 0.9, 0.0)
        if k % 2: n = int(0.1 * SR); put(y, _bp(np.sign(np.sin(2 * np.pi * 120 * tt[:n])) * np.exp(-tt[:n] * 35), 150, 3500) * 0.2, 0.004)
        w(f"breaker_clunk_{k + 2}", _reverb(y, t60=rng.uniform(0.6, 1.3), wet=0.2, seed=k))
    for k in range(6):   # relay clicks (small, dry)
        y = np.zeros(int(0.4 * SR)); put(y, _shift(light[k % len(light)], rng.uniform(4, 10)) * 0.9, 0.0)
        if k % 3 == 0: put(y, _shift(light[(k + 1) % len(light)], rng.uniform(6, 12)) * 0.5, rng.uniform(0.03, 0.07))
        w(f"relay_click_{k}", _bp(y, 700, 9000))
    for k, (fa, fb, rate, n_p) in enumerate([(1000, 750, 3.0, 3), (523, 392, 2.0, 2), (1320, 1320, 6.0, 5), (700, 0, 1.5, 2)]):
        T = n_p / rate + 0.3; tt = np.arange(int(T * SR)) / SR   # warning tones
        f = np.where((tt * rate * 2).astype(int) % 2 == 0, fa, fb if fb else fa); g = ((tt * rate) % 1 < (0.45 if fb == 0 else 0.8)) & (tt < n_p / rate)
        tone = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * _lp(g.astype(float), 200)
        w(f"alarm_tone_{k + 1}", _reverb(_lp(tone, 5000), t60=0.4, wet=0.15, seed=k), -8)
    for k in range(10):   # data blips / telemetry ticks
        n_b = 1 + k % 3; y = np.zeros(int(0.5 * SR))
        for j in range(n_b):
            ln = int(rng.uniform(0.025, 0.07) * SR); tt = np.arange(ln) / SR; f0 = rng.uniform(1100, 3200)
            put(y, np.sin(2 * np.pi * f0 * tt * (1 + rng.uniform(-0.15, 0.15) * tt / tt[-1])) * env(ln, 0.002, rng.uniform(25, 60)), 0.07 * j)
        w(f"data_blip_{k}", y, -6)
    for k in range(4):   # telemetry scan: chirp sweep + filtered noise sweep
        T = rng.uniform(0.7, 1.3); n = int(T * SR); tt = np.arange(n) / SR; lo, hi = rng.uniform(300, 700), rng.uniform(2500, 5000)
        f = lo * (hi / lo) ** (tt / T) if k % 2 == 0 else hi * (lo / hi) ** (tt / T)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + _bp(rng.standard_normal(n), 1500, 7000) * 0.15
        w(f"scan_sweep_{k}", y * np.sin(np.pi * tt / T) ** 2, -6)
    for k in range(8):   # soft wipes / whooshes for mask reveals (band-pass sweep of noise)
        T = rng.uniform(0.45, 1.0); n = int(T * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n); y = np.zeros(n)
        for s in range(8):
            a, b = s * n // 8, (s + 1) * n // 8; c = 300 + (4500 if k % 2 else 2500) * np.sin(np.pi * (s + 0.5) / 8)
            y[a:b] = _bp(x, c * 0.6, min(c * 1.6, 20000))[a:b]
        w(f"mask_wipe_{k}", _lp(y, 9000) * np.sin(np.pi * tt / T) ** 1.6, -4)
    for k in range(4):   # depth push: low whoosh + sub swell
        T = rng.uniform(0.9, 1.5); n = int(T * SR); tt = np.arange(n) / SR
        y = _lp(rng.standard_normal(n), 700 + 200 * k) * 0.8 + np.sin(2 * np.pi * np.cumsum(38 + 25 * tt / T) / SR) * 0.6
        w(f"depth_push_{k}", y * (tt / T) ** 1.5 * np.minimum(1, (T - tt) / 0.12), -4)
    for k in range(3):   # focus pull: airy shimmer rising
        T = 1.2; n = int(T * SR); tt = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * (f * (1 + 0.5 * tt / T)) * tt) / (j + 1) for j, f in enumerate(rng.uniform(1800, 4200, 4)))
        y = y * 0.2 + _bp(rng.standard_normal(n), 4000, 11000) * 0.12
        w(f"focus_pull_{k}", _reverb(y * np.sin(np.pi * tt / T), t60=1.0, wet=0.35, seed=k), -10)
    for k in range(4):   # underline draw: pen / marker scratch
        T = rng.uniform(0.5, 0.9); n = int(T * SR); tt = np.arange(n) / SR
        jit = 0.6 + 0.4 * _lp(np.abs(rng.standard_normal(n)), 40) / 0.5
        y = _bp(rng.standard_normal(n), 2500, 9000) * np.clip(jit, 0, 1.4) * np.minimum(1, np.minimum(tt / 0.03, (T - tt) / 0.08))
        w(f"underline_draw_{k}", y, -10)
    for k in range(4):   # leader callout: tick + tiny ping
        y = np.zeros(int(0.7 * SR)); put(y, _shift(light[(k + 2) % len(light)], 12) * 0.5, 0.0)
        ln = int(0.4 * SR); tt = np.arange(ln) / SR; put(y, np.sin(2 * np.pi * rng.uniform(1800, 2600) * tt) * env(ln, 0.002, 12) * 0.5, 0.01)
        w(f"leader_tick_{k}", _reverb(y, t60=0.7, wet=0.25, seed=k), -6)
    for k in range(4):   # red milestone: low thump + dark tone
        y = np.zeros(int(1.8 * SR)); tt = np.arange(int(1.6 * SR)) / SR
        put(y, np.sin(2 * np.pi * rng.uniform(42, 55) * tt) * np.exp(-tt * 4), 0.0)
        put(y, np.sin(2 * np.pi * rng.uniform(180, 260) * tt) * np.exp(-tt * 2.2) * 0.25, 0.0)
        put(y, _shift(soft[k % len(soft)], -8) * 0.6, 0.0) if soft else None
        w(f"milestone_thud_{k}", _reverb(y, t60=1.5, wet=0.25, seed=k), -3)
    for k in range(3):   # spotlight dim: downward filtered sweep
        T = 1.1; n = int(T * SR); tt = np.arange(n) / SR; f = 900 * (0.25) ** (tt / T)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + _lp(rng.standard_normal(n), 600) * 0.4
        w(f"spotlight_dim_{k}", y * np.sin(np.pi * tt / T), -6)
    for k in range(6):   # sub hits
        T = 2.2; tt = np.arange(int(T * SR)) / SR; f = rng.uniform(55, 70) * (0.55) ** (tt / 0.6)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * rng.uniform(1.6, 3.0)) + _lp(rng.standard_normal(len(tt)), 200) * np.exp(-tt * 12) * 0.5
        w(f"sub_hit_{k}", y, -2)
    for k in range(4):   # risers
        T = rng.uniform(1.6, 3.0); n = int(T * SR); tt = np.arange(n) / SR
        y = _bp(rng.standard_normal(n), 400, 8000) * (tt / T) ** 2 * 0.5 + np.sin(2 * np.pi * np.cumsum(200 * 4 ** (tt / T)) / SR) * (tt / T) ** 2 * 0.25
        w(f"riser_{k}", y * np.minimum(1, (T - tt) / 0.05), -5)
    for k in range(4):   # paper page lift / slide
        T = rng.uniform(0.5, 0.9); n = int(T * SR); tt = np.arange(n) / SR
        cr = (rng.random(n) > 0.995) * rng.standard_normal(n) * 1.5
        y = (_bp(rng.standard_normal(n), 1200, 8000) * 0.4 + _bp(cr, 2000, 9000)) * np.sin(np.pi * tt / T) ** 0.7
        w(f"page_lift_{k}", y, -8)
    for k in range(4):   # unit trip: power-down whine + clunk
        T = 1.8; n = int(T * SR); tt = np.arange(n) / SR; f = rng.uniform(700, 1100) * (0.12) ** (tt / T)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.2) * 0.35; put(y, _shift(heavy[(k + 3) % len(heavy)], -6) * 0.7, rng.uniform(0.9, 1.3))
        w(f"unit_trip_{k}", y, -4)
    for k in range(4):   # more ice cracks (2..5)
        n = int(3 * SR); y = np.zeros(n)
        for t in np.sort(rng.uniform(0.05, 2.8, int(rng.uniform(25, 60)))):
            ln = int(rng.uniform(0.004, 0.03) * SR); put(y, _bp(rng.standard_normal(ln) * np.exp(-np.arange(ln) / ln * 6), rng.uniform(1200, 3500), 10000) * rng.uniform(0.2, 1), t)
        w(f"ice_crackle_{k + 2}", _reverb(y, t60=0.6, wet=0.2, seed=k))
    for k in range(3):   # more wind (2..4)
        n = int(12 * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n); e = np.clip(0.4 + _lp(np.abs(rng.standard_normal(n)), 0.25 + 0.1 * k) * 1.4, 0.2, 1.6)
        y = (_bp(x, 120 + 60 * k, 800) + _bp(x, 900, 3000 + 600 * k) * 0.3) * e * np.minimum(1, np.minimum(tt, 12 - tt))
        w(f"wind_gust_{k + 2}", y, -6)
    for k in range(2):   # gas / steam hiss
        n = int(6 * SR); tt = np.arange(n) / SR
        w(f"gas_hiss_{k}", _bp(rng.standard_normal(n), 2000 + 1500 * k, 12000) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.4 * tt)) * np.minimum(1, np.minimum(tt / 0.3, (6 - tt) / 0.3)), -8)
    for k in range(3):   # stamp / doc thump
        y = np.zeros(int(0.8 * SR)); put(y, _shift(soft[(k + 1) % len(soft)], -3) if soft else _shift(medium[k], -10), 0.0)
        w(f"doc_stamp_{k}", _reverb(_lp(y, 5000), t60=0.4, wet=0.15, seed=k), -4)
    for k in range(2):   # transformer 120 Hz buzz (magnetostriction) beds
        n = int(8 * SR); tt = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * 120 * h * tt + rng.uniform(0, 6)) / h ** (1.1 + 0.3 * k) for h in (1, 2, 3, 4, 5, 6))
        w(f"transformer_buzz_{k}", y * (0.9 + 0.1 * np.sin(2 * np.pi * 0.25 * tt)) * np.minimum(1, np.minimum(tt / 0.5, (8 - tt) / 0.5)), -10)
    print("synth_grid ->", SYN, len(list(SYN.glob("*.wav"))), "files")


if __name__ == "__main__":
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    cmd = sys.argv[1] if len(sys.argv) > 1 else "index"
    if cmd == "synth": synth()
    elif cmd == "synth_grid": synth_grid()
    elif cmd == "index": index()
    elif cmd == "find":
        for i in find(*sys.argv[2:], doc_only=False): print(f"{i['dur']:6.2f}s {i['licence']:14s} doc={i['doc_ok']!s:5s} {i['id']}  {i['tags']}")
