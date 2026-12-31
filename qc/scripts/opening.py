"""The fixed opening of EVERY film: three shots, 14.7 seconds, always the same form (owner, 2026-12-26).

    0.0- 4.9 s  widest aerial view of the landmark; voice: "This is <name>, in <region>, <country>."
    4.9- 9.8 s  second view from the air; voice: the one surprising thing
    9.8-14.7 s  third view from the air; voice: the question of the film. The story starts at 14.7 s, not before.
    0.0-14.7 s  title over all three shots, bottom middle, large: NAME, below it COUNTRY (owner, 2026-12-29; before: small, bottom left, first shot only)

    python opening.py <picture> <out.jpg> <name> <country>     the title on a picture, to look at
The form is LOCKED (owner, 2026-12-27: "one form, locked hard, for every video"): sentence, times, letters and place of the title are the same in
every film; only name, region, country, the surprise and the question change. `faults` checks the plan, `seen` checks the finished film.
plan.json carries "title": {"name", "country", "t0", "t1"}; the renderer lays `overlay()` over the picture with `filters()`."""
import re, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SHOTS, SHOT, END = 3, 4.9, 14.7
T0, T1, FADE = 0., 14.7, .5      # the title stands through the whole opening
STANDS = .4
ON, OFF = (1.5, 3.8, 4.8, 5.0, 7.3, 9.7, 9.9, 12.2, 14.0), (14.8, 16.)
FONT = "C:/Windows/Fonts/georgia.ttf"


def overlay(name, country, w=2560, h=1440):
    """transparent picture with the title, bottom middle; one look for all films"""
    y, room = int(h * .825), int(w * .86); size = int(h * .125); name = name.upper()
    fit = lambda t, s, gap: (f := ImageFont.truetype(FONT, s), sum(f.getlength(c) + gap for c in t) - gap)
    while fit(name, size, size * .06)[1] > room: size -= 2
    small = int(h * .052)
    while fit(country.upper(), small, small * .30)[1] > room: small -= 1      # two countries in one line
    a = Image.new("RGBA", (w, h)); s = Image.new("L", (w, h), 0); d, e = ImageDraw.Draw(a), ImageDraw.Draw(s)
    def put(t, px, gap, base):
        f = ImageFont.truetype(FONT, px); q = (w - fit(t, px, gap)[1]) / 2
        for c in t: e.text((q, base), c, font=f, fill=235, anchor="ls", stroke_width=h // 240); d.text((q, base), c, font=f, fill=(255, 252, 244, 255), anchor="ls"); q += f.getlength(c) + gap
    put(name, size, size * .06, y); line = y + int(h * .026); half = int(w * .04); d.rectangle((w // 2 - half, line, w // 2 + half, line + max(2, h // 480)), fill=(255, 252, 244, 255)); put(country.upper(), small, small * .30, y + int(h * .098))
    shade = Image.new("RGBA", (w, h), (4, 10, 20, 0)); shade.putalpha(s.filter(ImageFilter.GaussianBlur(h // 90))); return Image.alpha_composite(shade, a)


def filters(t0=T0, t1=T1):
    """ffmpeg filter for the looped title picture before `overlay`"""
    return f"format=rgba,fade=t=in:st={t0}:d={FADE}:alpha=1,fade=t=out:st={t1 - FADE}:d={FADE}:alpha=1"


def strength(t):
    """how strongly the title is drawn at this second of the film, 0 to 1"""
    return min(1., max(0., min((t - T0) / FADE, (T1 - t) / FADE)))


def long(land):
    """the country as it may be spoken: a short form in the title may be said in full"""
    return "(USA|United States|United States of America)" if land.upper() in ("USA", "UNITED STATES") else re.escape(land)


def faults(plan, story):
    """list of what breaks the form; empty = the opening is right"""
    S, L, T, out = plan["shots"], plan["lines"], plan.get("title") or {}, []; info = {x["no"]: x for x in story}; name, land = T.get("name", ""), T.get("country", "")
    if not name or not land: return ["plan.json has no title with name and country"]
    if (T.get("t0"), T.get("t1")) != (T0, T1): out.append(f"the title stands from {T0} to {T1} s in every film, here {T.get('t0')} to {T.get('t1')}")
    first, short = L[0], re.sub(r"^the ", "", name, flags=re.I); form = rf"This is (the )?{re.escape(short)}, in (the )?[^,.]+(, (in )?| of )(the )?{long(land)}\."
    if re.search(r" and ", land): form = rf"This is (the )?{re.escape(short)}, (between|on the border of) (the )?{long(land)}\."      # a landmark on a border has two countries and no region (Niagara Falls, words approved by the owner 2026-12-30)
    if not re.fullmatch(form, first["text"].strip(), re.I) or first["t1"] > SHOT + .02 or not .3 <= first["t0"] <= 1: out.append(f'the first sentence must be "This is {name}, in <region>, {land}.", begin at .3 to 1 s and end by {SHOT} s')
    ask = next((l for l in L if l["text"].rstrip().endswith("?")), None)
    if not ask or ask["t1"] > END + .02: out.append(f"the question of the film must be spoken by {END} s")
    elif any(l["t0"] > ask["t0"] and l["t0"] < END - .02 for l in L): out.append(f"the story starts before {END} s")
    elif ask["t0"] < 2 * SHOT - .02: out.append(f"the question belongs to the third shot, from {2 * SHOT:.1f} s")
    elif len(L) > 1 and (L[1] is ask or L[1]["t0"] < SHOT - .02): out.append(f"the surprising thing belongs to the second shot, from {SHOT} s")
    if len(S) < SHOTS or any(s["frames"] != round(SHOT * 30) for s in S[:SHOTS]): out.append(f"the opening is {SHOTS} shots, {END} s")
    if low := [s["n"] for s in S[:SHOTS] if not info.get(s["n"], {}).get("drone")]: out.append(f"the opening is filmed from the air, all {SHOTS} shots; not from the air: {low}")
    return out


def stands(g, name, country):
    """how clearly the title of the form is drawn on this grey picture, at its own place and size: 1 = perfectly, 0 = not there"""
    g = cv2.resize(np.asarray(g), (1280, 720), interpolation=3).astype(np.float32); o = np.asarray(overlay(name, country, 1280, 720).split()[3], np.float32) * (np.asarray(overlay(name, country, 1280, 720).convert("L"), np.float32) > 120)
    y, x = np.where(o > 60); box = np.s_[y.min() - 4:y.max() + 5, x.min() - 4:x.max() + 5]; f = lambda z: (z - cv2.GaussianBlur(z, (0, 0), 6))[box]
    return float(np.corrcoef(f(g).ravel(), f(o).ravel())[0, 1])


def seen(film, title):
    """the same form on the finished file: the title stands through all three shots of the opening and is gone when the story starts"""
    c = cv2.VideoCapture(str(film)); r = {}
    for t in ON + OFF:
        c.set(1, round(t * c.get(5))); ok, x = c.read(); r[t] = stands(cv2.cvtColor(x, 6), title["name"], title["country"]) if ok else 0
    out = [f"the title of the form is not on the picture at {t} s ({r[t]:.2f}, needs {STANDS})" for t in ON if r[t] < STANDS]
    return out + [f"the title is still or already on the picture at {t} s ({r[t]:.2f})" for t in OFF if r[t] > STANDS], r


if __name__ == "__main__":
    im = Image.open(sys.argv[1]).convert("RGBA").resize((2560, 1440)); Image.alpha_composite(im, overlay(sys.argv[3], sys.argv[4])).convert("RGB").save(sys.argv[2], quality=93)
