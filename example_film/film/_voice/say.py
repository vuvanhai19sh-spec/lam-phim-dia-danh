"""chunks of the narration as they are spoken"""
import json,re
P='@FILM@/'
SUB={'1985':'nineteen eighty-five','2009':'two thousand and nine','2026':'twenty twenty-six','“':'','”':'','’':"'"}
def chunks():
    o=[]
    for l in json.load(open(P+'03_STORY/script.json',encoding='utf8'))['lines']:
        t=l['text']
        for a,b in SUB.items():t=t.replace(a,b)
        q=re.findall(r'.+?[.?!](?=\s+[A-Z]|$)',t)
        r=[]
        for s in (x.strip() for x in q):
            if r and (len(s.split())<5 or len(r[-1].split())<5):r[-1]+=' '+s
            else:r.append(s)
        o+=[(l['id'],k,s) for k,s in enumerate(r)]
    return o
if __name__=='__main__':
    for c in chunks():print(*c)
