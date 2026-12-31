"""Is every sentence of the narration really heard in the finished film, whole and at its place?   python speech.py <film dir> <film>

Transcribes the finished sound (faster-whisper, CPU) and compares it line by line with the plan. Writes _gate/speech.json; `gate.py deliver` refuses a film without it.
It judges words and time, not the beauty of the voice. Rare names are often misheard: listen to a line that is reported before changing it."""
import difflib, hashlib, json, os, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np
LINE, WHOLE = .5, .85      # how much of one line, and of the whole text, has to be heard
plain = lambda t: re.findall(r"[a-z]+|\d+", unicodedata.normalize("NFKD", t.replace("'", "").replace("\u2019", "")).encode("ascii", "ignore").decode().lower())


def compare(lines, heard):
    """lines: [{id, text, t0, t1}], heard: [(word, start, end)]. Returns (share of the text that was heard, faults)"""
    W = [(p, a, b) for w, a, b in heard for p in plain(w)]; ref = [(p, i) for i, l in enumerate(lines) for p in plain(l["text"])]; hit = [[] for _ in lines]; total = [0] * len(lines); out = []
    for _, i in ref: total[i] += 1
    for m in difflib.SequenceMatcher(None, [p for p, _ in ref], [w[0] for w in W], autojunk=False).get_matching_blocks():
        for k in range(m.size): hit[ref[m.a + k][1]].append(W[m.b + k])
    for l, h, n in zip(lines, hit, total):      # end of the first and start of the last word: the recogniser stretches the outer sides into the pauses
        if len(h) < LINE * n: out.append(("NOT_HEARD", l["id"], f"only {len(h)} of {n} words heard: {l['text']}"))
        elif h[0][2] < l["t0"] - .1 or h[0][1] > l["t0"] + 1.5 or h[-1][1] > l["t1"] + .5 or h[-1][2] < l["t1"] - 1.5: out.append(("OUT_OF_PLACE", l["id"], f"heard at {h[0][1]:.1f}-{h[-1][2]:.1f} s, planned {l['t0']:.1f}-{l['t1']:.1f} s"))
    share = sum(map(len, hit)) / max(1, len(ref))
    if share < WHOLE: out.append(("UNCLEAR", "0", f"only {share:.0%} of the narration is understood"))
    extra = len(W) - sum(map(len, hit))
    if extra > .25 * len(ref): out.append(("EXTRA_WORDS", "0", f"{extra} words that are not in the narration"))
    return round(share, 3), out


def names(lines, heard, name):
    """the place is what the film is about: every time the narration says its name, the name must be heard (its first three letters are enough: a silent last letter is no fault)"""
    key = {p for p in plain(name) if len(p) > 2}; W = [p for w, _, _ in heard for p in plain(w)]; ref = [(p, l["id"]) for l in lines for p in plain(l["text"])]; out = []
    for tag, a, b, c, d in difflib.SequenceMatcher(None, [p for p, _ in ref], W, autojunk=False).get_opcodes():
        if tag != "equal": out += [("NAME", i, f"'{p}' is heard as '{' '.join(W[c:d]) or 'nothing'}': try another spelling in voice_settings.json") for p, i in ref[a:b] if p in key and not any(w[:3] == p[:3] for w in W[c:d])]
    return out


def really_there(film, voice, t0, rate=16000):
    """The recognition can be wrong about time (film 11: first words stretched into long pauses). The recording itself is the judge:
    it lies in the film within .1 s of its planned start, and its beginning, middle and end are all there. film, voice: mono samples"""
    a = max(0, int((t0 - 2) * rate)); z = film[a:a + len(voice) + 4 * rate].astype(np.float64); y = voice.astype(np.float64)
    if len(z) < len(y) or not len(y): return False
    n = 1 << int(np.ceil(np.log2(len(z) + len(y)))); c = np.fft.irfft(np.fft.rfft(z, n) * np.conj(np.fft.rfft(y, n)), n)[:len(z) - len(y) + 1]; i = int(np.argmax(c))
    if abs((a + i) / rate - t0) > .1: return False
    parts = [(np.sum(v * v) / np.sum(y * y), float(np.sum(u * v) / np.sqrt(np.sum(u * u) * np.sum(v * v) + 1e-12))) for u, v in zip(np.array_split(z[i:i + len(y)], 3), np.array_split(y, 3))] if y.any() else []
    return any(q >= .05 for q, _ in parts) and all(c > (.6 if q >= .05 else .3) for q, c in parts if q > .005)      # a silent part proves nothing, a fading last syllable is half covered by the background


def sound(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], stdout=-1).stdout, np.float32)


def main(D, film):
    from faster_whisper import WhisperModel
    from gate import load, md5
    x = sound(film); key = hashlib.md5(x.tobytes()).hexdigest(); old = load(D / "_gate/speech.json", {}); m = WhisperModel(os.environ.get("FILM_QC_WHISPER", "small.en"), device="cpu", compute_type="int8", cpu_threads=8)
    heard = [tuple(h) for h in old["heard"]] if old.get("sound_md5") == key else [(w.word, float(w.start), float(w.end)) for s in m.transcribe(x, beam_size=5, word_timestamps=True)[0] for w in s.words]      # same sound, same words: a new picture needs no new hearing
    P = load(D / "03_STORY/plan.json"); L = P["lines"]; share, bad = compare(L, heard); bad += names(L, heard, " ".join((P.get("title") or {}).get(k, "") for k in ("name", "country")))
    fine = []; hear = lambda y, a=0.: [(w.word, float(w.start) + a, float(w.end) + a) for s in m.transcribe(y, beam_size=5, word_timestamps=True)[0] for w in s.words]
    for b in list(bad):      # a second hearing: the recording at its place, and for a line not heard in the whole film also its words, heard alone
        l = next((l for l in L if l["id"] == b[1]), None); v = D / f"04_EDIT/voice/{b[1]}.wav"
        if b[0] == "NAME" or not l or not v.exists() or not really_there(x, sound(v), l["t0"]): continue
        a = max(0, l["t0"] - .4)
        if b[0] == "NOT_HEARD" and any(c == "NOT_HEARD" for c, _, _ in compare([l], hear(x[int(a * 16000):int((l["t1"] + .4) * 16000)], a))[1]): continue
        bad.remove(b); fine.append(b); print("clear ", *b[:2], "| the recording lies at its place in the film, the first hearing was wrong")
    (D / "_gate/speech.json").write_text(json.dumps(dict(film_md5=md5(film), sound_md5=key, ok=not bad, share=share, faults=bad, cleared=[b[1] for b in fine], heard=[[w.strip(), round(a, 2), round(b, 2)] for w, a, b in heard]), ensure_ascii=False, indent=1), encoding="utf-8")
    [print("BLOCK ", *b[:2], "|", b[2]) for b in bad]; print(f"SPEECH: {'PASS' if not bad else f'{len(bad)} BLOCKING'}, {share:.0%} of the words heard"); return not bad


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); sys.exit(0 if main(Path(sys.argv[1]).resolve(), Path(sys.argv[2])) else 1)
