# Commands, step by step

`QC` = `<this skill>/qc/scripts`. Run everything with `PYTHONIOENCODING=utf8` in Git Bash. Commands that last longer than two minutes run in the background.

| Step | In folder | Command | Result |
|---|---|---|---|
| narration | `03_STORY` | `python mk.py` | `script.json` |
| check | `03_STORY` | `python $QC/content.py script.json && python $QC/frame.py script.json` | both PASS |
| sheet for the owner | `03_STORY` | `python doc.py` | Vietnamese PDF with the text |
| voice | `film` | `<tts python> _voice/gen.py "[7]"` | `_voice/raw/*.wav` |
| hear it | `film` | `python _voice/chk.py 0 1`, `python _voice/make.py`, `python _voice/chkall.py 0 1` | every word is right |
| words per shot | `film` | `python _t/pre.py 39` | how many shots, which words fall on which shot |
| try clips | `film` | `python _t/candall.py list.txt nr`, `python _t/cs.py out.jpg nr list.txt` | measured pieces, sheet |
| plan | `film` | `python _t/plan.py && python storyb.py && python sync.py` | shot list with words |
| gate 1 | `film` | `bash gate1.sh` | `pre.log`, last line `PRE: PASS` |
| render | `film` | `bash finishb.sh > finish.log 2>&1` | `RENDERED` |
| texts | `film` | `python subs.py; python pk.py; python thumb.py; python post.py` | subtitles, `packaging.json`, thumbnail, text to post |
| examination | `film` | `python $QC/check.py . 05_EXPORT/<slug>_1440p.mp4 "05_EXPORT/<slug> 720p.mp4"` | `CHECK: PASS` |
| view | `film` | look at `_gate/big_*.jpg`, `view_*.jpg`, `ends_*.jpg`; `python rev.py` | `review.json` |
| deliver | `film` | `python $QC/gate.py deliver . 05_EXPORT/<slug>_1440p.mp4 "<target>.mp4"` | file for the owner |

Line of `list.txt` for `candall.py`: `name|clip|in|speed|crop|stab`, for example `7|7172081|2|.8|[0,.3,1]|` (Pexels: the plain number; YouTube: `yt/<file name>`). `crop` = `[x, y, width]` as parts of the source; `stab` is a list such as `[1.6,1.2,.02]`.

`storyb.py` stops with the name of the sentence that does not fit: give that sentence to a neighbour shot too, or change its speed in `_voice/make.py` (`FAST`).

Measured limits: shake .28 (.5 for a stabilised piece), copied pictures 3 %, skipped pictures 15 %, moving part of the picture at least 20 %, burnt area 12 %, crop at least 760 pixels wide.
