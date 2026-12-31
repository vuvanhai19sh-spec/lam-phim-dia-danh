"""Check title, thumbnail words, description, chapters and Shorts before delivery.  python pack.py <film dir> <film>
Reads packaging.json (references/files.md); the texts are written with the yt-* skills, the rules are checked here."""
import json, re, sys
from pathlib import Path

STOP = set("the a an of for to in on and or is are with your you my i this that it how what why his her at by".split())
words = lambda t: re.findall(r"[^\W_]+", t.lower())
content = lambda t: set(words(t)) - STOP


def sec(t):
    s = 0
    for p in str(t).split(":"): s = s * 60 + int(p)
    return s


def check(P, lines, total):
    """faults as (code, text)"""
    F = []; add = lambda c, t: F.append((c, t)); title, thumb = P.get("title", ""), P.get("thumb", "")
    if not 0 < len(title) <= 60: add("TITLE_LENGTH", f"{len(title)} characters, 1 to 60 fit in search")
    if sum(len(w) > 2 and w.isupper() for w in title.split()) > 2: add("TITLE_SHOUTS", title)
    if not 0 < len(words(thumb)) <= 3: add("THUMB_WORDS", f"{len(words(thumb))} words, 1 to 3 are readable")
    if content(title) & content(thumb): add("THUMB_REPEATS", ", ".join(sorted(content(title) & content(thumb))))
    top = [x for x in P.get("description", "").splitlines() if x.strip()][:2]; seen = content(title + " " + " ".join(top)); Q = P.get("queries", [])
    if len(Q) != 3: add("QUERIES", f"{len(Q)} search queries, 3 are needed")
    for q in Q:
        if content(q) - seen: add("QUERY_MISSED", f"'{q}': {', '.join(sorted(content(q) - seen))} not in the title or the first two lines")
    if len(P.get("tags", [])) > 15: add("TAGS", f"{len(P['tags'])} tags, 15 are plenty")
    C = [sec(t) for t, _ in P.get("chapters", [])]
    if len(C) < 3 or C[0] != 0 or any(b - a < 10 for a, b in zip(C, C[1:] + [total])): add("CHAPTERS", "YouTube wants 0:00 first, 3 or more, 10 s each")
    for t, n in P.get("chapters", []):
        if len(n.split()) > 7: add("CHAPTER_NAME", n)
    at = {l["id"]: l for l in lines}; S = P.get("shorts", [])
    if len(S) < 3: add("SHORTS", f"{len(S)} Shorts, 3 are needed")
    for s in S:
        if s["from"] not in at or s["to"] not in at: add("SHORT_LINE", f"{s['from']}-{s['to']} is not in the film"); continue
        d = at[s["to"]]["t1"] - at[s["from"]]["t0"]
        if not 20 <= d <= 55: add("SHORT_LENGTH", f"{s['from']}-{s['to']} lasts {d:.0f} s, 20 to 55 are wanted")
        if not s.get("first_line"): add("SHORT_OPENING", f"{s['from']}-{s['to']} has no first line of its own")
    return F


def main(D, film):
    from gate import load, md5
    D = Path(D); P = load(D / "packaging.json", {}); p = load(D / "03_STORY/plan.json"); F = check(P, p["lines"], p["total"])
    (D / "_gate/pack.json").write_text(json.dumps(dict(ok=not F, film_md5=md5(film), packaging_md5=md5(D / "packaging.json") if P else None, faults=F), ensure_ascii=False, indent=1), encoding="utf-8")
    [print(*f) for f in F]; print("PACK:", "FAIL" if F else "PASS"); return not F


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
