"""Search inside videos by words, so "there is no such footage" is measured and not guessed.

    <analysis venv python> find.py <out.jpg> <video or folder> [...] -- "what to see" ["second text" ...]
Samples two pictures a second, ranks them with CLIP (best picture per 3 seconds), writes one row per text: the 10 best, with file and second.
A text may also be the path of a picture: finds the same kind of view, used to prove where a clip was filmed. A high rank is only a hint: look at the clip before using it."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np, open_clip, torch
from PIL import Image
W, H, FPS, TOP = 320, 180, 2, 10


def pictures(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-an", "-vf", f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=-1, stderr=-3).stdout
    n = W * H * 3; return f, np.frombuffer(r[:len(r) // n * n], np.uint8).reshape(-1, H, W, 3)


def main():
    k = sys.argv.index("--"); out, src, txt = sys.argv[1], sys.argv[2:k], sys.argv[k + 1:]; files = []
    for s in map(Path, src): files += sorted(x for x in s.rglob("*") if x.suffix in (".mp4", ".webm", ".mkv", ".mov")) if s.is_dir() else [s]
    dev = "cuda" if torch.cuda.is_available() else "cpu"; m, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k", device=dev); m.eval(); tok = open_clip.get_tokenizer("ViT-B-32")
    mean, std = (torch.tensor(x, device=dev).view(1, 3, 1, 1) for x in ((.4815, .4578, .4082), (.2686, .2613, .2758))); E, own, pic = [], [], []
    with torch.no_grad(), ThreadPoolExecutor(6) as ex:
        for f, x in ex.map(pictures, files):
            for i in range(0, len(x), 256):
                t = torch.tensor(np.ascontiguousarray(x[i:i + 256]), device=dev).permute(0, 3, 1, 2).float() / 255; e = m.encode_image((torch.nn.functional.interpolate(t, (224, 224), mode="bilinear", antialias=True) - mean) / std); E.append((e / e.norm(dim=-1, keepdim=True)).cpu())
            own += [(f, j / FPS) for j in range(len(x))]; pic += list(x)
        V = lambda t: m.encode_image(pre(Image.open(t).convert("RGB"))[None].to(dev)) if Path(t).suffix.lower() in (".jpg", ".png") else m.encode_text(tok([t]).to(dev)); T = torch.cat([V(t) for t in txt]); T = (T / T.norm(dim=-1, keepdim=True)).cpu()
    S = (T @ torch.cat(E).T).numpy(); rows = []
    for t, s in zip(txt, S):
        seen, r = set(), []; print("==", t)
        for i in np.argsort(-s):
            f, sec = own[i]; key = (f, int(sec // 3))
            if key in seen: continue
            seen.add(key); p = cv2.cvtColor(pic[i], cv2.COLOR_RGB2BGR); cv2.putText(p, f"{f.stem[:22]} {sec:.0f}s {s[i]:.2f}", (4, 14), 0, .42, (0, 255, 255), 1, cv2.LINE_AA); r.append(p); print(f"  {s[i]:.3f} {f.name} {sec:.1f}s")
            if len(r) == TOP: break
        r += [np.zeros((H, W, 3), np.uint8)] * (TOP - len(r)); rows += [np.hstack(r[:5]), np.hstack(r[5:])]
    cv2.imwrite(out, np.vstack(rows), [1, 88])


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); main()
