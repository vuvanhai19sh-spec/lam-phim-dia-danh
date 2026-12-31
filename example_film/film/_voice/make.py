"""raw sentences -> 04_EDIT/voice/<line>.wav, 48 kHz: even syllable rate, real pauses between sentences, one loudness"""
import os,re,subprocess,sys,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from say import chunks,P
FAST={'01':1.0,'02':1.0,'03':.92};SEED={('06',1):8};GAP={};L={};n=0;T=0
syl=lambda t:sum(max(1,len(re.findall(r'[aeiouy]+',w))-(w.endswith('e') and not w.endswith('le') and len(re.findall(r'[aeiouy]+',w))>1)) for w in re.findall(r"[a-z']+",t.lower()))
for l,k,s in chunks():
    f=f'{P}_voice/raw/{l}_{k}_{SEED.get((l,k),7)}.wav';x,sr=sf.read(f,dtype='float32');e=np.sqrt(np.convolve(x**2,np.ones(900)/900,'same'));q=np.nonzero(e>.012*e.max())[0];x=x[max(0,q[0]-1300):q[-1]+3000];d=(q[-1]-q[0])/sr
    r=syl(s)/d;t=FAST.get(l) or float(np.clip(4.05/r,.80,.94));sf.write('_voice/t.wav',x,sr);subprocess.run(['ffmpeg','-y','-v','error','-i','_voice/t.wav','-af',f'rubberband=tempo={t:.3f}:pitchq=quality:formant=preserved,aresample=48000','-ac','1','-c:a','pcm_f32le','_voice/u.wav'],check=True)
    y,sr=sf.read('_voice/u.wav',dtype='float32');v=np.abs(y)>.05*np.abs(y).max();y=y*(.09/np.sqrt(np.mean(y[v]**2)));a=int(.012*sr);y[:a]*=np.linspace(0,1,a);y[-a*3:]*=np.linspace(1,0,a*3)
    if l in L:L[l]+=[np.zeros(int(GAP.get((l,k-1),.38)*sr),np.float32)]
    L.setdefault(l,[]).append(y);print(l,k,f'{r:.1f} syl/s tempo {t:.2f}',end=' | ')
for l,z in L.items():z=np.concatenate(z);sf.write(f'04_EDIT/voice/{l}.wav',z,48000);T+=len(z)/48000;print(l,round(len(z)/48000,2),end='; ')
print('\ntotal',round(T,1),'s',round(488*60/T),'wpm')
