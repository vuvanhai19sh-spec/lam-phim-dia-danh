"""grid.py: search white balance/saturation for the shots given with the smallest change and no fault"""
import json,sys,itertools,numpy as np
sys.path[:0]=['@SKILL@/qc/scripts'];import gate as g,colour as K
S={s['n']:s for s in json.load(open('03_STORY/plan.json',encoding='utf8'))['shots']};FA=json.load(open('facts.json',encoding='utf8'));H=json.load(open('colour.json'))
def ev(n,h):
    s=S[n];a=g.stills('.',s);c=g.light(g.facts(FA,s));p=K.solve(a,c,**h);z=K.grade(a,p);return p,K.judge(a,z,c),K.mood(z),K.lively(z)
for n in map(int,sys.argv[1:]):
    f=S[n]['file'];p,j,m,l=ev(n,H.get(f,{}));q,j0,m0,l0=ev(n,{});print(n,f,'now',m,l,j,'\n   auto',q['wb'],q['sat'],m0,l0,j0[0],j0[1])
    out=[]
    for r,b,s in itertools.product((-.06,-.03,0,.03,.06),(-.1,-.05,0,.05,.1),(.7,.85,1)):
        for gr in(0,.02,-.02):
            w=[q['wb'][0]+r,q['wb'][1]+gr,q['wb'][2]+b];h=dict(wb=w,sat=q['sat']*s);_,jj,mm,ll=ev(n,h)
            if not jj[0]:out.append((abs(r)*2+abs(b)+abs(gr)*2+(1-s)*.3,[round(x,3) for x in w],round(h['sat'],2),mm,ll,jj[1]))
    for o in sorted(out,key=lambda o:o[0])[:4]:print('   ',o)
