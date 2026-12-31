"""packaging.json with the real times of the edit."""
import json
from pathlib import Path
import storyb as S
D=json.loads(Path('packaging_src.json').read_text(encoding='utf8'));start={}
for s in S.T['shots']:
    for l in (s['line'],*s['also']):start.setdefault(l,s['t0'])
f=lambda t:'%d:%02d'%divmod(int(t+.999),60)
D['chapters']=[[f(start[i]) if i!='01' else '0:00',n] for i,n in zip(['01','04','05','06','07','08','09','11','13','14'],D.pop('N'))]
D['shorts']=[{'from':a,'to':b,'first_line':o,'screen':c} for a,b,o,c in D.pop('S')]
Path('packaging.json').write_text(json.dumps(D,ensure_ascii=False,indent=1),encoding='utf8');print(D['chapters'])
