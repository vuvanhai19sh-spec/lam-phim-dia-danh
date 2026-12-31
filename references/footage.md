# Free footage

Sources used: Pexels, Pixabay (look at the licence of every clip), Creative Commons films on YouTube, Wikimedia Commons. A Creative Commons label is the word of the uploader, not proof: record it as unverified and credit the author. Watermark = other clip, or its clean inner part when the licence allows changes.

**Pexels, many searches at once.** Open pexels.com in the browser and run this once in the page, then call it with up to 12 searches (`[words, page]`):
```js
window.F=async(Q)=>{const O=[];const all=new Set();for(const [q,p] of Q){try{const r=await fetch('/search/videos/'+encodeURIComponent(q)+'/'+(p>1?'?page='+p:''));const t=await r.text();const s=[...new Set([...t.matchAll(/\/video\/(?:[^"\/\\]*-)?(\d{5,})/g)].map(m=>m[1]))].filter(x=>!all.has(x));s.forEach(x=>all.add(x));O.push(q+'|'+p+'|'+r.status+' '+s.length+': '+s.join(' '))}catch(e){O.push(q+' '+e)}await new Promise(r=>setTimeout(r,700))}return O.join('\n')};
await F([['burj khalifa drone',1],['burj khalifa night',1]])
```
**Look before downloading:** `python scripts/lib/pxs.py sheet.jpg [-p] ids...` makes a sheet from the public preview pictures (`-p` upright clips).
**Download:** put the ids into `02_FOOTAGE/px2.txt`, run `bash get2.sh` in `02_FOOTAGE`.
**YouTube:** `python scripts/lib/ycc.py out.txt "words" ...` lists Creative Commons films. In `02_FOOTAGE/yt`: `bash get.sh name videoid from-to` takes one section. When YouTube asks for a sign-in or a bot check: stop, do not go around it.
**Look inside:** in `01_RESEARCH`: `python ys.py out.jpg file from step number columns` (sheet along the time), `python fr.py out.jpg columns clip@second ...` (single pictures), `python ix.py` (index of all clips).

Watch out
- Many titles are wrong: compare the building itself, not the title.
- 1080p60 files from YouTube can be HDR: ask for `[dynamic_range=SDR]`; the gate refuses HDR.
- 24 pictures a second inside a 25 or 30 film: copied pictures. Repair with `ffmpeg -vf "mpdecimate,setpts=N/25/TB" -r 25` or `qc/scripts/even.py`, `pace.py`.
- One landmark gives the same picture again and again: measure look-alikes with `film/cand.py` before planning; use people, details and rooms.

**More ways to look:** `python up.py out.jpg clip@second ...` shows upright clips in full height with a red tick every tenth (for the crop), `python yo.py out.jpg names...` twelve pictures of every online clip. Times need a leading digit (`0.5`, not `.5`).

**HDR file already on disk (color_transfer arib-std-b67):** convert the needed seconds instead of loading it again:
```bash
ffmpeg -ss <from> -t <seconds> -i in.webm -an -vf "zscale=t=linear:npl=203:min=bt2020nc:pin=bt2020:tin=arib-std-b67:rin=tv,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -r 60 -c:v libx264 -crf 14 -color_primaries bt709 -color_trc bt709 -colorspace bt709 out.mp4
```
Write the second at which the new file starts into `ORIGIN` of `storyb.py`, else the 9.8 s rule can not be checked.

Clips already used, and clips that show a wrong building: `private/films.md`, if it exists. Write your own list from the first film on.
