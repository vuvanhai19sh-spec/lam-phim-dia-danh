# fr.py out.jpg cols  clip@t[@x,y,w] ... : full-size frames with crop, 640 wide
import sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
F='../02_FOOTAGE/';N=int(sys.argv[2])
def g(a):
    c,t,*k=a.split('@');p=next(F+c+x for x in ('.webm','.mp4') if os.path.exists(F+c+x)) if c.startswith('yt/') else F+'px/'+c+'.mp4'
    vf='scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2'
    if k:x,y,w=map(float,k[0].split(','));vf=f'crop=iw*{w}:iw*{w}*9/16:iw*{x}:min(ih*{y}\\,ih-iw*{w}*9/16),scale=640:360'
    r=subprocess.run(['ffmpeg','-v','error','-hwaccel','cuda','-ss',t,'-i',p,'-frames:v','1','-vf',vf,'-f','image2pipe','-c:v','png','-'],capture_output=True);import io
    try:m=Image.open(io.BytesIO(r.stdout)).convert('RGB').resize((640,360) if k or True else None)
    except Exception:print(a,r.stderr[-100:]);m=Image.new('RGB',(640,360))
    ImageDraw.Draw(m).text((4,3),a,fill='yellow',stroke_width=2,stroke_fill='black');return m
with ThreadPoolExecutor(4) as e:R=list(e.map(g,sys.argv[3:]))
S=Image.new('RGB',(N*640,-(-len(R)//N)*360))
for i,m in enumerate(R):S.paste(m,(i%N*640,i//N*360))
S.save(sys.argv[1],quality=88)
