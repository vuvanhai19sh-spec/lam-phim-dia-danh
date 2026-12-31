"""Creative Commons search on YouTube without download: python ycc.py out.txt "query" ...  -> id|seconds|views|channel|title, no repeats"""
import subprocess,sys,json,urllib.parse
from concurrent.futures import ThreadPoolExecutor
def q(s):
    u='https://www.youtube.com/results?search_query='+urllib.parse.quote(s)+'&sp=EgIwAQ%3D%3D'
    r=subprocess.run([sys.executable,'-m','yt_dlp','--no-warnings','--flat-playlist','-I','1:25','-J',u],capture_output=True,timeout=60)
    try:return s,[(e['id'],int(e.get('duration') or 0),e.get('view_count') or 0,e.get('channel') or '',e.get('title') or '') for e in json.loads(r.stdout)['entries']]
    except Exception:return s,[('ERR',0,0,'',r.stderr[-120:].decode('utf8','replace'))]
S=set();O=[]
with ThreadPoolExecutor(4) as x:
    for s,l in x.map(q,sys.argv[2:]):
        O.append('# '+s)
        for e in l:
            if e[0] not in S:S.add(e[0]);O.append('|'.join(map(str,e)))
open(sys.argv[1],'w',encoding='utf8').write('\n'.join(O));print(len(S))
