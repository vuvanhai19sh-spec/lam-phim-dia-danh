"""shared part of every 03_STORY/mk.py: a() adds a line, an() an angle, out() writes script.json"""
import json
V,S="VERIFIED","SUPPORTED";L=[];C=("appeal","originality","story","information","narration","length")
def a(part,place,when,text,vi,facts,purpose,picture,role,can="HIGH",instead="",explains=""):
    l=dict(id=f"{len(L)+1:02d}",part=part,place=place,when=when,text=text,vi=vi,facts=[dict(claim=c,status=s,source=u) for c,s,u in facts],board=dict(purpose=purpose,picture=picture,role=role,can=can,instead=instead))
    if explains:l["explains"]=explains
    L.append(l)
def an(title,text,sc,**k):return dict(title=title,text=text,marks=dict(zip(C,sc)),score=round(sum(sc)/6*10),**k)
def out(title,status,subject,question,thread,angles):
    d=dict(title=title,status=status,subject=subject,question=question,thread=thread,angles=angles,ends=json.load(open("ends.json",encoding="utf8")),lines=L)
    json.dump(d,open("script.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    n=sum(len(l["text"].split()) for l in L);p=sum(len(l["text"].split()) for l in L if l["when"]=="past");print(n,"words, past",p,round(p/n*100),"%",[len(l["text"].split()) for l in L[:3]],"min",round(n/140,2),round(n/120,2),[x["score"] for x in angles])
