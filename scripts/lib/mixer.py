"""Cue-sheet mixer: action / event sounds, ambience beds and a real music track with dynamics.

Stems written to <work>/audio (resolve_bridge exports them):
  voice_raw.wav   narration + quoted voices (built by the episode)
  sfx.wav         transition sounds only (whoosh on 2D<->3D cuts, turning-point hits): self_audit SA3 reads this stem
  foley.wav       diegetic action / event sounds + ambience beds (chain, scrape, snap, UI ticks, sea, seabed)
  music.wav       music bed with a level envelope: swells in the lead-in, at chapter breaths and the tail, dips at ⏸

Reference grammar (docs/REFERENCE_PRESENTATION_GRAMMAR.md): bed about 5 dB under the voice, mix LRA 4-6 LU
(v5 was 2.0), voice almost continuous. Every visible action should be heard (owner 2026-12-11), but quietly:
foley sits -20 to -30 dB under the voice peak; it explains, it never competes.

A cue: {"tag": ("chain",) | "file": path, "at": s, "db": gain, "align": "onset"|"peak"|"start", "dur": s|None,
        "fade": s, "stem": "foley"|"sfx", "seed": n, "kind": label for sfx_plan.json, "pitch": semitones}
"""
from __future__ import annotations

import json, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound_library as SL  # noqa: E402

SR = SL.SR


def _fit(x, n, fade):
    x = x[:n] if len(x) >= n else np.concatenate([x, np.zeros(n - len(x), np.float32)])
    f = int(fade * SR)
    if f and len(x) > 2 * f: x[-f:] *= np.linspace(1, 0, f); x[:min(f // 4, len(x))] *= np.linspace(0, 1, min(f // 4, len(x)))
    return x


def loop_to(x, n, xfade=1.0):
    """loop an ambience to n samples with equal-power crossfades"""
    if len(x) >= n: return x[:n].copy()
    f = max(1, min(int(xfade * SR), len(x) // 3)); out = x.copy()
    while len(out) < n:
        a = np.sqrt(np.linspace(1, 0, f)); b = np.sqrt(np.linspace(0, 1, f))
        out = np.concatenate([out[:-f], out[-f:] * a + x[:f] * b, x[f:]])
    return out[:n]


def _capped(c, k, seed0, used, max_uses):
    """resolve a cue to a library item, never using one file more than max_uses times per video (owner 2026-12-12).
    A fixed-file cue over the cap falls back to c["alt"] tags; a tag cue walks the candidates from its seed."""
    if "file" in c:
        fid = Path(c["file"]).stem
        if max_uses is None or used.get(fid, 0) < max_uses or not c.get("alt"):
            return {"path": c["file"], "id": fid, "onset_s": 0, "peak_s": 0, "licence": c.get("licence", "?")}
        tags = tuple(c["alt"])
    else:
        tags = tuple(c["tag"])
    s = c.get("seed", seed0 + k)
    for tg in [tags] + ([tuple(c["alt"])] if c.get("alt") and "tag" in c else []):
        cand = sorted(SL.find(*tg, max_dur=c.get("max_dur")), key=lambda i: i["id"])
        for j in range(len(cand)):
            it = cand[(s + j) % len(cand)]
            if max_uses is None or used.get(it["id"], 0) < max_uses: return it
    if c.get("optional"): return None
    raise KeyError(f"every sound for {tags} already used {max_uses}x (or none exists); add variants (sound_library.synth_grid)")


def render_cues(cues, total, seed0=0, max_uses=None):
    """-> {"foley": array, "sfx": array}, resolved cue list (with file ids, for sfx_plan.json).
    max_uses: per-file cap for the whole video (EP_009 v3+: 2); a looped bed counts as one use."""
    N = int(total * SR); st = {"foley": np.zeros(N, np.float32), "sfx": np.zeros(N, np.float32)}; done = []; used = {}
    for k, c in enumerate(cues):
        it = _capped(c, k, seed0, used, max_uses)
        if it is None: continue   # optional accent: the library has no unused variant left, stay quiet rather than repeat
        used[it["id"]] = used.get(it["id"], 0) + 1
        x = SL.load(it["path"])
        if c.get("pitch"): x = SL._shift(x, c["pitch"])
        if c.get("lp"): x = SL._lp(x, c["lp"]).astype(np.float32)
        if c.get("dur"):
            n = int(c["dur"] * SR); x = loop_to(x, n) if c.get("loop") else _fit(x, n, c.get("fade", 0.3))
            if c.get("loop"): x = _fit(x, n, c.get("fade", 0.8))
        off = {"onset": it.get("onset_s", 0), "peak": it.get("peak_s", 0), "start": 0}[c.get("align", "onset")]
        a = int((c["at"] - off) * SR); x = x * 10 ** (c["db"] / 20) / (np.abs(x).max() + 1e-9)
        if a < 0: x, a = x[-a:], 0
        n = min(len(x), N - a)
        if n > 0: st[c.get("stem", "foley")][a:a + n] += x[:n]
        done.append({"kind": c.get("kind", c["tag"][0] if "tag" in c else "file"), "t": c["at"], "at": round(c["at"] - off, 3), "db": c["db"],
                     "stem": c.get("stem", "foley"), "sound": it["id"], "licence": it.get("licence")})
    return st, done


def music_bed(track_path, total, start_s=0.0, level_db=-24.0, swells=(), dips=(), fade_in=1.2, fade_out=1.6):
    """music at level_db (peak-normalised), envelope: swells [(t0, t1, +db)], dips [(t, dur)] gate to silence"""
    x = SL.load(track_path); x = x[int(start_s * SR):]; N = int(total * SR); x = loop_to(x, N, 2.0)
    env = np.full(N, level_db, np.float32); t = np.arange(N) / SR
    for t0, t1, g in swells:   # raised-cosine shoulders 0.8 s
        r = np.clip(np.minimum((t - t0 + 0.8) / 0.8, (t1 + 0.8 - t) / 0.8), 0, 1); env += g * (0.5 - 0.5 * np.cos(np.pi * r))
    gate = np.ones(N, np.float32)
    for td, dd in dips: gate[int(td * SR): int((td + dd) * SR)] = 0.0
    from scipy.ndimage import uniform_filter1d
    gate = uniform_filter1d(gate, int(0.08 * SR))
    fade = np.clip(np.minimum(t / fade_in, (total - t) / fade_out), 0, 1)
    return (x / (np.abs(x).max() + 1e-9) * 10 ** (env / 20) * gate * fade).astype(np.float32)


def mix(aud, voice, music, foley, sfx, target_lufs=-14.0, duck=True):
    """write stems + mix.wav (sidechain: music and the ambience part of foley duck under the voice), loudnorm 2-pass (TP -2.0: the AAC encode adds ~0.6 dB overshoot)"""
    st = lambda y: np.stack([y, y], 1).astype(np.float32)
    for n, y in (("voice_raw", voice), ("music", music), ("foley", foley), ("sfx", sfx)): sf.write(str(aud / f"{n}.wav"), st(y), SR, subtype="FLOAT")
    pre = aud / "mix_pre.wav"
    sc = "[0:a]asplit=3[v][k1][k2];[1:a][k1]sidechaincompress=threshold=0.02:ratio=4:attack=60:release=900:makeup=1[m];" \
         "[2:a][k2]sidechaincompress=threshold=0.02:ratio=2:attack=30:release=500:makeup=1[f];[v][m][f][3:a]amix=inputs=4:duration=first:normalize=0" if duck else \
         "[0:a][1:a][2:a][3:a]amix=inputs=4:duration=first:normalize=0"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + sum([["-i", str(aud / f"{n}.wav")] for n in ("voice_raw", "music", "foley", "sfx")], []) +
                   ["-filter_complex", sc, "-ar", "48000", str(pre)], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", f"loudnorm=I={target_lufs}:TP=-2.0:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(pre), "-af",
                    f"loudnorm=I={target_lufs}:TP=-2.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
                    f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", "48000", str(aud / "mix.wav")], check=True)
    return aud / "mix.wav", float(j["input_lra"])
