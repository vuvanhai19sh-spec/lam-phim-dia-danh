import sys,os,re,json,difflib,numpy as np,soundfile as sf,glob
from scipy.signal import resample_poly
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from say import chunks,P
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=5);pl=lambda t:re.findall(r'[a-z]+',t.lower().replace("'",''))
a,b=int(sys.argv[1]),int(sys.argv[2]);tot=0
for i,(l,k,s) in enumerate(chunks()):
    if i%b!=a:continue
    for f in sorted(glob.glob(f'{P}_voice/raw/{l}_{k}_*.wav')):
        x,sr=sf.read(f,dtype='float32');y=resample_poly(x,160,sr//100).astype(np.float32);h=' '.join(z.text for z in m.transcribe(y,beam_size=5)[0]);r=difflib.SequenceMatcher(None,pl(s),pl(h),autojunk=False).ratio()
        e=np.sqrt(np.convolve(y**2,np.ones(400)/400,'same'));q=np.nonzero(e>.02*e.max())[0];d=(q[-1]-q[0])/16000
        g=np.diff(q);print(l,k,f[-5:-4],f'{r:.2f} {d:.1f}s {60*len(s.split())/d:.0f}wpm gap{g.max()/16000 if len(g) else 0:.1f}',('' if r>.985 else '| '+s+' => '+h),flush=True)
