"""Repair a clip whose own frames stutter: python even.py <in> <out.mp4> <start s> <seconds>
Uploaders often turn 22-25 pictures a second into 30 by repeating some. The repeats are dropped and the real pictures are spread evenly; the renderer then builds the steps in between."""
import subprocess, sys
import cv2, numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent)); import gate


def main(src, out, start, length):
    start, length = float(start), float(length); c = cv2.VideoCapture(src); fps = c.get(5)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", "-i", src, "-t", f"{length:.4f}", "-an", "-fps_mode", "passthrough", "-vf", "scale=320:180:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE).stdout
    F = np.frombuffer(r, np.uint8).reshape(-1, 180, 320); keep = [0] + [i + 1 for i, x in enumerate(gate.repeated(F)) if not x]; real = len(keep) / (len(F) / fps)
    drop = sorted(set(range(len(F))) - set(keep)); pick = "*".join(f"not({'+'.join(f'eq(n\\,{i})' for i in drop[k:k + 30])})" for k in range(0, len(drop), 30)) or "1"      # ffmpeg refuses one long sum
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.4f}", "-i", src, "-t", f"{length:.4f}", "-an", "-vf", f"select='{pick}',setpts=N/({real:.5f}*TB)", "-r", f"{real:.5f}", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", out], check=True)
    print(f"{src}: {len(F)} frames, {len(F) - len(keep)} repeats dropped, {real:.2f} real pictures a second")


if __name__ == "__main__": main(*sys.argv[1:5])
