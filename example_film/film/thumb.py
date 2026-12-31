"""thumbnail: the lamplighter in his red cape, film of the City of Prague (CC BY, credited)"""
import subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
subprocess.run(['ffmpeg','-v','error','-y','-ss','38.7','-i','../02_FOOTAGE/yt/pg7.mp4','-frames:v','1','-vf','crop=iw*.86:ih*.86:iw*.12:ih*.02','_gate/t.png'],check=True)
I=Image.open('_gate/t.png').convert('RGB').resize((1280,720),3);I=ImageEnhance.Contrast(ImageEnhance.Color(I).enhance(1.15)).enhance(1.05)
I=ImageEnhance.Brightness(I).enhance(1.35);f=ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',130);T="NOT NEEDED";p=(640,625);s=Image.new('RGBA',I.size);ImageDraw.Draw(s).text(p,T,font=f,anchor='mm',fill=(0,0,0,240),stroke_width=11,stroke_fill=(0,0,0,240));s=s.filter(ImageFilter.GaussianBlur(10));I.paste(s,(0,0),s);I.paste(s,(0,0),s);ImageDraw.Draw(I).text(p,T,font=f,anchor='mm',fill=(255,250,235));I.save('05_EXPORT/thumb.jpg',quality=92)
