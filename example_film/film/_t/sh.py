"""python _t/sh.py out.jpg N from to step width : source frames of a shot's file"""
import json,sys,cv2,numpy as np
o,n,a,b,st,w=sys.argv[1:];w=int(w)
S={s['n']:s for s in json.load(open('03_STORY/plan.json',encoding='utf8'))['shots']}[int(n)]
sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g
f=next((v for v in S.values() if isinstance(v,str) and v.lower().endswith(('.mp4','.mov','.mkv','.webm'))),None)
if not f:print({k:v for k,v in S.items()});sys.exit()
v=cv2.VideoCapture(f);print(f,v.get(7)/v.get(5),v.get(3),v.get(4));I=[]
for t in np.arange(float(a),float(b),float(st)):
    v.set(0,t*1000);ok,i=v.read()
    if not ok:continue
    i=cv2.resize(i,(w,int(w*i.shape[0]/i.shape[1])));cv2.putText(i,f'{t:.1f}',(8,30),0,1,(0,255,255),2);I.append(i)
while len(I)%3:I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]))
