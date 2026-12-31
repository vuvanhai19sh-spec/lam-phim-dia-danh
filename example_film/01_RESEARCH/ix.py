import subprocess,glob,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
F=sorted(glob.glob('../02_FOOTAGE/px/*.mp4'))
def g(f):
    d=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height:format=duration','-of','csv=p=0',f],stdout=-1,text=True).stdout.replace('\n',',').split(',');d=[x for x in d if x]
    try:D=float(d[-1])
    except Exception:return None
    r=subprocess.run(['ffmpeg','-v','0','-ss',f'{D*.5:.2f}','-i',f,'-frames:v','1','-vf','scale=240:135:force_original_aspect_ratio=decrease,pad=240:135:(ow-iw)/2:0','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=-1).stdout
    m=Image.frombytes('RGB',(240,135),r) if len(r)==240*135*3 else Image.new('RGB',(240,135));ImageDraw.Draw(m).text((3,2),f'{os.path.basename(f)[:-4]} {D:.0f}s',fill='yellow',stroke_width=2,stroke_fill='black');return m
with ThreadPoolExecutor(8) as e:R=[m for m in e.map(g,F) if m]
S=Image.new('RGB',(2400,-(-len(R)//10)*135))
for k,m in enumerate(R):S.paste(m,(k%10*240,k//10*135))
S.save('v/ix.jpg',quality=85);print(len(R))
