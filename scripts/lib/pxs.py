"""pxs.py out.jpg [-p] ids... : sheet of Pexels clips from their public preview pictures (no download).
Landscape clips by default, -p upright ones. Every cell: 3 moments of one clip, label id.  Cache: D:/cache/pxprev"""
import sys,io,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageDraw
C=Path('D:/cache/pxprev');C.mkdir(parents=True,exist_ok=True)
def pic(i,k):
    f=C/f'{i}_{k}.jpg'
    if not f.exists():
        for e in ('jpg','jpeg'):
            b=subprocess.run(['curl','-sf','-m','15',f'https://images.pexels.com/videos/{i}/pictures/preview-{k}.{e}'],capture_output=True).stdout
            if b:f.write_bytes(b);break
        else:f.write_bytes(b'')
    try:return Image.open(f).convert('RGB')
    except Exception:return None
def one(i):return i,[pic(i,k) for k in (0,3,6)]
if __name__=='__main__':
    a=sys.argv[2:];up='-p' in a;ids=list(dict.fromkeys(x for x in a if x!='-p'))
    with ThreadPoolExecutor(16) as e:R=list(e.map(one,ids))
    no=[i for i,r in R if not r[0]];T=[(i,r) for i,r in R if r[0] and (r[0].width<r[0].height)==up]
    w,h=(105,186) if up else (196,110);per=6 if up else 4;W=3*w+6
    S=Image.new('RGB',(per*W,max(1,-(-len(T)//per))*(h+4)));D=ImageDraw.Draw(S)
    for n,(i,r) in enumerate(T):
        x,y=n%per*W,n//per*(h+4)
        for k,m in enumerate(r):
            if m:S.paste(m.resize((w,h)),(x+k*w,y))
        D.text((x+3,y+2),i,fill='yellow',stroke_width=2,stroke_fill='black')
    S.save(sys.argv[1],quality=82);print(len(T),'shown;',len(ids)-len(T)-len(no),'other format; no preview:',*no)
