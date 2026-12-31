# ys.py out.jpg file t0 step n [cols] : frames of a long clip
import sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
o,f,t0,st,n=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]);N=int(sys.argv[6]) if len(sys.argv)>6 else 7;W,H=300,169
def g(k):
    t=t0+k*st;r=subprocess.run(['ffmpeg','-v','0','-hwaccel','cuda','-extra_hw_frames','2','-noaccurate_seek','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    m=Image.frombytes('RGB',(W,H),r) if len(r)==W*H*3 else Image.new('RGB',(W,H));ImageDraw.Draw(m).text((3,2),f'{t:.0f}',fill='yellow',stroke_width=2,stroke_fill='black');return m
with ThreadPoolExecutor(4) as e:R=list(e.map(g,range(n)))
S=Image.new('RGB',(N*W,-(-n//N)*H))
for k,m in enumerate(R):S.paste(m,(k%N*W,k//N*H))
S.save(o,quality=84);print(o)
