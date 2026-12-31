"""sheet of candidate pieces: python _t/cs.py out.jpg candNr list.txt"""
import sys,cv2,numpy as np
o,k,l=sys.argv[1:];A=[x.split('|')[0] for x in open(l) if x.strip()];R=[]
for i,n in enumerate(A):
    r=[cv2.resize(cv2.imread(f'_gate/cand{k}/now/{i:03d}_{q}.jpg'),(320,180)) for q in 'abc'];p=np.hstack(r);cv2.putText(p,n,(5,20),0,.6,(0,255,255),2);R.append(p)
while len(R)%2:R.append(R[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,86])
