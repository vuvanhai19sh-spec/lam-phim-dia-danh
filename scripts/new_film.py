"""new film folder from the example:
python scripts/new_film.py --root "D:/films" --slug burj_khalifa --name "Burj Khalifa" --country "United Arab Emirates"
The scripts are ready to run. The DATA in them is still that of the Charles Bridge film and has to be rewritten: see the list at the end."""
import argparse,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;a=argparse.ArgumentParser()
for x in('root','slug','name','country'):a.add_argument('--'+x,required=True)
a=a.parse_args();cfg=R/'config.json';c=json.loads((cfg if cfg.exists() else R/'config.example.json').read_text(encoding='utf8'));T=Path(a.root)/'projects'/a.slug
if T.exists():raise SystemExit(f'{T} exists already: nothing changed')
shutil.copytree(R/'example_film',T)
for d in('02_FOOTAGE/px','02_FOOTAGE/yt','01_RESEARCH/v','film/04_EDIT/voice','film/04_EDIT/cube','film/04_EDIT/seg','film/05_EXPORT','film/_voice/raw'):(T/d).mkdir(parents=True,exist_ok=True)
q=lambda s:s.replace("'","\\'");M={'@SKILL@':R.as_posix(),'@FILM@':(T/'film').as_posix(),'@PROJECT@':T.as_posix(),'@HF@':c['hf_home'],'@TTSCODE@':c['tts_code'],'@TTSMODEL@':c['tts_model'],
 "name='Charles Bridge',country='Czech Republic'":f"name='{q(a.name)}',country='{q(a.country)}'",'charles_1440p':a.slug+'_1440p','charles 720p':a.slug+' 720p','charles.srt':a.slug+'.srt'}
for f in T.rglob('*'):
    if f.suffix in('.py','.sh'):
        t=f.read_text(encoding='utf8')
        for k,v in M.items():t=t.replace(k,v)
        f.write_text(t,encoding='utf8',newline='\n')
print('made',T)
print('''rewrite now:
 03_STORY/ends.json, 03_STORY/mk.py      the two ends and the narration -> script.json (copy it to film/03_STORY)
 film/_voice/say.py SUB, make.py FAST/SEED and the word count
 film/storyb.py names and film/_t/plan.py  the shots
 film/mkfacts.py                          what every clip shows, landmark, must
 film/_t/col.py                           colours by eye (start empty)
 film/filmb.py SND                        sounds by clip
 film/approvals.json                      the owner's own words and the date
 film/packaging_src.json, pk.py, post.py, thumb.py, rev.py, phu_de/*''')
