import faulthandler;faulthandler.dump_traceback_later(45,exit=False)
import sys,os,torch;sys.path[:0]=['@TTSCODE@',os.path.dirname(os.path.abspath(__file__))]
from say import chunks,P;from ming_tts import MingTTS
m=MingTTS('@TTSMODEL@',text_normalization=False);only=sys.argv[2:]
for seed in eval(sys.argv[1]):
    for l,k,s in chunks():
        f=f'{P}_voice/raw/{l}_{k}_{seed}.wav'
        if (only and l not in only) or os.path.exists(f):continue
        torch.manual_seed(seed);m.synthesize(task='IP',controls={'ip':'UK_George'},text=s,use_zero_spk_emb=True,raw_text=True,language_id='English',output_path=f,**({'sigma':.25+.05*(seed%3),'temperature':0.0}))
    print('seed',seed,flush=True)
