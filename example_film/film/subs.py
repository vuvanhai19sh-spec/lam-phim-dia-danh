"""phu_de/<lang>.txt (one line per English subtitle) -> phu_de/<lang>.srt with the times of the English file"""
import re,textwrap
from pathlib import Path
T=[b.split('\n')[1] for b in re.split(r'\n\n+',Path('05_EXPORT/charles.srt').read_text(encoding='utf8').strip())]
for l in('de','nl','no'):
    X=Path(f'phu_de/{l}.txt').read_text(encoding='utf8').strip().split('\n');assert len(X)==len(T),(l,len(X),len(T));o=[]
    for i,(t,x) in enumerate(zip(T,X),1):w=textwrap.wrap(x,44);w=w if len(w)<3 else textwrap.wrap(x,52);assert len(w)<3,x;o.append(f"{i}\n{t}\n"+'\n'.join(w)+'\n')
    Path(f'phu_de/{l}.srt').write_text('\n'.join(o),encoding='utf8');print(l,len(o))
