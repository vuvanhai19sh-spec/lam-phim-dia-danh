"""transcribe the finished lines 04_EDIT/voice/*.wav and compare with the script: python chkall.py part of"""
import sys,re,json,difflib,soundfile as sf,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
a,b=int(sys.argv[1]),int(sys.argv[2]);m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=5);pl=lambda t:re.findall(r'[a-z]+',re.sub(r"[-']",'',t.lower()))
for i,l in enumerate(json.load(open('03_STORY/script.json',encoding='utf8'))['lines']):
    if i%b!=a:continue
    y,sr=sf.read(f"04_EDIT/voice/{l['id']}.wav",dtype='float32');h=' '.join(z.text for z in m.transcribe(resample_poly(y,1,3).astype(np.float32),beam_size=5)[0]);x,z=pl(l['text']),pl(h);d=[(' '.join(x[p:q]),' '.join(z[r:s])) for t,p,q,r,s in difflib.SequenceMatcher(None,x,z,autojunk=False).get_opcodes() if t!='equal'];print(l['id'],f'{len(y)/sr:.1f}s',d or 'same',flush=True)
