# overview of all online clips: one row per clip, ten pictures. python yo.py out.jpg names...
import subprocess,sys,os,glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
D='../02_FOOTAGE/yt/';J=[]
for n in sys.argv[2:]:
    f=(glob.glob(D+n+'.mp4')+glob.glob(D+n+'.webm'))[0];d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],stdout=-1,text=True).stdout);J+=[(n,f,d*(k+.5)/12) for k in range(12)]
def g(j):
    r=subprocess.run(['ffmpeg','-v','0','-hwaccel','cuda','-ss',f'{j[2]:.2f}','-i',j[1],'-frames:v','1','-vf','scale=240:135:force_original_aspect_ratio=decrease,pad=240:135:(ow-iw)/2:0','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=-1).stdout
    m=Image.frombytes('RGB',(240,135),r) if len(r)==97200 else Image.new('RGB',(240,135));ImageDraw.Draw(m).text((3,2),f'{j[0]} {j[2]:.0f}',fill='yellow',stroke_width=2,stroke_fill='black');return m
with ThreadPoolExecutor(6) as e:R=list(e.map(g,J))
S=Image.new('RGB',(12*240,len(R)//12*135))
for k,m in enumerate(R):S.paste(m,(k%12*240,k//12*135))
S.save(sys.argv[1],quality=85)
