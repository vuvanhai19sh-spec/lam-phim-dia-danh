# storyboard sheets of long videos, without downloading them: sb.py id ...
import subprocess,sys,json,io,time,math
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import os
def one(i):
    if os.path.exists(f"sb/{i}_0.jpg"):return
    r=subprocess.run([sys.executable,"-m","yt_dlp","--no-warnings","-J","--","https://www.youtube.com/watch?v="+i],capture_output=True,timeout=90)
    try:d=json.loads(r.stdout);d["formats"]
    except Exception:print(i,"no data",r.stderr[-150:],flush=True);return
    S=[f for f in d["formats"] if f["format_id"].startswith("sb")];S=[f for f in S if (f.get("width") or 0)>=150]
    if not S:print(i,"no storyboard",flush=True);return
    f=max(S,key=lambda f:f["width"]);w,h,R,C=f["width"],f["height"],f["rows"],f["columns"];T=[];t=0
    for g in f["fragments"]:
        b=subprocess.run(["curl","-sfL","-m","20",g["url"]],capture_output=True).stdout
        try:m=Image.open(io.BytesIO(b)).convert("RGB")
        except Exception:continue
        n=(m.width//w)*(m.height//h);dt=g["duration"]/ (R*C) if g is not f["fragments"][-1] else 1/ (f["fps"] or .2)
        for k in range(n):
            x,y=k%(m.width//w)*w,k//(m.width//w)*h
            if t<=d["duration"]:T.append((t,m.crop((x,y,x+w,y+h))))
            t+=1/f["fps"] if f.get("fps") else dt
    os.makedirs("tl",exist_ok=True);[m.resize((w,h)).save(f"tl/{i}@{t:.0f}.jpg",quality=88) for t,m in T]
    N=12;per=N*20
    for p in range(0,len(T),per):
        Q=T[p:p+per];s=Image.new("RGB",(N*w,math.ceil(len(Q)/N)*h));D=ImageDraw.Draw(s)
        for k,(t,m) in enumerate(Q):
            s.paste(m,(k%N*w,k//N*h));D.text((k%N*w+2,k//N*h+1),f"{t:.0f}",fill="yellow",stroke_width=2,stroke_fill="black")
        s.save(f"sb/{i}_{p//per}.jpg",quality=82)
    print(i,d.get("license"),d["duration"],d["title"][:60],len(T),flush=True);time.sleep(1.5)
list(ThreadPoolExecutor(2).map(one,sys.argv[1:]))
