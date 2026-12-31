"""alike.py 'name file in speed [crop]' ... : which candidates would the gate call alike (CLIP and layout), before they go into the film.
Run inside the film folder; files are written from its folder ../02_FOOTAGE."""
import sys,subprocess,shutil,itertools,numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path[:0]=[str(Path(__file__).parent)];import gate as g
T=Path('_gate/alike');shutil.rmtree(T,ignore_errors=True);T.mkdir(parents=True)
Q=[a.split() for a in sys.argv[1:]];F=Path('../02_FOOTAGE')
def w(k):
    i,q=k;n,f,t,sp,*c=q;c=eval(c[0]) if c else None;vf=(f"crop=iw*{c[2]}:iw*{c[2]}*9/16:iw*{c[0]}:ih*{c[1]}," if c else '')+'scale=640:360'
    for j,x in zip('abc',(.3,2.45,4.6)):subprocess.run(['ffmpeg','-v','error','-ss',f'{float(t)+x*float(sp):.2f}','-i',str(F/f),'-frames:v','1','-vf',vf,str(T/f'{i:02d}_{j}.jpg')],check=True)
if __name__=='__main__':
    with ThreadPoolExecutor(6) as e:list(e.map(w,enumerate(Q)))
    subprocess.run([g.VENV,str(Path(g.__file__).with_name('clipvec.py')),str(T),'_gate/alike.npy'],check=True,stderr=-3);E=np.load('_gate/alike.npy');L=E@E.T;f=lambda i:[str(T/f'{i:02d}_{j}.jpg') for j in 'abc']
    for a,b in itertools.combinations(range(len(Q)),2):
        c=float(L[3*a:3*a+3,3*b:3*b+3].max())
        if c>=.86:l=g.layout(f(a),f(b));print(Q[a][0],Q[b][0],f'clip {c:.2f} layout {l:.2f}','ALIKE' if g.likeness(c,l)>=.88 else '')
