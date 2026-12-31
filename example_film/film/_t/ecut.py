import sys,cv2,numpy as np
c=cv2.VideoCapture(sys.argv[1]);fps=c.get(5);t0=264;c.set(0,t0*1000);P=None;R=[]
for i in range(int(12*fps)):
    ok,f=c.read()
    if not ok:break
    g=cv2.resize(f,(640,360));
    if P is not None:
        d=np.abs(g.astype(int)-P).mean();R.append((d,i))
    P=g.astype(int)
print(fps,[(round(t0+i/fps,3),round(d,1)) for d,i in sorted(R)[-8:]],np.median([d for d,_ in R]))
