import json,sys,cv2,numpy as np
sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g,colour as K
S={s['n']:s for s in json.load(open('03_STORY/plan.json',encoding='utf8'))['shots']};FA=json.load(open('facts.json',encoding='utf8'));H=json.load(open('colour.json'));T=[]
for n in map(int,sys.argv[2:]):
    s=S[n];a=g.stills('.',s);p=K.solve(a,g.light(g.facts(FA,s)),**H.get(s['file'],{}));z=K.grade(a,p);im=cv2.resize(z[len(z)//2],(960,540));cv2.putText(im,f"{n} {s['file']}",(8,24),0,.8,(0,255,255),2);T.append(im)
if len(T)%2:T.append(T[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]))
