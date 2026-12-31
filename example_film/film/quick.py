"""quick.py shot...: uneven / shake / sharpness of single shots as the renderer will show them"""
import sys;ns=[int(x) for x in sys.argv[1:]];sys.argv=['x']
import filmb as f,cv2,numpy as np
sys.path.insert(0,'@SKILL@/qc/scripts');import gate
for n in ns:
    s=f.SB[n-1];l=f.B.look(s);G=[]
    for g in f.B.frames(s):
        g=cv2.cvtColor(cv2.resize(f.B.grade(g,l),(384,216),interpolation=3),6);G.append(g)
    d=np.abs(np.diff(np.array(G,np.float32),axis=0)).mean((1,2))
    print(n,s['clip'],'uneven %.2f'%gate.uneven(G),'shake %.2f'%gate.wobble(G,30),'light %.0f..%.0f'%(np.median(G[0])/2.55,np.median(G[-1])/2.55),' '.join('%.2f'%x for x in d[:24]))
