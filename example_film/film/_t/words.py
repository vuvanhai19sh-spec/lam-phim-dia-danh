# where every sentence piece is spoken: shot number and second inside it
import re,json,sys;sys.path[:0]=['_voice','.'];from say import chunks
import storyb as S,subprocess
L={l['id']:l for l in S.T['lines']};log=open('_voice/make.log').read()
import soundfile as sf,numpy as np
D={}
for l,k,s in chunks():D.setdefault(l,[]).append(s)
R={(a,int(b)):float(c) for a,b,c in re.findall(r'(\d\d) (\d) ([\d.]+) syl/s tempo',log)}
for l,ss in D.items():
    d=L[l]['t1']-L[l]['t0'];w=[len(x) for x in ss];g=.38*(len(ss)-1);u=(d-g)/sum(w);t=L[l]['t0'];o=[]
    for x,n in zip(ss,w):o.append(f"[{int(t//4.9)+1}+{t%4.9:.1f}] {x}");t+=n*u+.38
    print(l,' '.join(o))
