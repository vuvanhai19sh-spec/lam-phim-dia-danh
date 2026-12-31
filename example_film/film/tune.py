"""python tune.py out.jpg [shots]: colour numbers of every shot after the correction in colour.json, faults and a sheet; no video is read"""
import json,sys,cv2,numpy as np
sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g,colour as K
from concurrent.futures import ThreadPoolExecutor
S=json.load(open('03_STORY/plan.json',encoding='utf8'))['shots'];FA=json.load(open('facts.json',encoding='utf8'));H=json.load(open('colour.json'));w=[int(x) for x in sys.argv[2:]] or [s['n'] for s in S];R=[];Q={}
def one(s):
    a=g.stills('.',s);c=g.light(g.facts(FA,s));s['grade']=K.solve(a,c,**H.get(s['file'],{}));z=K.grade(a,s['grade']);return s,c,K.judge(a,z,c),z,K.mood(z),a
with ThreadPoolExecutor(8) as e:O=list(e.map(one,S))
M={}
for s,c,j,z,m,a in O:
    n=s['n'];M[n]=m;x=cv2.cvtColor(z[1],6)
    if n in w:
        p=s['grade'];t=j[1] or {};print(f"{n:2} {s['file'][:11]:11} {c:6} L{t.get('L')} hi{t.get('hi')} C{t.get('C')} mood {m[0]:+.0f} {m[1]:+.0f} was {K.mood(a)[0]:+.0f} {K.mood(a)[1]:+.0f} wb{[round(q,2) for q in p['wb']]} g{p['gamma']:.2f} s{p['sat']:.2f} m{p['mix']:.1f} r{p['roof']:.0f} {'* ' if s['file'] in H else ''}",'; '.join(f'{k}: {v[:90]}' for k,v in j[0]))
        i=cv2.resize(z[1],(384,216),interpolation=3)
        for col,th in(((0,0,0),4),((0,255,255),1)):cv2.putText(i,f"{n} {s['file'][:9]} {m[0]:+.0f} {m[1]:+.0f}",(5,18),0,.55,col,th)
        R.append(i)
for f in g.mood_faults(S,FA,M):print(*f)
add=lambda c,n,t:print(c,n,t)
for (s,c,j,z,m,a),(s2,c2,j2,z2,m2,a2) in zip(O,O[1:]):
    if c==c2=='day' and (t:=K.jump(j[1],j2[1])):print('COLOUR_JUMP',s['n'],s2['n'],t)
while len(R)%5:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+5]) for i in range(0,len(R),5)]),[1,88])
