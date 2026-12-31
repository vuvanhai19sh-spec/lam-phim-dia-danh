"""B1-B4 visual intent. What must be seen for each sentence, decided before footage.
    python engine/intent.py <project> draft     qwen3:8b proposes subject/action/place/shots for each line  -> 03_STORY/intent_draft.json
    <analysis venv python> engine/intent.py <project> match     for every need in 03_STORY/intent.json, rank the whole measured library by picture (CLIP) -> intent_match.json
intent.json is the reviewed version: {line id: {subject, action, place, role, needs: [{q: what must be visible, size}]}}"""
import json, sys, urllib.request
from pathlib import Path


def draft(P):
    S = json.loads((P / "03_STORY" / "script.json").read_text(encoding="utf-8")); out = {}
    for x in S["lines"]:
        ask = f'Documentary short film about {S["title"]}. Narration line: "{x["text"]}"\nThink like a director of photography, before looking for footage. JSON only: {{"subject":"","action":"","place":"","role":"direct|transition|emotion","needs":[{{"q":"what the camera must show, concrete, max 14 words","size":"Wide|Medium|Close-up|Detail","angle":"","why":""}}]}} with 2 or 3 needs that differ in size and angle.'
        b = {"model": "qwen3:8b", "stream": False, "think": False, "format": "json", "options": {"temperature": .2, "num_predict": 700}, "messages": [{"role": "user", "content": ask}]}
        try:
            with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=120) as r: out[x["id"]] = json.loads(json.loads(r.read())["message"]["content"])
        except (OSError, ValueError) as e: out[x["id"]] = {"error": str(e)[:80]}
    (P / "03_STORY" / "intent_draft.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8"); return out


def match(P, top=8):
    import numpy as np, torch, open_clip
    from PIL import Image
    F = P / "02_FOOTAGE"; I = json.loads((P / "03_STORY" / "intent.json").read_text(encoding="utf-8")); ids = [x["id"] for x in json.loads((F / "library.json").read_text(encoding="utf-8")) if x.get("status") == "ok"]
    dev = "cuda" if torch.cuda.is_available() else "cpu"; m, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k", device=dev); m.eval(); tok = open_clip.get_tokenizer("ViT-B-32"); E = []
    with torch.no_grad():
        for i in ids: s = Image.open(F / "stills" / f"{i}.jpg").convert("RGB"); e = m.encode_image(torch.stack([pre(s.crop((k * 240, 0, k * 240 + 240, 135))) for k in range(3)]).to(dev)); e = (e / e.norm(dim=-1, keepdim=True)).mean(0); E.append(e / e.norm())
        E = torch.stack(E); out = {}
        for k, x in I.items():
            for n, q in enumerate(x["needs"]):
                t = m.encode_text(tok([q["q"]]).to(dev))[0]; sc = (E @ (t / t.norm())).cpu().numpy(); o = np.argsort(-sc); out[f"{k}.{n}"] = {"need": q["q"], "size": q.get("size"), "best": [[ids[j], round(float(sc[j]), 3)] for j in o[:top]], "rank": {ids[j]: int(r) + 1 for r, j in enumerate(o)}}
    (P / "03_STORY" / "intent_match.json").write_text(json.dumps(out), encoding="utf-8"); return out


if __name__ == "__main__": P = Path(sys.argv[1]); r = {"draft": draft, "match": match}[sys.argv[2]](P); print(sys.argv[2], len(r))
