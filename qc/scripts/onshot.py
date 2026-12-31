"""One shot as the renderer of the film shows it, with other values, before the whole film is rendered again.
Run inside the film folder (it needs filmb.py): python <here>/onshot.py '14 source_in=1.5 speed=.35' '15 stab=[1.1,1.08]' ...
Prints shake, turning back, sharpness, copied pictures and jerks by the measures of gate 2. A stabilised 4K shot takes about half a minute: run many in the background."""
import sys,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE=str(Path(__file__).parent)
def one(a):
    try:return measure(a)
    except Exception as e:return f"BAD ERROR    {a}: {e}"      # one value that runs past the end of its clip stopped all the others
def measure(a):
    cv2.setNumThreads(2);sys.path[:0]=['.',HERE];import filmb as F,gate as g,rewind
    n,*k=a.split();s=dict(F.SB[int(n)-1]);
    for x in k:q,v=x.split('=',1);s[q]=eval(v)
    if any(x.startswith('src=') for x in k):F.PM[s['clip']]=s['src']      # the renderer looks a clip up by its number: without this line the old clip was measured (film 20)
    G=[];sh=[]
    for i,f in enumerate(F.F.frames(s)):
        G.append(cv2.resize(f,(384,216),interpolation=3))
        if i in(29,73,117):
            y=cv2.resize(cv2.cvtColor(f,6),(1280,720),interpolation=3).astype(np.float32);b,m=(cv2.GaussianBlur(y,(0,0),z) for z in(1.,4.));u,m=(cv2.resize(z,(16,9),interpolation=3).ravel() for z in((y-b)**2,(b-m)**2));c=m>np.percentile(m,60);sh.append(float(np.percentile(np.sqrt(u[c]/(m[c]+1.5)),85)))
    H=[cv2.cvtColor(x,6) for x in G]
    try:w=g.wobble(H,30)
    except Exception:w=g.wobble(G,30)
    try:t=rewind.turn(rewind.travel(H,30))
    except Exception:t=rewind.turn(rewind.travel(G,30))
    r=g.repeated(H);u=g.uneven(H);jerk=u>.2 and g.moving(H)>.00013      # film 21: four shots stuttered on the finished film and nothing had measured it before
    run=max((len(z) for z in "".join("x" if y else " " for y in r).split()),default=0)
    bad=[t for t,x in (("SHAKY",w>g.SHAKE*.9),("TURNS_BACK",t),("BLURRY",max(sh)<.29),("STUTTER",r.mean()>g.COPIES or run>2 or r[0] or r[-1]),("UNEVEN",jerk),("BLENDED",g.blend.blended(g.blend.small(H)))) if x]      # a little stricter than gate 2: the film is compressed once more
    return f"{'BAD '+' '.join(bad) if bad else 'ok':12s} {a:60s} shake {w:.2f}  back {t}  sharp {max(sh):.2f}  copies {int(r.sum())}  uneven {u:.0%}  frames {len(G)}"
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    with ProcessPoolExecutor(min(2,len(sys.argv)-1)) as e:
        R=[print(r,flush=True) or r for r in e.map(one,sys.argv[1:])]
    sys.exit(any(r.startswith('BAD') for r in R))
