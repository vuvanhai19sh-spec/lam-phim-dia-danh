"""Subtitles and credits of the film, from plan.json, rights.json and AUDIO_RIGHTS.json.  python texts.py"""
import json,re,textwrap,time,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent;J=lambda f:json.loads((P/f).read_text(encoding='utf-8'))
D=J('03_STORY/plan.json');R=J('02_FOOTAGE/rights.json')
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000)
blocks=[];BREATH={}      # silence put into the voice file after these words
for l in D['lines']:
    # long lines become two or more blocks, cut at sentence ends or commas, time shared by letters
    parts,cur=[],''
    for w in re.findall(r'[^,.;:?!]+[,.;:?!]*\s*',l['text']):
        if cur and (len(cur+w)>76 or cur.strip().endswith(BREATH.get(l['id'],('\0',0))[0])):parts.append(cur.strip());cur=''
        cur+=w
    end,rest=BREATH.get(l['id'],('\0',0));parts.append(cur.strip());n=sum(map(len,parts));t=l['t0'];d=l['t1']-l['t0']-rest
    for p in parts:blocks.append([t,t+d*len(p)/n,p]);t+=d*len(p)/n+rest*p.endswith(end)
out=[]
for i,(a,b,t) in enumerate(blocks):
    b=min(b+.35,blocks[i+1][0]-.04) if i+1<len(blocks) else b+.35
    w=textwrap.wrap(t,42);w=w if len(w)<3 else textwrap.wrap(t,50)
    out.append(f"{i+1}\n{f(a)} --> {f(b)}\n"+'\n'.join(w)+'\n')
(P/'05_EXPORT').mkdir(exist_ok=True);(P/'05_EXPORT/charles.srt').write_text('\n'.join(out),encoding='utf-8')
T=J('research/titles.json') if (P/'research/titles.json').exists() else {}
WT={'https://commons.wikimedia.org/wiki/File:Statue_Of_Liberty_4k_Drone.webm':'Statue Of Liberty 4k Drone'};PT={'a1906':'Arrival of emigrants [i.e. immigrants], Ellis Island','e1903':'Emigrants [i.e. immigrants] landing at Ellis Island','s1898':'Statue of Liberty'};pd=set()
yt,px,wm,pb={},set(),set(),set()
for s in D['shots']:
    r=R[s['clip']];u=r['url']
    if 'youtube.com' in u:
        g=P.parent/'02_FOOTAGE/yt'/(u.split('v=')[1]+'.info.json')
        if u not in T and g.exists():T[u]=json.loads(g.read_text(encoding='utf8'))['title']      # the page may forbid embedding, then oembed answers 401
        if u not in T:
            T[u]=json.load(urllib.request.urlopen(f'https://www.youtube.com/oembed?url={u}&format=json',timeout=30))['title'];time.sleep(3)
        yt.setdefault(u,r['creator'])
    elif r['license']=='Public domain':pd.add('- Statue interior and base: National Park Service, '+u if 'nps.gov' in u else f'- {r["creator"]}: "{PT["a1906" if "00694368" in u else "e1903" if "Ellis" in u else "s1898"]}", {u}')
    elif 'wikimedia' in u:wm.add(f'- "{WT[u]}" by {r["creator"]}, {u}, licensed under CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). Trimmed, cropped, speed and color adjusted, original sound removed.')
    elif 'pixabay' in u:pb.add(r['creator'])
    elif 'pexels' in u:px.add(r['creator'].split('--')[0].strip())
(P/'research/titles.json').write_text(json.dumps(T,ensure_ascii=False,indent=1),encoding='utf-8')
c=["CREDITS (keep these lines in the video description)","Music: 'Wildflowers' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au","",
*(["Some scenes are used under YouTube's Creative Commons Attribution license (reuse allowed). Trimmed, cropped, speed and color adjusted, original sound removed:",*[f'- "{T[u]}" by {a}, {u}' for u,a in yt.items()],""] if yt else []),*(['Wikimedia Commons:',*sorted(wm),''] if wm else []),*(['Public domain:',*sorted(pd),''] if pd else []),
"Other footage via Pexels (www.pexels.com)",*(['Footage via Pixabay: '+', '.join(sorted(pb))] if pb else []),
"Additional sounds: Joseph SARDIN - BigSoundBank.com",
"Ambient sounds were added in the edit."]
(P/'05_EXPORT/credits.txt').write_text('\n'.join(c),encoding='utf-8');print(len(out),'subtitles',len(yt),'videos',len(px),'Pexels authors')
