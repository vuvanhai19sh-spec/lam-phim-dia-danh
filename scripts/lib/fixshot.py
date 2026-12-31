"""Frame source for the round-3 cut: exact in-points, true frames for 50/60 fps, motion interpolation for slow static shots, gentle stabilising.
stab = (sigma seconds, zoom[, largest turn in radians, .004]): the camera path is smoothed and the picture enlarged by zoom so no edge shows; correction is limited to that margin."""
import subprocess
import cv2, numpy as np
import motion_check as MC


HDR = {"34244556": ("smpte2084", .55), "29330446": ("arib-std-b67", .5), "29330449": ("arib-std-b67", .5), "29330450": ("arib-std-b67", .5), "36340137": ("arib-std-b67", .5), "29330430": ("arib-std-b67", .5)}      # HDR phone clips: strength of the conversion to normal colour


def sdr(clip):
    if clip not in HDR: return "null"
    tr, k = HDR[clip]; return f"format=yuv420p,split[a][b];[b]zscale=tin={tr}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p[c];[a][c]blend=all_mode=normal:all_opacity={1 - k}" if k < 1 else f"zscale=tin={tr}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"


def decode(s, pre=0):
    """source frames at the size of the 16:9 window, and the source position (in frames) of every output frame"""
    f = MC.src(s["clip"].split("-")[0] if s["clip"].startswith("ilc") else s["clip"]); w, h = s["source_size"]; fps = s["source_fps"]; x, y, c = s["crop"] or (None, None, 1)
    bw = int(w * c) // 2 * 2; bh = bw * 9 // 16 // 2 * 2
    if bh > h: bh = h; bw = h * 16 // 9 // 2 * 2
    Y = MC.Y.get(s["clip"]); x0 = (w - bw) // 2 if x is None else min(int(w * x), w - bw); y0 = min(int(h * y), h - bh) if y is not None else int((h - bh) * Y / .68) if Y and h > w else (h - bh) // 2
    W = min(bw, 2880); H = W * 9 // 16 // 2 * 2; n = s["frames"] + pre; step = s["speed"] * fps / 30; t0 = s["source_in"] - pre / 30 * s["speed"]; pos = np.arange(n) * step; need = int(np.ceil(pos[-1])) + 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", str(f), "-an", "-vf", f"crop={bw}:{bh}:{x0}:{y0},scale={W}:{H}:flags=lanczos,{sdr(s['clip'])}{s.get('cube_filter', '')}", "-frames:v", str(need), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); return p, W, H, pos


def raw(s, pre=0):
    """output frames before stabilising. A position between two source frames is built from both along the optical flow (only when s['interp'])"""
    p, W, H, pos = decode(s, pre); buf = {}; k = -1; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); flow = {}
    def get(i):
        nonlocal k
        while k < i:
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                if k >= 0 and i - k <= 1: return buf[k]
                raise RuntimeError(f"shot {s['scene']}: source ended at frame {k}, need {i}")
            k += 1; buf[k] = np.frombuffer(b, np.uint8).reshape(H, W, 3); buf.pop(k - 4, None)
        return buf[i]
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    for q in pos:
        i = int(q + 1e-6); a = float(q - i)
        if not s.get("interp") or a < .02: yield get(i if a < .5 or s.get("interp") else i + 1); continue
        A, B = get(i), get(i + 1)
        if i not in flow:
            g = [cv2.cvtColor(cv2.resize(z, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for z in (A, B)]; up = lambda f: cv2.resize(f, (W, H)) * 2; flow = {i: (up(dis.calc(g[0], g[1], None)), up(dis.calc(g[1], g[0], None)))}
        f, r = flow[i]; A2 = cv2.remap(A, gx - a * f[..., 0], gy - a * f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); B2 = cv2.remap(B, gx - (1 - a) * r[..., 0], gy - (1 - a) * r[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); yield cv2.addWeighted(A2, 1 - a, B2, a, 0)
    p.stdout.read(); p.wait()      # take the spare pictures too, otherwise ffmpeg reports a broken pipe
    p.stdout.close(); p.kill(); p.wait()


def path(fr):
    prev = None; T = [(0, 0, 0)]; w = 960
    for f in fr:
        g = cv2.cvtColor(cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            p0 = cv2.goodFeaturesToTrack(prev, 400, .01, 10); m = None
            if p0 is not None:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None, winSize=(31, 31), maxLevel=4); ok = st[:, 0] == 1
                if ok.sum() > 10: m, _ = cv2.estimateAffinePartial2D(p0[ok], p1[ok], ransacReprojThreshold=1.5)
            c = m @ np.array([480, 270, 1]) - (480, 270) if m is not None else (0, 0); T.append((c[0] / w, c[1] / w, np.arctan2(m[1, 0], m[0, 0]) if m is not None else 0))
        prev = g
    return np.cumsum(np.array(T), 0)


def smooth(P, sg):
    r = int(3 * sg * 30); k = np.exp(-.5 * (np.arange(-r, r + 1) / (sg * 30)) ** 2); k /= k.sum(); out = []
    for c in P.T: a = 2 * c[0] - c[r:0:-1] if len(c) > r else np.full(r, c[0]); b = 2 * c[-1] - c[-2:-r - 2:-1] if len(c) > r + 1 else np.full(r, c[-1]); out.append(np.convolve(np.r_[a[-r:], c, b[:r]], k, "valid"))
    return np.array(out).T[:len(P)]


def frames(s, pre=0, size=(2560, 1440)):
    if not s.get("stab"):
        for f in raw(s, pre): yield cv2.resize(f, size, interpolation=cv2.INTER_AREA if f.shape[1] > size[0] else cv2.INTER_LANCZOS4)
        return
    sg, z, ro = (*s["stab"], .004)[:3]; P = path(raw(s, pre)); D = (smooth(P, sg) if sg else (P.max(0) + P.min(0)) / 2) - P; m = (z - 1) / 2 * .92; D[:, 0] = np.clip(D[:, 0], -m, m); D[:, 1] = np.clip(D[:, 1], -m * 9 / 16, m * 9 / 16); D[:, 2] = np.clip(D[:, 2], -ro, ro); s["_used"] = float(np.abs(D[:, :2]).max() / m)
    for f, (dx, dy, da) in zip(raw(s, pre), D):
        h, w = f.shape[:2]; k = size[0] / w; M = cv2.getRotationMatrix2D((w / 2, h / 2), -np.degrees(da), z * k); M[0, 2] += size[0] / 2 - w / 2 + dx * w * k * z; M[1, 2] += size[1] / 2 - h / 2 + dy * w * k * z; yield cv2.warpAffine(f, M, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def score(fr):
    P = path(fr); Q = P[:, :2]; n = 15; S = smooth(P, .33)[:, :2]; e = slice(n, -n); v = np.linalg.norm(np.diff(S, axis=0), axis=1) * 30 * 100; return {"speed": round(float(np.median(v)), 1), "max": round(float(v.max()), 1), "shake": round(float(np.sqrt(((Q - S)[e] ** 2).sum(1).mean())) * 100, 3)}
