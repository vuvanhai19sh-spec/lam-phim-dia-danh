"""The director's rules. ERROR stops the pipeline; WARN is a question the director must answer. Wording is for the owner (Vietnamese)."""
from __future__ import annotations
import re
from collections import Counter
from difflib import SequenceMatcher
from .schema import Coverage, Height, Material, Motion, Side, ShotType, UNKNOWN
CLOCK = {"DAWN": 0, "DAY": 1, "SUNSET": 2, "NIGHT": 3}
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()


def F(sev, code, at, text): return {"severity": sev, "code": code, "at": at, "text": text}


def thinking(script, thoughts):
    out = []; L = {x.line_id: x for x in script.lines}; seen = Counter(t.line_id for t in thoughts)
    out += [F("ERROR", "LINE_NOT_THOUGHT", k, "Câu này chưa được nghĩ cảnh") for k in L if not seen[k]]
    out += [F("ERROR", "UNKNOWN_LINE", k, "Không có câu này trong kịch bản") for k in seen if k not in L]
    out += [F("ERROR", "DUPLICATE_THOUGHT", k, "Một câu có hai bản nghĩ cảnh") for k, n in seen.items() if n > 1]
    for t in thoughts:
        x = L.get(t.line_id)
        if x and max(SequenceMatcher(None, norm(t.meaning), norm(s)).ratio() for s in (x.text, x.translation or x.text)) > .8: out.append(F("ERROR", "MEANING_IS_COPY", t.line_id, "Phần ý nghĩa chỉ chép lại lời, chưa phải suy nghĩ"))
        miss = [f for f in ("subject", "action", "location") if getattr(t, f) == UNKNOWN]
        if miss: out.append(F("WARN", "UNKNOWN_FACT", t.line_id, "Chưa xác định: " + ", ".join(miss)))
    return out


def neighbours(items, ident):
    """same rule for planned shots and real clips. UNKNOWN never counts as different"""
    out = []; view = lambda a: (a.shot_type, a.height, a.side)
    for n, b in enumerate(items):
        if not n: continue
        a = items[n - 1]; same_view = view(a) == view(b); same_subject = norm(a.subject) == norm(b.subject)
        if same_subject and same_view and norm(a.action) == norm(b.action): out.append(F("WARN" if b.repeat_reason else "ERROR", "SAME_SUBJECT_SAME_ANGLE", ident(b), f"Cùng chủ thể, cùng góc, cùng hành động với {ident(a)}" + (f". Lý do: {b.repeat_reason}" if b.repeat_reason else "")))
        elif same_view and a.motion == b.motion and b.motion != Motion.UNKNOWN: out.append(F("WARN", "SAME_CAMERA", ident(b), f"Cùng cỡ, độ cao, hướng và chuyển động với {ident(a)}, chỉ khác chủ thể"))
        if n > 1:
            t = items[n - 2:n + 1]
            if len({norm(x.subject) for x in t}) == 1 and len({view(x)[1:] for x in t}) == 1: out.append(F("ERROR" if not b.repeat_reason else "WARN", "THREE_SAME", ident(b), f"Ba cảnh liền cùng chủ thể, cùng độ cao và hướng: {', '.join(ident(x) for x in t)}"))
            elif len({view(x)[:2] for x in t}) == 1: out.append(F("WARN", "THREE_SAME_DISTANCE", ident(b), f"Ba cảnh liền cùng cỡ và độ cao: {', '.join(ident(x) for x in t)}"))
        if a.time_of_day in CLOCK and b.time_of_day in CLOCK and CLOCK[b.time_of_day] < CLOCK[a.time_of_day]: out.append(F("WARN", "TIME_BACK", ident(b), f"Lùi giờ từ {a.time_of_day} về {b.time_of_day}"))
    return out


def balance(items, prof, weight=lambda x: 1):
    T = sum(map(weight, items)) or 1; share = lambda f: sum(weight(x) for x in items if f(x)) / T; air = share(lambda x: x.height == Height.AERIAL); close = share(lambda x: x.shot_type == ShotType.CLOSE); out = []
    if air > prof.max_aerial_share: out.append(F("WARN", "TOO_MUCH_AERIAL", "cả phim", f"Cảnh từ trên cao chiếm {air:.0%}, mốc tham khảo {prof.max_aerial_share:.0%}"))
    if close < prof.min_close_share: out.append(F("WARN", "TOO_FEW_CLOSE", "cả phim", f"Cận cảnh chỉ {close:.0%}, mốc tham khảo {prof.min_close_share:.0%}"))
    lost = [c.value for c in Coverage if not any(x.coverage == c for x in items)]
    if lost: out.append(F("WARN", "COVERAGE_MISSING", "cả phim", "Cả phim không có loại hình: " + ", ".join(lost)))
    return out


def opening(items, parts, prof):
    if not prof.opening_aerial_only or not items: return []
    first = parts[items[0].line_id]; bad = [x for x in items if parts.get(x.line_id) == first and x.height != Height.AERIAL]; return [F("ERROR", "OPENING_NOT_AERIAL", x.shot_id, "Phần mở đầu của kênh này phải toàn cảnh từ trên cao") for x in bad]


def design(script, thoughts, shots, prof):
    out = []; T = {t.line_id: t for t in thoughts}; order = [x.line_id for x in script.lines]; parts = {x.line_id: x.part for x in script.lines}; ids = Counter(s.shot_id for s in shots)
    out += [F("ERROR", "DUPLICATE_SHOT", k, "Trùng mã cảnh") for k, n in ids.items() if n > 1]; bad = [s for s in shots if s.line_id not in T]
    if bad: return out + [F("ERROR", "SHOT_WITHOUT_THOUGHT", s.shot_id, "Cảnh này không bắt nguồn từ câu nào đã nghĩ") for s in bad]
    pos = [order.index(s.line_id) for s in shots]
    if pos != sorted(pos): out.append(F("ERROR", "ORDER", "cả phim", "Thứ tự cảnh không theo thứ tự câu"))
    for k, t in T.items():
        mine = [s for s in shots if s.line_id == k]; done = {s.shows for s in mine}
        out += [F("ERROR", "NEED_NOT_SHOWN", k, f"Chưa có cảnh cho: {x}") for i, x in enumerate(t.must_see, 1) if i not in done]
        out += [F("ERROR", "BAD_NEED", s.shot_id, "Trỏ tới hình không có trong phần nghĩ cảnh") for s in mine if s.shows > len(t.must_see)]
        if t.names_detail and not any(s.coverage == Coverage.DETAIL and s.shot_type == ShotType.CLOSE for s in mine): out.append(F("ERROR", "DETAIL_NOT_CLOSE", k, "Câu nhắc một chi tiết nhưng không có cận cảnh"))
    out += [F("ERROR", "3D_NOT_ALLOWED", s.shot_id, "Kênh này chỉ dùng footage thật") for s in shots if s.material == Material.RECONSTRUCTION_3D and not prof.allow_3d]
    out += [F("WARN", "NO_SEARCH_TERMS", s.shot_id, "Chưa có từ khóa tìm") for s in shots if s.material == Material.REAL and not s.search_terms]
    return out + opening(shots, parts, prof) + neighbours(shots, lambda s: s.shot_id) + balance(shots, prof)


def sequence(script, thoughts, shots, clips, prof):
    out = []; S = {s.shot_id: s for s in shots}; parts = {x.line_id: x.part for x in script.lines}; ident = lambda c: f"{c.shot_id} ({c.clip_id})"
    out += [F("WARN", "SHOT_NOT_FILLED", k, f"Chưa có footage: {s.subject}, {s.shot_type}") for k, s in S.items() if k not in {c.shot_id for c in clips}]
    for c in clips:
        s = S.get(c.shot_id); st = c.rights.status
        if st != "VERIFIED": out.append(F("ERROR", "RIGHTS_" + st, ident(c), "Không cho phép dùng" if st == "REJECTED" else "Chưa có bằng chứng quyền sử dụng"))
        if c.watermark and prof.block_watermark: out.append(F("ERROR", "WATERMARK", ident(c), "Có logo hoặc chữ chèn"))
        if c.watermark is None: out.append(F("WARN", "WATERMARK_UNCHECKED", ident(c), "Chưa kiểm logo"))
        if c.location_status != "CONFIRMED": out.append(F("WARN", "PLACE_" + c.location_status, ident(c), "Nơi quay chưa được xác nhận"))
        if s is None: out.append(F("WARN", "NOT_DESIGNED", ident(c), "Cảnh này không có trong thiết kế"))
        elif s.shot_type != c.shot_type: out.append(F("WARN", "TYPE_DIFFERS", ident(c), f"Thiết kế cần {s.shot_type}, footage là {c.shot_type}"))
        lo, hi = prof.shot_seconds
        if not lo <= c.screen_s <= hi + .05: out.append(F("WARN", "LENGTH", ident(c), f"Dài {c.screen_s:.1f} giây, mốc tham khảo {lo:g} đến {hi:g}"))
    use = Counter((c.clip_id, round(c.in_s)) for c in clips); out += [F("ERROR", "SAME_PICTURE_TWICE", k[0], "Dùng lại đúng đoạn hình này") for k, n in use.items() if n > 1]
    return out + opening(clips, parts, prof) + neighbours(clips, ident) + balance(clips, prof, lambda c: c.screen_s)
