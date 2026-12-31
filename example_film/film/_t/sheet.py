import sys,cv2,numpy as np
from pathlib import Path
d,l,o,c=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]);skip=set(sys.argv[5].split(',')) if len(sys.argv)>5 else set()
N=[x.split('|') for x in open(l) if x.strip()];R=[]
for i,x in enumerate(N):
    if x[0] in skip:continue
    im=cv2.resize(cv2.imread(f'{d}/now/{i:03d}_b.jpg'),(330,186));cv2.putText(im,x[0]+' '+x[1][-10:],(4,16),0,.5,(0,0,0),3);cv2.putText(im,x[0]+' '+x[1][-10:],(4,16),0,.5,(0,255,255),1);R.append(im)
while len(R)%c:R.append(np.zeros_like(R[0]))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]))
