# video sheet: vs.py out.jpg rows clip... : 6 frames per clip, label id + size + length
import sys,subprocess,numpy as np,json
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
from pathlib import Path
F=Path(__file__).parent.parent/'02_FOOTAGE'
out,ids=sys.argv[1],sys.argv[2:];N=7;W,H=300,169
def g(i):
    p=F/'px'/f'{i}.mp4'
    j=json.loads(subprocess.run(['ffprobe','-v','0','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate:format=duration','-of','json',str(p)],capture_output=True,text=True).stdout)
    s=j['streams'][0];d=float(j['format']['duration']);R=[]
    for k in range(N):
        t=d*(k+.5)/N
        r=subprocess.run(['ffmpeg','-v','0','-noaccurate_seek','-ss',f'{t:.2f}','-i',str(p),'-frames:v','1','-vf',f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        m=Image.frombytes('RGB',(W,H),r) if len(r)==W*H*3 else Image.new('RGB',(W,H));D=ImageDraw.Draw(m)
        D.text((3,2),f'{i} {s["width"]}x{s["height"]} {eval(s["avg_frame_rate"]):.0f}fps {d:.0f}s' if k==0 else f'{t:.1f}',fill='yellow',stroke_width=2,stroke_fill='black');R.append(m)
    return R
with ThreadPoolExecutor(6) as e:Z=list(e.map(g,ids))
S=Image.new('RGB',(N*W,len(ids)*H))
for y,R in enumerate(Z):
    for x,m in enumerate(R):S.paste(m,(x*W,y*H))
S.save(out,quality=84);print(out,len(ids))
