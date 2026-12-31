"""The content frame of EVERY film (version 2.0, owner 2026-12-30: the place today is the subject, history only a tool). references/content.md explains it.

    python content.py <script.json>     BEFORE the owner reads the narration, together with frame.py; gate 1 asks again"""
import json, re, sys

WORDS = (360, 700); PAST = 1 / 3; KNOWN = ("VERIFIED", "SUPPORTED", "UNCERTAIN"); CAN = ("HIGH", "MEDIUM", "LOW")
ROLES = ("establishing", "spatial", "human", "detail", "action", "atmosphere", "final")
THINGS = ("bridge", "tower", "church", "cathedral", "mosque", "temple", "monastery", "castle", "palace", "fort", "theatre", "library", "station", "lighthouse", "monument", "statue", "tomb", "house", "arena", "ruin", "gate", "market hall", "abbey", "dam",
          "building", "square", "street", "neighbourhood", "garden", "park", "harbor", "market", "village", "island", "beach", "lake", "waterfall", "canyon", "mountain", "cave", "valley")      # one place with one name; a city, region or country is not on the list
OWN_TOWN = ("village", "island")      # these may carry the same name as their town
SAID = re.compile(r"\b(said|says|admitted|claimed|according to|by his account|by her account|insisted)\b", re.I)
LECTURE = re.compile(r"(was|is) not (simply|just|only|merely)\b|it was a (fight|question|story|symbol) (over|of|about)|perhaps that is why|not because\b|stands as a|a testament to|more than just|reminds us", re.I)


def one_landmark(d):
    """owner 2026-12-29: from now on every film is about ONE landmark, never a whole city. [text]"""
    s = d.get("subject") or {}; name, town, kind = (str(s.get(k) or "").strip() for k in ("name", "town", "kind")); out = []
    if s.get("owner_city"): return []      # the owner's own order for a city, quoted (Porto new)
    if not (name and town and kind): return ["`subject` needs name, kind and town: every film is about ONE landmark"]
    if kind.lower() not in THINGS: out.append(f"'{kind}' is not one landmark: {', '.join(THINGS)}")
    if name.lower() == town.lower() and kind.lower() not in OWN_TOWN: out.append(f"'{name}' is the town itself: choose one landmark in it")
    if name.lower() not in d["lines"][0]["text"].lower(): out.append(f"the first sentence does not name '{name}'")
    return out


def both_ends(d):
    """Havana Capitol 2026-12-30: the owner approved a narration and only then I found that no free film shows the building lit at night. [text]"""
    e = d.get("ends") or {}; out = []
    for k, n, what in (("air", 2, "beautiful drone views of the landmark for the opening"), ("night", 1, "a wide moving view of the whole landmark lit at night for the last shot")):
        good = {x.get("url") for x in e.get(k) or [] if str(x.get("url", "")).startswith("http") and x.get("license") and x.get("at") is not None and x.get("seen")}
        if len(good) < n: out.append(f"`ends.{k}`: {len(good)} of {n} free films with {what} (url, at, license, seen = what the picture shows). Not found: choose another landmark or tell the owner BEFORE showing the narration")
    return out


def script(d):
    """[(code, line ids, text)] for a whole script.json"""
    L = d.get("lines", []); out = []; add = lambda ids, t: out.append(("CONTENT", tuple(ids), t)); low = lambda l: l["text"].lower()
    if not L: return [("CONTENT", (0,), "no narration")]
    for t in one_landmark(d) + both_ends(d): add([0], t)
    n = sum(len(l["text"].split()) for l in L)
    if not WORDS[0] <= n <= WORDS[1]: add([0], f"{n} words, the frame has {WORDS[0]} to {WORDS[1]}")
    if not str(d.get("question") or "").strip().endswith("?"): add([0], "`question` is empty: one question about the place itself that leads the whole film")
    A = d.get("angles") or []; chosen = [a for a in A if a.get("chosen")]
    if len(A) < 3 or any(not a.get("title") or not isinstance(a.get("score"), (int, float)) for a in A): add([0], "`angles`: at least three different ways to tell this place, each with title and score")
    elif len(chosen) != 1 or not chosen[0].get("why"): add([0], "`angles`: exactly one is `chosen`, with `why`")
    if odd := [l["id"] for l in L if l.get("when") not in ("now", "past")]: add(odd, "`when` is now or past: does the line speak of the place as it is today, or of history")
    else:
        old = sum(len(l["text"].split()) for l in L if l["when"] == "past")
        if old > n * PAST: add([0], f"{old} of {n} words are history, at most a third: the present is the experience")
        for l in L:
            if l["when"] == "past" and not l.get("explains"): add([l["id"]], "history without `explains`: which thing of today does it make clear? None: leave it out")
        if not any(l["when"] == "now" and "human" in (l.get("board") or {}).get("role", []) for l in L): add([0], "nobody uses the place today: one line at least about people there now")
    t = (d.get("thread") or "").lower()
    if not t: add([0], "`thread` is empty: the words that open the story, carry it and come back in the last line")
    else:
        if not any(t in low(l) for l in L[:3]): add([L[0]["id"]], f"'{t}' is not in the first three lines")
        if not any(t in low(l) for l in L[3:-1]): add([0], f"'{t}' is not used between opening and end: the story in the middle does not need the opening")
        if t not in low(L[-1]): add([L[-1]["id"]], f"the last line does not come back to '{t}'")
    for l in L:
        if m := LECTURE.search(l["text"]): add([l["id"]], f"'{m.group(0)}' explains what the viewer has just seen, or guesses: tell what happened")
        F = l.get("facts")
        if F is None: add([l["id"]], "`facts` missing: every claim with status and source, or an empty list when the line claims nothing")
        for f in F or []:
            if f.get("status") not in KNOWN: add([l["id"]], f"'{f.get('claim')}' is {f.get('status')}: only {', '.join(KNOWN)} may be spoken")
            elif not str(f.get("source", "")).startswith("http"): add([l["id"]], f"'{f.get('claim')}' has no source address")
            elif f["status"] == "UNCERTAIN" and not SAID.search(l["text"]): add([l["id"]], f"'{f.get('claim')}' is uncertain and spoken as a fact: say who tells it, or leave it out")
        b = l.get("board") or {}
        if gone := [k for k in ("purpose", "picture", "role", "can") if not b.get(k)]: add([l["id"]], f"storyboard without {', '.join(gone)}"); continue
        if bad := [r for r in b["role"] if r not in ROLES]: add([l["id"]], f"unknown role {', '.join(bad)}")
        if b["can"] not in CAN: add([l["id"]], f"`can` is {' or '.join(CAN)}")
        if b["can"] == "LOW" and not b.get("instead"): add([l["id"]], "hard to film and no honest replacement written under `instead`")
    B = [(l["id"], (l.get("board") or {}).get("purpose", "").strip().lower()) for l in L]; seen = {}
    for i, p in B:
        if p and p in seen: add([seen[p], i], "two lines with the same visual purpose: the second adds nothing")
        seen.setdefault(p, i)
    if not any("human" in (l.get("board") or {}).get("role", []) for l in L): add([0], "no picture of people in the whole film")
    return out


if __name__ == "__main__":
    F = script(json.load(open(sys.argv[1], encoding="utf-8")))
    for c, n, t in F: print("BLOCK ", c, "-".join(map(str, n)), "|", t)
    print("CONTENT:", "PASS" if not F else f"{len(F)} BLOCKING"); sys.exit(bool(F))
