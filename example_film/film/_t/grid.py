"""grid.py out.jpg list.txt [cols]: middle picture of every candidate with its name"""
import sys,cv2,numpy as np
from pathlib import Path
A=[l.split('|')[:3] for l in open(sys.argv[2]) if l.strip()];c=int(sys.argv[3]) if len(sys.argv)>3 else 6;w,h=2000//c,int(2000/c*9/16);R=[]
for i,(n,f,t) in enumerate(A):
    p=Path(f'_gate/cand/now/{i:03d}_b.jpg');x=cv2.resize(cv2.imread(str(p)),(w,h));s=f'{n} {f.strip()}@{t}'
    cv2.putText(x,s,(4,h-6),0,.45,(0,0,0),4);cv2.putText(x,s,(4,h-6),0,.45,(0,255,255),1);R.append(x)
while len(R)%c:R.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
