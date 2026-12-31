"""python -m brain.report <project folder>      -> shotlist.html for the owner (Vietnamese)"""
import html, json, sys
from pathlib import Path
VI = dict(WIDE="Toàn", MEDIUM="Trung", CLOSE="Cận", TIMELAPSE="Timelapse", FRONT="trước", BACK="sau", LEFT="trái", RIGHT="phải", TOP="từ trên xuống", LOW="từ dưới lên", AERIAL="Trên cao", ELEVATED="Hơi cao", EYE="Ngang mắt", GROUND="Sát đất", PUSH_IN="tiến vào", PULL_OUT="lùi ra", PAN_LEFT="lia trái", PAN_RIGHT="lia phải", TILT="ngẩng, cúi", ZOOM_IN="zoom gần", ZOOM_OUT="zoom xa", TRACKING="đi theo", ORBIT="vòng quanh", STATIC="đứng yên", UNKNOWN="chưa rõ", CONTEXT="Bối cảnh", SUBJECT="Đối tượng", DETAIL="Chi tiết", HUMAN_ACTION="Con người")
CSS = "@page{size:A4;margin:13mm}body{font:10pt 'Segoe UI',Arial;line-height:1.42;color:#1c1c1c}h1{font-size:20pt;margin:0 0 3pt}h2{font-size:14pt;color:#1f5f8a;margin:15pt 0 4pt;break-after:avoid}.l{break-inside:avoid;margin:0 0 9pt}.l p{margin:0 0 2pt}.m{color:#555}table{border-collapse:collapse;width:100%;font-size:8.8pt;margin-top:3pt}td{border-top:1px solid #ddd;padding:3pt 5pt;vertical-align:top}td:nth-child(1){width:9mm;font-weight:600}td:nth-child(2){width:52mm}td:nth-child(3){width:46mm}"


def main(P):
    J = lambda n: json.loads((P / f"{n}.json").read_text(encoding="utf-8")); e = html.escape; sc, th, sh = J("script"), {t["line_id"]: t for t in J("thinking")}, J("design"); ck = json.loads((P / "check_design.json").read_text(encoding="utf-8")); out, part = "", None
    for x in sc["lines"]:
        t = th[x["line_id"]]
        if x["part"] != part: part = x["part"]; out += f"<h2>{e(part)}</h2>"
        rows = "".join(f"<tr><td>{s['shot_id']}</td><td><b>{e(s['subject'])}</b><br>{e(s['action'])}</td><td>{VI[s['shot_type']]}, {VI[s['coverage']].lower()}<br>{VI[s['height']]}, nhìn {VI[s['side']]}, máy {VI[s['motion']]}</td><td>{e(s['why'])}<br><span class=m>Tìm: {e(', '.join(s['search_terms']))}</span></td></tr>" for s in sh if s["line_id"] == x["line_id"])
        out += f"<div class=l><p><b>{e(x['text'])}</b></p><p class=m>{e(x['translation'])}</p><p><b>Người xem cần hiểu:</b> {e(t['meaning'])}</p>" + (f"<p><b>Tránh:</b> {e('; '.join(t['avoid']))}</p>" if t["avoid"] else "") + f"<table>{rows}</table></div>"
    n = {k: sum(s["shot_type"] == k for s in sh) for k in ("WIDE", "MEDIUM", "CLOSE", "TIMELAPSE")}; warn = "".join(f"<li>{e(w['at'])}: {e(w['text'])}</li>" for w in ck) or "<li>Không có</li>"
    (P / "shotlist.html").write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style><h1>{e(sc['title'])}: danh sách cảnh</h1><p>{len(sh)} cảnh: {n['WIDE']} toàn, {n['MEDIUM']} trung, {n['CLOSE']} cận, {n['TIMELAPSE']} timelapse. Đây là thiết kế, chưa tìm footage.</p>{out}<h2>Lưu ý của bộ kiểm</h2><ul>{warn}</ul>", encoding="utf-8"); print(P / "shotlist.html", n)


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); main(Path(sys.argv[1]))
