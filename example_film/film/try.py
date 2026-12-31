"""try.py: measure candidate pieces like the first gate does.  lines: name|src|in|speed|crop|stab|push"""
import sys,cv2,numpy as np;sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g
from concurrent.futures import ThreadPoolExecutor
FT='../02_FOOTAGE/';A=[]
for l in sys.stdin.read().strip().splitlines():
    n,s,t,v,c,b=(l.split('|')+['']*6)[:6];src=FT+s
    A.append((n,dict(src=src,source_in=float(t),speed=float(v or 1),crop=eval(c) if c else None,stab=(eval(b) if b[0]=='[' else [.6,1.05]) if b else None,push=0,frames=147)))
def one(a):
    n,s=a;k,r=g.probe((s,'_gate'));m=[x for x in r['motion'] if x[0] is not None];j=lambda e:np.round(g.join(r['motion'],e,s),1).tolist()
    tc=g.top_cut(s,{},r.get('tips',()))
    return n,f"{n:12} in{j(0)} out{j(1)} shake {r.get('shake',0):.2f} copies {r.get('copies',0):.2f} skips {r.get('skips',0):.2f} blown {r.get('blown')} alive {r.get('alive',1):.2f} smear {r.get('smear',1):.2f} cuts {r['cuts'][:2]} top {tc} px {r['px']} L{r.get('light')}",[f'_gate/{k}_{q}.jpg' for q in 'abc'],k
with ThreadPoolExecutor(5) as e:O=list(e.map(one,A))
for o in O:print(o[1])
if len(sys.argv)>1:
    R=[np.hstack([cv2.resize(cv2.imread(f.replace('.jpg','.png')),(384,216)) for f in o[2]]) for o in O]
    for r,o in zip(R,O):cv2.putText(r,o[0],(6,24),0,.8,(0,255,255),2)
    if len(R)%2:R.append(R[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]))
for q in sys.argv[2:]:
    a,b=q.split(':');D={o[0]:o[2] for o in O};print(q,max(g.views((D[a],D[b]))))
