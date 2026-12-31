"""cand.py list.txt: like the first gate measures single pieces and every pair of them, before they are in the plan. line: name|clip|in|speed|crop|stab.  Results are kept in _gate/cand.json"""
import sys,json,cv2,numpy as np,subprocess,shutil,hashlib;sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
from pathlib import Path
T=Path('_gate/cand'+(sys.argv[2] if len(sys.argv)>2 else ''));T.mkdir(exist_ok=True);FT='../02_FOOTAGE/px/'
def rd(l):
    n,c,t,v,k,b=(l.split('|')+['']*6)[:6];return n,dict(src=(next(q.as_posix() for q in Path('../02_FOOTAGE/yt').glob(c[3:]+'.*') if q.suffix in ('.mp4','.webm')) if c[:3]=='yt/' else FT+c+'.mp4'),source_in=float(t),speed=float(v or 1),crop=eval(k) if k else None,stab=eval(b) if b else None,push=0,frames=147)
if __name__=='__main__':
    A=[rd(l.strip()) for l in open(sys.argv[1]) if l.strip()];C=json.loads((T/'c.json').read_text()) if (T/'c.json').exists() else {};todo=[s for _,s in A if g.sig(s) not in C]
    with ProcessPoolExecutor(4) as e:
        for n_,r_ in enumerate(e.map(g.probe,[(s,str(T)) for s in todo])):C.update([r_]);(n_%6==5) and (T/'c.json').write_text(json.dumps(C))
    (T/'c.json').write_text(json.dumps(C));N=T/'now';shutil.rmtree(N,ignore_errors=True);N.mkdir()
    for i,(n,s) in enumerate(A):
        for q in 'abc':shutil.copy(T/f'{g.sig(s)}_{q}.jpg',N/f'{i:03d}_{q}.jpg')
        r=C[g.sig(s)];j=lambda e:np.round(g.join(r['motion'],e,s),1).tolist();bad=[]
        if r.get('shake',0)>(g.HELD if s['stab'] else g.SHAKE):bad.append(f"SHAKE {r['shake']:.2f}")
        if r.get('back'):bad.append(f"BACK {r['back']}")
        if r.get('alive',1)<g.ALIVE:bad.append(f"LIFELESS {r['alive']:.2f}")
        if r.get('blown',0)>g.steady.BLOWN:bad.append(f"BURNT {r['blown']:.0f}")
        if r.get('copies',0)>g.COPIES or r.get('skips',0)>.15:bad.append(f"COPIES {r.get('copies',0):.2f} {r.get('skips',0):.2f}")
        if r.get('smear',1)<g.steady.SMEAR:bad.append(f"SMEAR {r['smear']:.2f}")
        if r['cuts']:bad.append('CUT')
        if r.get('blended'):bad.append(f"BLENDED {r['blended']}")
        if z:=g.top_cut(dict(s),{},r.get('tips',())):bad.append(f'TOP_CUT {len(z)}')
        if r['have']<r['need']-.5:bad.append(f"SHORT {r['have']}/{r['need']}")
        if r['px']<760:bad.append('SOFT')
        print(f"{n:14} in{j(0)} out{j(1)} px{r['px']}",' '.join(bad),flush=True)
    if __import__('os').environ.get('NOPAIR'):sys.exit()      # only the single pieces: seconds instead of minutes
    subprocess.run([g.VENV,'@SKILL@/qc/scripts/clipvec.py',str(N),str(T/'v.npy')],check=True,stderr=-3);E=np.load(T/'v.npy').reshape(len(A),3,-1);f=lambda i:[str(N/f'{i:03d}_{q}.jpg') for q in 'abc'];R=[]
    for a in range(len(A)):
        for b in range(a+1,len(A)):
            v=float((E[a]@E[b].T).max())
            if 1:R.append((a,b,v))
    def pr(x):a,b,v=x;return x,g.layout(f(a),f(b)) if v>=.88 else 0,max(g.views((f(a),f(b))))
    with ThreadPoolExecutor(8) as e:Z=list(e.map(pr,R))
    print('PAIRS',' '.join(f"{A[a][0]}~{A[b][0]}:{v:.2f}/{l:.2f}/{s}" for (a,b,v),l,s in Z if s>=g.SPOT-3 or v>=.88 and l>=g.SAME_BUILD))
