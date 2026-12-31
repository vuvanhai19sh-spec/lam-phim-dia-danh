import json,sys,soundfile as sf
N=int(sys.argv[1]);L=json.load(open('03_STORY/script.json',encoding='utf8'))['lines'];v={l['id']:sf.info(f"04_EDIT/voice/{l['id']}.wav").duration for l in L}
t={'01':.55,'02':5.1,'03':12.2};x=15.1;g=(N*4.9-x-6.5-sum(v[l['id']] for l in L[3:]))/14;print('gap',g)
for l in L[3:]:t[l['id']]=x;x+=v[l['id']]+g
for i in range(N):
    o=[]
    for l in L:
        p=0
        for w in l['text'].split():
            q=t[l['id']]+v[l['id']]*p/len(l['text']);p+=len(w)+1
            if i*4.9<=q<i*4.9+4.9:o.append((l['id']+':' if not o or o[-1][1]!=l['id'] else '',l['id'],w))
    print(i+1,' '.join(a+w for a,_,w in o))
