"""Parallel stills and video for filmb: every shot is an own task; the dissolve pair is one task.  python par6.py stills|video [shot ids]"""
import sys,subprocess,os,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
P=Path(__file__).resolve().parent;SEG=P/'04_EDIT/seg'
def load():
    sys.argv=['x'];import filmb as f,cv2;cv2.setNumThreads(3);return f
def still(n):
    import cv2;f=load();s=f.SB[n-1];l=f.B.look(s);r=[]
    for q in(.04,.95):r.append(cv2.resize(f.label(s,int(q*s['frames']),f.B.grade(next(f.B.frames(s,q)),l)),(400,225),interpolation=3))
    import numpy as np;p=np.hstack(r);cv2.putText(p,f"{s['shot']} {s['t0']:.0f}s",(6,20),0,.6,(0,255,255),2);cv2.imwrite(str(P/f"04_EDIT/st_{n:02d}.png"),p);return n
def seg(ns):
    import cv2,numpy as np,json,hashlib;f=load();B=f.B;tot=sum(s['frames'] for s in f.SB);W,H=2560,1440;o=SEG/f'{ns[0]:02d}.mp4';hold=[];cnt=0
    g0=[f.SB[j-1] for j in ns];key=hashlib.md5(json.dumps([[{k:v for k,v in s.items() if k not in('n','scene','t0','t1','line','also','group','shot','clip','cube_filter')},s['n'] in B.DARK,s['n'] in B.WARM,B.DISSOLVE.get(s['n'],0)] for s in g0]).encode()).hexdigest()
    if g0[0]['n']<=f.opening.SHOTS:key+='_'+hashlib.md5(Path(f.opening.__file__).read_bytes()).hexdigest()[:8]
    if g0[0]['t0']<14.6 or g0[-1]['n']==len(f.SB):key+=str(g0[0]['t0'])      # title or final fade inside
    c=SEG/f'{key}.mp4'
    if c.exists():return ns[0],'cached',key
    o=SEG/f'{key}.part.mp4'
    e=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709','-c:v','libx264','-threads','4','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv','-video_track_timescale','30000',str(o)],stdin=subprocess.PIPE)
    n=round(f.SB[ns[0]-1]['t0']*30)
    for j in ns:
        s=f.SB[j-1];l=B.look(s);pre=B.DISSOLVE.get(j,0);nx=B.DISSOLVE.get(j+1,0)
        for k,g in enumerate(B.frames(s,pre=pre)):
            g=B.grade(g,l)
            if k<pre:a=(k+1)/(pre+1);g=cv2.addWeighted(hold[k],1-a,g,a,0)
            elif k-pre>=s['frames']-nx:hold.append(g);continue
            g=f.label(s,k-pre,g);left=(tot-n)/30
            if left<1.5:g=(g*(left/1.5)).astype(np.uint8)
            e.stdin.write(g.tobytes());n+=1;cnt+=1
    e.stdin.close();e.wait();o.rename(c);return ns[0],cnt,key
if __name__=='__main__':
    m=sys.argv[1];only=set(sys.argv[2:]);f=load();SB=f.SB;t=time.time()
    if m=='stills':
        import cv2,numpy as np
        with ProcessPoolExecutor(6) as p:list(p.map(still,[s['n'] for s in SB if s['shot'] in only or not (P/f"04_EDIT/st_{s['n']:02d}.png").exists()]))
        R=[cv2.imread(str(P/f"04_EDIT/st_{s['n']:02d}.png")) for s in SB]
        while len(R)%3:R.append(R[0]*0)
        cv2.imwrite(str(P/'04_EDIT/stills.jpg'),np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,86])
    else:
        sys.path.insert(0,'@SKILL@/qc/scripts');import gate;gate.require_pre(P)
        SEG.mkdir(exist_ok=True);D=set(f.B.DISSOLVE);G=[]
        for s in SB:
            if s['n'] in D:G[-1].append(s['n'])
            else:G.append([s['n']])
        ids={s['n']:s['shot'] for s in SB};todo=[g for g in G if not only or any(ids[x] in only for x in g)]
        K={}
        with ProcessPoolExecutor(4) as p:
            for r in p.map(seg,todo):K[r[0]]=r[2];print(r[:2],round(time.time()-t),flush=True)
        if only:sys.exit(print({ids[k]:v for k,v in K.items()}))
        (SEG/'list.txt').write_text('\n'.join(f"file '{K[g[0]]}.mp4'" for g in G))
        import pieces
        if not pieces.main(P,SEG/'list.txt'):sys.exit(1)      # shaking, jerking, dark or burnt shots stop here, before sound and film are put together
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(SEG/'list.txt'),'-c','copy',str(P/'04_EDIT/picture.mp4')],check=True)
    print(m,'done',round(time.time()-t))
