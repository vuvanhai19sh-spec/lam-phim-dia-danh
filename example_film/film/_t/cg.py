"""cg.py out.jpg [shot numbers]: colours of the whole film as they will be, with the faults of gate 1 on colours; asks nothing else, takes seconds"""
import json,sys,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g,colour as K
def one(a):
    s,FA,h=a;s=dict(s);x=g.stills('.',s);s['grade']=K.solve(x,g.light(g.facts(FA,s)),**h);z=K.grade(x,s['grade']);im=cv2.resize(z[len(z)//2],(480,270));return s,g.colours('.',[s],FA)[s['n']],im,s['grade']
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8');S=json.load(open('03_STORY/plan.json',encoding='utf8'))['shots'];FA=json.load(open('facts.json',encoding='utf8'));H=json.load(open('colour.json'));w=set(map(int,sys.argv[2:]))
    g.analyse(g.Path('.'),S)
    with ProcessPoolExecutor(6) as e:R=list(e.map(one,[(s,FA,H.get(s['file'],{})) for s in S],chunksize=4))
    Q={s['n']:q for s,q,_,_ in R};M={n:q[6] for n,q in Q.items() if q[2]};T=[]
    F=[];add=lambda c,n,t:F.append((c,n,t));g.colour_faults([s for s,*_ in R],Q,add);F+=g.mood_faults(S,FA,M)
    for s,q,im,p in R:
        b=q[2] or {};n=s['n'];print(f"{n:2} {s['file'][:12]:12} {q[0]:6} L{b.get('L',0):5} C{b.get('C',0):5} a{M[n][0]:+5.1f} b{M[n][1]:+5.1f} white {b.get('wa')},{b.get('wb')} sky {b.get('sky')} bright {q[3][0]:.0f}-{q[3][1]:.0f} glow {q[4]} wb {[round(x,2) for x in p['wb']]} g{p['gamma']:.2f} sat{p['sat']:.2f} mix{p['mix']:.1f}")
        if not w or n in w:cv2.putText(im,f"{n} {s['file']} L{b.get('L',0):.0f} b{M[n][1]:+.0f}",(5,20),0,.6,(0,0,0),3);cv2.putText(im,f"{n} {s['file']} L{b.get('L',0):.0f} b{M[n][1]:+.0f}",(5,20),0,.6,(0,255,255),1);T.append(im)
    for c,n,t in F:print(c,*n,t[:150])
    while len(T)%4:T.append(T[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]),[1,85])
