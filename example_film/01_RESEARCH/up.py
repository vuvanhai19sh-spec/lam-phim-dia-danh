# up.py out.jpg clip@t ... : upright clips in full height, 12 per row, with lines every tenth of the height
import sys,subprocess,io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
def g(a):
    c,t=a.split('@');r=subprocess.run(['ffmpeg','-v','error','-hwaccel','cuda','-ss',t,'-i',f'../02_FOOTAGE/px/{c}.mp4','-frames:v','1','-vf','scale=330:586:force_original_aspect_ratio=decrease,pad=330:586','-f','image2pipe','-c:v','png','-'],capture_output=True)
    try:m=Image.open(io.BytesIO(r.stdout)).convert('RGB')
    except Exception:print(a,r.stderr[-80:]);m=Image.new('RGB',(330,586))
    d=ImageDraw.Draw(m)
    for k in range(1,10):d.line((0,k*58.6,10,k*58.6),fill='red',width=2)
    d.text((12,3),a,fill='yellow',stroke_width=2,stroke_fill='black');return m
with ThreadPoolExecutor(5) as e:R=list(e.map(g,sys.argv[2:]))
S=Image.new('RGB',(9*330,-(-len(R)//9)*586))
for i,m in enumerate(R):S.paste(m,(i%9*330,i//9*586))
S.save(sys.argv[1],quality=86)
