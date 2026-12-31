import sys,cv2,numpy as np,filmb as F
a=sys.argv[1].split();s=dict(F.SB[int(a[0])-1])
for x in a[1:]:q,v=x.split('=');s[q]=eval(v)
R=[cv2.resize(f,(640,360),interpolation=3) for i,f in enumerate(F.F.frames(s)) if i in range(60,69) or i in(5,40,100,140)]
R=R[:12];cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+3]) for i in range(0,12,3)]))
