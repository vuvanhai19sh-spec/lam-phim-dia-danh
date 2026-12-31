"""Charles Bridge: plan, sound and mux.  python filmb.py prep|audio|mux"""
import json,sys,subprocess
from pathlib import Path
import cv2,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;R0=P.parent.parent.parent;sys.path[:0]=['@SKILL@/scripts/lib','@SKILL@/qc/scripts']
import build as B,fixshot as F,motion_check as MC,pipeline,gate,colour,opening
from concurrent.futures import ThreadPoolExecutor
FT=P.parent/'02_FOOTAGE';TITLE=dict(name='Charles Bridge',country='Czech Republic',t0=opening.T0,t1=opening.T1)
PM={}
def path(f):return Path(PM[f])
MC.src=path;E=P/'04_EDIT';J=lambda f:json.loads((P/f).read_text(encoding='utf-8'));MISS='missing'
def prep():
    import storyb as S;N=S.S;out=[]
    for s,c in zip(N,S.T['shots']):
        n=s['no'];v=cv2.VideoCapture(s['src']);fps,D=v.get(5),v.get(7)/v.get(5);t=s['source_in'];st=s['speed']*fps/30;q=t*fps%1
        if .001<q<.5:t=max(0,round(t-(q+.3)/fps,4))      # between two source pictures the first one would be shown twice
        if 0<D<1e4 and t+4.9*s['speed']>D-.03:raise SystemExit(f"shot {n} {s['file']}: source ends at {D:.2f} s")
        out.append(dict(n=n,scene=n,shot=f'S{n:02d}',line=s['line'],clip=f'S{n:02d}',src=s['src'],group=s['group'],drone=s['drone'],file=s['file'],source_in=t,speed=s['speed'],interp=1 if st<.967 or abs(st-round(st))>.003 else 0,stab=s['stab'],push=s['push'],crop=s['crop'],bytes=Path(s['src']).stat().st_size,source_fps=round(fps,3),source_size=[int(v.get(3)),int(v.get(4))],frames=c['frames'],also=c['also'],**({'text':s['text']} if s.get('text') else {}),t0=c['t0'],t1=round(c['t0']+4.9,3)))
    tag=lambda p:'bt709' not in (t:=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=color_space','-of','csv=p=0',p],stdout=-1,text=True).stdout) and 'smpte' not in t and 'bt470' not in t
    with ThreadPoolExecutor(8) as e:T=dict(zip({o['src'] for o in out},e.map(tag,{o['src'] for o in out})))
    for o in out:
        if T[o['src']]:o['untagged']=True
    gate.grades(P,out)
    json.dump(dict(total=S.T['total'],title=TITLE,lines=S.T['lines'],shots=out),open(P/'03_STORY/plan.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
    ch={};[ch.setdefault(l,[]).append(s['clip']) for s in out for l in (s['line'],*s['also'])];json.dump(ch,open(P/'03_STORY/chain.json','w'))
    R={}
    YTI=lambda i:json.loads((FT/f'yt/{i}.info.json').read_text(encoding='utf8'))
    for s,o in zip(N,out):
        i=s['source'];k,_,v=i.partition(':')
        if k=='yt':r=dict(url=f'https://www.youtube.com/watch?v={v}',creator=YTI(v)['uploader'],license='CC BY (YouTube label)',license_url='https://support.google.com/youtube/answer/2797468',commercial_use='Yes',status='UNVERIFIED: uploader not confirmed as owner; accepted by the channel owner')
        elif i[:2]=='pb':r=dict(url=f'https://pixabay.com/videos/id-{i[2:]}/',creator='Pixabay contributor',license='Pixabay Content License',license_url='https://pixabay.com/service/license-summary/',commercial_use='Yes',status='VERIFIED licence page')
        else:r=dict(url=f'https://www.pexels.com/video/{i}/',creator='Pexels contributor',license='Pexels License',license_url='https://www.pexels.com/license/',commercial_use='Yes',status='VERIFIED licence page')
        R[o['clip']]=r
    json.dump(R,open(P/'02_FOOTAGE/rights.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
    json.dump([dict(storyboard=pipeline.stamp(P),words='Duyệt',at='2026-12-31')],open(P/'approvals.json','w',encoding='utf8'),ensure_ascii=False)
    print(len(out),'shots',S.T['total'],'interp',sum(o['interp'] for o in out))
if (P/'03_STORY/plan.json').exists():
    D=J('03_STORY/plan.json');SB=D['shots'];PM.update({s['clip']:s['src'] for s in SB});num={s['shot']:s['n'] for s in SB};B.E=E;B.J=J;B.data=lambda:D;B.TITLE=None;B.DISSOLVE={}
    B.DARK=B.WARM=frozenset()
    for s in SB:s['cube_filter']=colour.cube_filter(s,E/'cube')
    def fr(s,only=None,pre=0):
        if only is None:
            for k,x in enumerate(F.frames(s,pre)):
                if s.get('push'):h,w=x.shape[:2];x=cv2.warpAffine(x,cv2.getRotationMatrix2D((w/2,h/2),0,1+s['push']/100*k/30),(w,h),flags=cv2.INTER_CUBIC)      # slow push that cancels the drift of the source
                yield x
            return
        k=max(0,int(only*(s['frames']-1)));yield next(F.frames({**s,'source_in':s['source_in']+k/30*s['speed'],'frames':1,'stab':None}))
    B.frames=fr;B.look=lambda s:None;B.grade=lambda f,l:f      # colour happens in ffmpeg, from the plan (colour.py of the skill film-qc)
OV={}
def label(s,k,g):
    """title of the fixed opening over its three shots; k = picture of the shot"""
    if s['n']>opening.SHOTS:return g
    a=opening.strength(s['t0']+k/30)
    if a<=0:return g
    H_,W_=g.shape[:2]
    if not OV:o=np.asarray(opening.overlay(TITLE['name'],TITLE['country'],W_,H_)).astype(np.float32);OV['c'],OV['a']=o[...,2::-1],o[...,3:]/255
    m=OV['a']*a;return np.clip(g*(1-m)+OV['c']*m,0,255).astype(np.uint8)
def audio():
    sys.path.insert(0,'@SKILL@/scripts/lib');import mixer as M,sound_library as SL
    from scipy.signal import resample_poly,butter,sosfilt
    from scipy.ndimage import uniform_filter1d as uf
    tot,SR=D['total'],M.SR;N=int(tot*SR);v=np.zeros(N,np.float32);AL=P/'06_AUDIO_LICENSED';db=lambda q:10**(q/20)
    for x in D['lines']:y,sr=sf.read(str(E/'voice'/f"{x['id']}.wav"),dtype='float32');y=resample_poly(y,SR//1000,sr//1000).astype(np.float32);a=int(x['t0']*SR);v[a:a+len(y)]+=y[:N-a]
    v*=.5/np.abs(v).max();rms=lambda x:x/(np.sqrt(np.mean(x**2))+1e-9);bp=lambda x,a,b:sosfilt(butter(2,(a,b),'band',fs=SR,output='sos'),x).astype(np.float32)
    lev=lambda x,tg,up,dn,w:x*10**(uf(np.clip(tg-10*np.log10(uf(x.astype(np.float64)**2,int(w*SR))+1e-9),-dn,up),int(w*SR))/20)
    ld=lambda f,k=0:SL.load(str(AL/f))[int(k*SR):];src=dict(wind=('bsb_0908.mp3',2,70,5000),town=('bsb_town.mp3',5,120,7000),fall=('bsb_0219.mp3',2,50,6000),river=('bsb_3222.mp3',5,80,7000),crowd=('bsb_crowd.mp3',2,120,7000))
    bed={k:lev(rms(bp(M.loop_to(ld(f,o),N,3),lo,hi)),0,6,14,.4).astype(np.float32) for k,(f,o,lo,hi) in src.items()};G={k:np.zeros(N,np.float32) for k in bed}
    PL={q:{} for q in bed};SND={'au6': ('crowd', -34), 'd18': ('crowd', -34), 'mus': ('crowd', -34), 'xa2': ('crowd', -34), '40966998': ('crowd', -34), 'au': ('crowd', -34), '34914812': ('crowd', -34), 'tou': ('crowd', -34), 'la4': ('crowd', -34), '4192592': ('crowd', -34), 'lx': ('crowd', -34), '39368454': ('crowd', -34), '41326793': ('crowd', -34), 'ev4': ('crowd', -34), 'e36': ('crowd', -34), 'e14': ('crowd', -34), 'pg4': ('crowd', -34), 'e39': ('crowd', -34), 'ev1': ('crowd', -34), 'e26': ('crowd', -34), 'e30': ('crowd', -34), '35998794b': ('crowd', -34), '40895525': ('river', -34), '5680014': ('river', -34), 'pb92414': ('river', -34), '41549697': ('river', -34), 'ni5': ('river', -34), 'ni4': ('river', -34), 'n11': ('river', -34), 'st': ('town', -34), 'pgf': ('town', -34), 'sst': ('town', -34), '41549694': ('town', -34), 'pgb': ('town', -34), 'su1': ('town', -34), '17629889': ('wind', -36), 'pb83421': ('wind', -36), '34918624': ('wind', -36), 'pg0': ('wind', -36), 'pgl': ('wind', -36), 'sn6': ('wind', -36), 'sn3': ('wind', -36), 'a0': ('wind', -36), 'a1': ('wind', -36)}
    for s in SB:
        k=s['shot']
        if s['file'] in SND:q,v_=SND[s['file']];PL[q][k]=v_
        
    for s in SB:
        a,b,k=int(s['t0']*SR),int(s['t1']*SR),s['shot'];hit=0
        for q,m in PL.items():
            if k in m:G[q][a:b]=db(m[k]);hit=1
        if not hit:q='wind';G[q][a:b]=db(-40)
    fol=sum(bed[k]*uf(G[k],int(.6*SR)) for k in bed)
    ml=SL.load(str(AL/'Wildflowers.mp3'));last=np.nonzero(np.abs(ml)>.003)[0][-1]/SR;st=max(0,last-tot+.4);ml=lev(ml,-22,12,11,4).astype(np.float32);sf.write(str(E/'music_level.wav'),ml,SR,subtype='FLOAT');print('music from',round(st,1),'of',round(last,1))
    L=D['lines'];mus=M.music_bed(str(E/'music_level.wav'),tot,start_s=st,level_db=-17,fade_in=1.5,fade_out=3,swells=[(p['t1']+.4,q['t0']-.4,1.5) for p,q in zip(L,L[1:]) if q['t0']-p['t1']>1.7]+[(L[-1]['t1']+.3,tot,2)]);print(M.mix(E,v,mus,fol.astype(np.float32),np.zeros(N,np.float32)))
def mux():
    f=P/'05_EXPORT/charles_1440p.mp4';subprocess.run(['ffmpeg','-y','-v','error','-i',str(E/'picture.mp4'),'-i',str(E/'mix.wav'),'-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',str(f)],check=True);print(f,f.stat().st_size>>20,'MB')
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');c=sys.argv[1]
    if c!='prep':pipeline.require_approval(P)
    {'prep':prep,'stills':B.stills,'video':B.video,'audio':audio,'mux':mux}[c]()
