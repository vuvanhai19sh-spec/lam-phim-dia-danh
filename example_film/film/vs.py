"""vs.py: a candidate piece against every shot of the film (points of one identical view).  lines: shot|name|src|in|speed|crop|stab"""
import sys;sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g,glob
from concurrent.futures import ProcessPoolExecutor
def one(a):
    n,name,s=a;k,r=g.probe((s,'_gate'));import os
    A=[f'_gate/{k}_{q}.jpg' for q in 'abc'];return n,name,A,[x for x in A if os.path.exists(x)]
def v(a):return a[0],a[1],max(g.views((a[2],a[3])))
if __name__=='__main__':
    C=[]
    for l in sys.stdin.read().strip().splitlines():
        n,name,src,t,sp,c,b=(l.split('|')+['']*7)[:7];C.append((int(n),name,dict(src='@PROJECT@/02_FOOTAGE/'+src,source_in=float(t),speed=float(sp or 1),crop=eval(c) if c else None,stab=(eval(b) if b[0]=='[' else [.6,1.05]) if b else None,push=0,frames=147)))
    with ProcessPoolExecutor(6) as e:
        R=list(e.map(one,C));J=[(name,m,A,[f'_gate/now/{m:03d}_{q}.jpg' for q in 'abc']) for n,name,A,B in R if len(B)==3 for m in range(1,51) if m!=n]
        O=list(e.map(v,J,chunksize=10))
    for n,name,A,B in R:print(name,len(B),sorted([(x,m) for a,m,x in O if a==name and x>9],reverse=True)[:8])
