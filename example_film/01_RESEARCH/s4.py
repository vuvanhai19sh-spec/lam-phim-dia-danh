import subprocess,sys,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
Q=sys.argv[2:];N=sys.argv[1]
def g(q):
    u="https://www.youtube.com/results?search_query="+urllib.parse.quote(q)+"&sp=EgIwAQ%253D%253D"
    try:r=subprocess.run([sys.executable,"-m","yt_dlp","--encoding","utf8","--flat-playlist","--playlist-end",N,"--print","%(id)s|%(duration)s|%(channel)s|%(title)s",u],capture_output=True,timeout=80).stdout.decode("utf8","replace")
    except Exception as e:r=""
    time.sleep(1);return q,[x for x in r.splitlines() if x]
seen={}
for q,L in ThreadPoolExecutor(2).map(g,Q):
    print("##",q,len(L))
    for x in L:seen.setdefault(x.split("|")[0],x)
K=("",)
open("s4/all.txt","a",encoding="utf8").write("\n".join(x for x in seen.values() if any(k in x.lower() for k in K))+"\n")
