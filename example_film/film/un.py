import sys,cv2,numpy as np;sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g
for a in sys.argv[1:]:
    f,t=a.split('@');v=cv2.VideoCapture('../02_FOOTAGE/'+f);fps=v.get(5);v.set(0,float(t)*1000);G=[]
    for i in range(int(4.9*fps)):
        k,x=v.read()
        if not k:break
        G.append(cv2.cvtColor(cv2.resize(x,(640,360),interpolation=cv2.INTER_AREA),6))
    print(a,round(fps,2),len(G),'uneven',round(g.uneven(G),2),'moving',round(g.moving(G),5))
