"""CLIP likeness between candidates: python pairs.py file@in[@crop] ...   (middle, first, last picture)"""
import sys,subprocess,shutil,cv2,numpy as np
from pathlib import Path
sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g
M=Path('_pairs');shutil.rmtree(M,ignore_errors=True);M.mkdir();A=sys.argv[1:]
for i,a in enumerate(A):
    f,t,*c=a.split('@');c=[float(x) for x in c[0].split(',')] if c else None
    for q,d in zip('abc',(.1,2.4,4.7)):
        x=cv2.imdecode(np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-ss',str(float(t)+d),'-i','../02_FOOTAGE/'+f,'-frames:v','1','-f','image2pipe','-c:v','bmp','-'],stdout=-1).stdout,np.uint8),1);h,w=x.shape[:2]
        if c:cw=int(w*c[2]);ch=min(h,int(cw*9/16));x=x[int(c[1]*h):int(c[1]*h)+ch,int(c[0]*w):int(c[0]*w)+cw]
        cv2.imwrite(str(M/f'{i:02d}_{q}.jpg'),cv2.resize(x,(640,360),interpolation=3))
subprocess.run([g.VENV,str(Path(g.__file__).with_name('clipvec.py')),str(M),'_pairs.npy'],check=True,stderr=subprocess.DEVNULL)
E=np.load('_pairs.npy');n=len(A);X=E@E.T
for i,a in enumerate(A):print(f'{i:2d} {a:44s}',' '.join(f"{X[i*3:i*3+3,j*3:j*3+3].max():.2f}" for j in range(n)))
print('built alike (>=.5) and look alike (>=.88):')
F=[[str(M/f'{i:02d}_{q}.jpg') for q in 'abc'] for i in range(n)]
for i in range(n):
    for j in range(i):
        l=g.layout(F[i],F[j]);c=float(X[i*3:i*3+3,j*3:j*3+3].max())
        if l>=.42 and c>=.85:print(f'  {A[j]} ~ {A[i]}  layout {l:.2f} clip {c:.2f}',' <<<' if l>=.5 and c>=.88 else '')
