import json;d=json.load(open('storyb.json',encoding='utf8'))
for i,s in enumerate(d['shots']):
    a=i*4.9;b=a+4.9;o=[]
    for l in d['lines']:
        w=l['text'].split();n=len(l['text']);p=0
        for x in w:
            t=l['t0']+(l['t1']-l['t0'])*p/n;p+=len(x)+1
            if a<=t<b:o.append((t-a,x))
    print(f"{i+1:2} {s['file']:10}", f"{o[0][0]:.1f}" if o else '-', ' '.join(x for _,x in o))
