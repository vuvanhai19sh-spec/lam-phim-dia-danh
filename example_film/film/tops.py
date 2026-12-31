import sys,json;sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g,cv2,numpy as np
P=json.load(open('03_STORY/plan.json',encoding='utf8'))['shots'];FA=json.load(open('facts.json',encoding='utf8'));R=[]
for n in map(int,sys.argv[1:]):
    s=P[n-1];k,r=g.probe((s,'_gate'));f=g.facts(FA,s);print(n,s['file'],s['source_in'],s.get('crop'),'tips',r.get('tips'),'cut',g.top_cut(s,f,r.get('tips',())))
    v=cv2.VideoCapture(s['src']);fps=v.get(5);r=[]
    for i in range(6):
        v.set(0,(s['source_in']+i*4.7/5*s.get('speed',1))*1000);a=v.read()[1];h,w=a.shape[:2]
        if s.get('crop'):x,y,z=s['crop'][:3];a=a[int(y*h):int(y*h+z*w*9/16),int(x*w):int((x+z)*w)]
        r.append(cv2.resize(a,(384,216)))
    R.append(np.hstack(r))
cv2.imwrite('../../../tops.jpg',np.vstack(R))
