"""do pairs that CLIP calls alike also share the layout? correlation of the blurred pictures, small shifts allowed"""
import sys,cv2,numpy as np,re,json
from pathlib import Path
P={}
for l in open('pre.log',encoding='utf8'):
    if m:=re.search(r'LOOKALIKE (\d+)-(\d+) .*\((\S+)\)',l):P[int(m[1]),int(m[2])]=float(m[3])
def pic(n):
    o=[]
    for q in 'abc':
        g=cv2.imread(f'_gate/now/{n:03d}_{q}.jpg',0);g=cv2.GaussianBlur(cv2.resize(g,(64,36),interpolation=3),(0,0),1.2).astype(np.float32);o.append(g)
    return o
def lay(a,b):
    r=[]
    for x in a:
        for y in b:r.append(cv2.matchTemplate(cv2.copyMakeBorder(x,4,4,7,7,cv2.BORDER_REFLECT),y,cv2.TM_CCOEFF_NORMED).max())
    return max(r)
I={n:pic(n) for n in range(1,47)};R=sorted(((lay(I[a],I[b]),v,a,b) for (a,b),v in P.items()),reverse=True)
A=[lay(I[a],I[b]) for a in I for b in I if a<b];print('all pairs layout: median %.2f p90 %.2f p99 %.2f'%tuple(np.percentile(A,(50,90,99))))
print(' '.join(f'{a}-{b}:{l:.2f}/{v:.2f}' for l,v,a,b in R))
T=[]
for l,v,a,b in R:
    p=np.hstack([cv2.resize(cv2.imread(f'_gate/now/{n:03d}_b.jpg'),(240,135)) for n in(a,b)]);cv2.putText(p,f'{a}-{b} {l:.2f} {v:.2f}',(4,16),0,.5,(0,255,255),1);T.append(p)
while len(T)%4:T.append(T[0]*0)
cv2.imwrite('lay.jpg',np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]))
