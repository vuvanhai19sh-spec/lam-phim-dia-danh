"""Near-duplicate pairs among listed clips, whatever their IDs.  <analysis venv python> engine/similar.py <02_FOOTAGE> id id ...
Compares three stills per clip with CLIP (same content) and a small grey picture (same composition). Writes similar_pairs.json."""
import json, sys
from pathlib import Path
import numpy as np, torch, open_clip
from PIL import Image
F = Path(sys.argv[1]); ids = sys.argv[2:]; m, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k"); m.eval(); E, G = [], []
for i in ids:
    s = Image.open(F / "stills" / f"{i}.jpg").convert("RGB"); f = [s.crop((k * 240, 0, k * 240 + 240, 135)) for k in range(3)]
    with torch.no_grad(): e = m.encode_image(torch.stack([pre(x) for x in f])); E.append((e / e.norm(dim=-1, keepdim=True)).numpy())
    g = [np.asarray(x.convert("L").resize((32, 18)), np.float32).ravel() for x in f]; G.append([(x - x.mean()) / (x.std() + 1e-6) for x in g])
P = []
for a in range(len(ids)):
    for b in range(a + 1, len(ids)): P.append([ids[a], ids[b], round(float((E[a] @ E[b].T).max()), 3), round(float(max((x * y).mean() for x in G[a] for y in G[b])), 3)])
P.sort(key=lambda p: -(p[2] + .35 * p[3])); (F / "similar_pairs.json").write_text(json.dumps(P[:1500]), encoding="utf-8")
for p in P[:int(45)]: print(*p)
