"""CLIP vectors of the pictures in a folder.  <analysis venv python> clipvec.py <folder> <out.npy>   (sorted *.jpg)"""
import sys
from pathlib import Path
import numpy as np, torch, open_clip
from PIL import Image
f = sorted(Path(sys.argv[1]).glob("*.jpg")); dev = "cuda" if torch.cuda.is_available() else "cpu"
m, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k"); m.eval().to(dev); E = []
with torch.no_grad():
    for i in range(0, len(f), 64):
        e = m.encode_image(torch.stack([pre(Image.open(x).convert("RGB")) for x in f[i:i + 64]]).to(dev)); E.append((e / e.norm(dim=-1, keepdim=True)).cpu().numpy())
np.save(sys.argv[2], np.concatenate(E))
