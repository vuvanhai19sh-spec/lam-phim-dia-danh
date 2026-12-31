import sys,soundfile as sf,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
l=sys.argv[1];n=float(sys.argv[2]);m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=5);y,sr=sf.read(f'04_EDIT/voice/{l}.wav',dtype='float32');print(l,' '.join(z.text for z in m.transcribe(resample_poly(y[-int(n*sr):],1,3).astype(np.float32),beam_size=5)[0]))
