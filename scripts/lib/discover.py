"""Footage discovery: Wikimedia Commons (video + stills) and Internet Archive (historical film).

Metadata only; nothing is downloaded here. Every candidate keeps its owner, licence and source page.
Only public domain, CC0 and CC BY items are marked "allowed". SA / NC / ND and unknown licences are
kept in the report as rejected, so a shortage of footage is visible rather than hidden.

    python engine/discover.py probe "San Francisco" "Venice"      # compare locations
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter

COMMONS = "https://commons.wikimedia.org/w/api.php"
IA_SEARCH = "https://archive.org/advancedsearch.php"
UA = {"User-Agent": "LocationDocumentaryEngine/0.1 (documentary footage research)"}
ALLOWED = re.compile(r"^(cc0( 1\.0)?|public domain|pd\b.*|cc by [1-4]\.\d( \w+)?)$", re.I)
FORBIDDEN = re.compile(r"\b(sa|nc|nd)\b", re.I)

# Section 4 of the brief: each footage group is searched separately.
GROUPS = {
    "aerial": ["aerial", "drone", "skyline", "from above"],
    "drone_move": ["drone flight", "flyover", "helicopter"],
    "ground": ["street", "walking", "traffic", "tram", "people"],
    "architecture": ["building", "bridge", "tower", "interior"],
    "historical": ["film 1900s", "historical film", "newsreel", "1906"],
}


def get_json(url: str, tries: int = 4) -> dict:
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read())
        except (urllib.error.URLError, TimeoutError) as e:
            if k == tries - 1:
                raise
            wait = 5 * (k + 1)
            if isinstance(e, urllib.error.HTTPError) and e.headers.get("Retry-After", "").isdigit():
                wait = int(e.headers["Retry-After"])
            time.sleep(wait)
    raise RuntimeError("unreachable")


def strip(h: str | None) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h or "")).strip()


def licence_ok(name: str) -> bool:
    return bool(ALLOWED.match(name.strip())) and not FORBIDDEN.search(name)


# Owners who state on their own page that their footage is NOT Creative Commons, whatever Commons says.
# the Dronalist (checked 2026-12-22): "No Creative Commons ... Content ID ... Unauthorized use will be claimed".
BLOCKED_OWNERS = ("the dronalist",)


def verify_rights(items: list[dict]) -> None:
    """Second gate, on the Commons page source. A licence label copied from YouTube/Vimeo/Flickr counts only when
    a Commons reviewer confirmed it; otherwise it is 'unverified' and must be checked on the original page."""
    todo = [c for c in items if c["provider"] == "commons" and c["allowed"]]
    by_id = {c["source_id"].split(":")[1]: c for c in todo}
    ids = list(by_id)
    for i in range(0, len(ids), 50):
        q = {"action": "query", "format": "json", "pageids": "|".join(ids[i:i + 50]), "prop": "revisions",
             "rvprop": "content", "rvslots": "main"}
        for pid, p in get_json(COMMONS + "?" + urllib.parse.urlencode(q))["query"]["pages"].items():
            text = p["revisions"][0]["slots"]["main"]["*"]
            c = by_id[pid]
            review = re.search(r"\{\{\s*(?:Licen[cs]e ?review|FlickreviewR|YouTubeReview|VimeoReview)\s*\|[^}]*", text, re.I)
            imported = re.search(r"\{\{\s*(?:From (?:YouTube|Vimeo)|YouTube CC-BY)|youtube\.com|youtu\.be|vimeo\.com|flickr\.com", text, re.I)
            if any(b in c["owner"].lower() for b in BLOCKED_OWNERS):
                c["rights"], c["allowed"] = "blocked_by_owner", False
            elif c["licence"].lower().startswith(("public domain", "pd")):
                c["rights"] = "public_domain_claim"
            elif re.search(r"\{\{\s*own\b|\{\{int:own-work", text, re.I):
                c["rights"] = "own_work"
            elif review:
                c["rights"] = "reviewed"
            else:
                c["rights"] = "unverified" if imported else "stated_on_commons"
                c["allowed"] = not imported


def commons(query: str, kind: str = "video", limit: int = 50) -> list[dict]:
    """kind: 'video' or 'bitmap' (stills)"""
    q = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
         "gsrsearch": f"filetype:{kind} {query}", "gsrlimit": limit, "prop": "videoinfo",
         "viprop": "url|size|mime|extmetadata"}
    pages = get_json(COMMONS + "?" + urllib.parse.urlencode(q)).get("query", {}).get("pages", {})
    out = []
    for p in pages.values():
        info = (p.get("videoinfo") or [None])[0]
        if not info:
            continue
        m = info.get("extmetadata", {})
        val = lambda k: strip(str(m.get(k, {}).get("value", "")))
        lic = val("LicenseShortName")
        out.append({"source_id": f"commons:{p['pageid']}", "provider": "commons", "kind": kind, "title": p["title"],
                    "url": info["url"], "source_reference": info["descriptionurl"], "width": info.get("width"),
                    "height": info.get("height"), "bytes": info.get("size"), "duration": info.get("duration"),
                    "licence": lic, "licence_url": val("LicenseUrl"), "owner": val("Artist"), "date": val("DateTimeOriginal"),
                    "description": val("ImageDescription")[:500], "allowed": licence_ok(lic)})
    return out


def archive_org(query: str, limit: int = 50) -> list[dict]:
    """Prelinger and other items that carry an explicit public-domain / CC licence URL."""
    q = urllib.parse.urlencode({"q": f"({query}) AND mediatype:movies AND (collection:prelinger OR licenseurl:*publicdomain*)",
                                "rows": limit, "output": "json"})
    fl = "".join(f"&fl[]={f}" for f in ("identifier", "title", "licenseurl", "creator", "date", "description", "collection"))
    docs = get_json(IA_SEARCH + "?" + q + fl)["response"]["docs"]
    out = []
    for d in docs:
        lic = d.get("licenseurl") or ""
        desc = d.get("description", "")
        out.append({"source_id": f"ia:{d['identifier']}", "provider": "archive.org", "kind": "video", "title": d.get("title", ""),
                    "url": None, "source_reference": f"https://archive.org/details/{d['identifier']}", "licence": lic,
                    "owner": str(d.get("creator", "")), "date": str(d.get("date", "")),
                    "description": strip(desc if isinstance(desc, str) else " ".join(desc))[:500],
                    "allowed": "publicdomain" in lic})
    return out


def discover(place: str, extra: dict[str, list[str]] | None = None) -> list[dict]:
    seen: dict[str, dict] = {}
    groups = {g: list(q) for g, q in GROUPS.items()}
    for g, q in (extra or {}).items():
        groups.setdefault(g, []).extend(q)
    for group, terms in groups.items():
        for term in terms:
            for c in commons(f'"{place}" {term}'):
                seen.setdefault(c["source_id"], c).setdefault("groups", set()).add(group)
            time.sleep(0.5)
    for c in commons(f'"{place}"', limit=200):
        seen.setdefault(c["source_id"], c).setdefault("groups", set())
    for c in archive_org(f'title:"{place}"'):
        seen.setdefault(c["source_id"], c).setdefault("groups", set()).add("historical")
    out = list(seen.values())
    for c in out:
        c["groups"] = sorted(c["groups"])
    verify_rights(out)
    return out


def probe(places: list[str]):
    for place in places:
        c = discover(place)
        ok = [x for x in c if x["allowed"]]
        res = Counter("4K" if (x.get("height") or 0) >= 2160 else "2.7K" if (x.get("height") or 0) >= 1440 else
                      "1080p" if (x.get("height") or 0) >= 1080 else "720p" if (x.get("height") or 0) >= 720 else "low/unknown" for x in ok)
        print(f"\n{place}: {len(c)} found, {len(ok)} allowed {dict(res)} groups {dict(Counter(g for x in ok for g in x['groups']))}")
        print("  rejected licences:", Counter(x["licence"] or "none" for x in c if not x["allowed"]).most_common(6))
        for x in sorted(ok, key=lambda x: -(x.get("height") or 0))[:25]:
            print(f"   {x.get('width')}x{x.get('height')} {x.get('duration') or 0:.0f}s {(x.get('bytes') or 0)/1e6:.0f}MB [{x['licence'][:14]}/{x.get('rights','')}] {x['owner'][:18]} | {x['title'][:90]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "probe":
        probe(sys.argv[2:])
