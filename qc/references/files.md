# Files of one film folder

All JSON is UTF-8. `n` and `no` count shots from 1. The film runs at 30 frames per second.

## `03_STORY/plan.json` - what will be rendered
```json
{"total": 222.67,
 "lines": [{"id": "01", "text": "A country may have taken its name from this harbor.", "t0": 1.6, "t1": 4.8}],
 "shots": [{"n": 1, "line": "01", "clip": "S01", "file": "river", "src": "D:/film/clips/river.mp4",
            "source_in": 2.6, "speed": 1, "frames": 147, "t0": 0.0, "crop": null, "stab": null, "push": 0,
            "grade": {}}]}
```
- `total`, `lines` with their times and the `line`, `t0`, `frames` of every shot come from `timing.lay(lines, voice, more, at, tight)`; `voice` holds the length of each recorded sentence, `more` adds shots to a sentence, `at` is the second of the sentence at which its second shot comes. A shot is always 147 frames (4.9 s).
- `timing.flow(lines, voice, chain, at, rest)` is the better clock: `chain` is a list with the sentence ids of every shot, `[["01"], ["02"], ["12"], ["12", "13"], ["33", "34"]]`. Sentences flow over cuts and short ones share a picture. `rest` weighs the pause after a sentence (1 plain, 2 twice as long, .4 close). It names the sentence that does not fit. A shot with more than one sentence has the others in `also`.
- `title`: `{"name": "Mont-Saint-Michel", "country": "France", "t0": 0.0, "t1": 14.7}`, required; drawn over the first three shots with `opening.overlay` and `opening.strength(second of the film)` (or `opening.filters`).
- `file` is the name of the source clip and the key in `facts.json`; `clip` is the key in `rights.json`.
- `source_in` in seconds of the source, `frames` in film frames, `t0` in seconds of the film.
- `crop`: null or `[x, y, width]` as parts of the source, 16:9.
- `stab`: null, or `[strength, zoom]`; strength 0 means held still. `push`: slow zoom in % per second.
- `untagged`: true when the source file does not state its colour space.
- `grade`: written by `gate.grades(film_dir, shots)`, never by hand.

## `03_STORY/script.json` - the narration, in the order of the road (see `frame.md`)
```json
{"lines": [{"id": "01", "text": "This is Mont-Saint-Michel, in Normandy, France.", "part": "air", "place": "whole rock"}]}
```
`part`: air, down, enter, through, inside, out, night. `place`: the one physical place the line speaks of, always under the same name. Check it with `python scripts/frame.py <script.json>`. A shot has the part of its `line`; in `story*.json` its `group` is the physical thing in the picture, one name for one thing.

For the content frame (`content.md`, checked by `scripts/content.py`) the file also has `subject` (`{"name": "Clerigos Tower", "kind": "tower", "town": "Porto"}`: one landmark, `kind` from the list in `content.py`; `owner_city` with the owner's own words is the only exception and is never set without such an order), `question` (the one question of the film), `angles` (three or more: `title`, `score`; one has `chosen: true` and `why`), `thread` (the words that come back in the last line), `ends` (`{"air": [two or more], "night": [one or more]}`, each `{"url", "at", "license", "seen"}`: free films looked at before the text is shown), and in every line `when` (`now` or `past`; a past line also has `explains`: the thing of today it makes clear) and:
```json
{"facts": [{"claim": "limit of three days, king Fernando, 1374", "status": "VERIFIED", "source": "https://..."}],
 "board": {"purpose": "merchants face the strong", "picture": "stone lane, closed door", "role": ["detail"], "can": "HIGH", "instead": ""}}
```
`facts` is an empty list when the line claims nothing.

## `story*.json` - why each shot is there
```json
{"shots": [{"no": 1, "line": "01", "file": "river", "group": "river", "size": "wide", "drone": true,
            "job": "introduce", "info": "The city holds on to both banks of a river"}]}
```
`info` is the one new thing the viewer learns. `size` has one fixed word per shot size.

## `facts.json` - what the clips really show, written after looking at them
```json
{"opening": 4,
 "need": {"*": ["porto"], "24": ["gaia"]},
 "must": {"41": ["hammer"]},
 "limits": {"bridge": 3},
 "scenes": {"market": {"lines": ["14", "16"], "spot": "market", "season": "summer"}},
 "clips": {"river": {"place": "porto", "time": "day", "season": "summer", "spot": "quay",
                     "proof": "landmark: iron arch bridge and round church on the cliff",
                     "shows": ["river", "bridge"], "inside": false}}}
```
- `route` (required): stages of the walk in order, `["far away", "the gate", "the street", ...]`. Every shot after the opening gets `zone` (one of them) and `light`: gold, blue, grey, sunset, dusk, night, morning, `none` (no sky or sunlight tells it) or `inside`; write them under `shots` or `clips`, after looking.
- Frame of the film (required, per shot after the opening): `set` (the subject, a unique name; its shots follow each other), `side` (front, back, left, right, top, low), `height` (aerial, elevated, eye, ground), `whole: true` when the whole landmark is seen from outside. The size (Toàn wide, Trung medium, Cận close) comes from the story file.
- `view`: where the camera stands and what it faces, in words; the same position gets the same words, whatever the time of day.
- `opening` is no longer written by hand: it is the number of shots of the part `air`. `need`: places a narration line may show, `*` for all others.
- `must`: things a line names; one of its shots must have them in `shows`. `limits`: how many separate times a subject may come back.
- `landmark`: the one thing the film is about, for example `"bridge"`; every clip must have this word in `shows`.
- `elsewhere` (only when the approved narration itself leaves the landmark): `{"words": "a few streets away", "lines": ["11", "12"]}`. The words must be in the first of these lines or the one before; the lines follow each other; at most a fifth of the shots may be without the landmark.
- `rest`: `{"18": "the gold of the nave"}`, sentences after which a silence of up to 4.8 s is earned, with the reason. `map`: true for a clip that is a map (at most two in a film); a map made by hand gets the licence `Own work` in `rights.json`.
- `time`: any, day, sunset, dusk, night, dawn, morning (a landmark film ends at night, see `frame.md`). `proof`: `landmark:`, `sign:` or `source:`; plain `title` is reported as unproven.
- `origin`: second of the online video at which the downloaded file begins; needed when several pieces come from one YouTube video.
- Optional: `season`, `spot`, `inside`, `down` (true only when the lens looks straight down and no sky or horizon is seen: the sky colour is then not judged), `no_white` (true only when nothing in the picture is white or grey by nature, for example green copper against plain sky: whites are then not judged), `logo` (visible mark: `{"name": "SkySquid", "boxes": [[left, top, right, bottom]]}` in parts of the picture; the crop must stay clear of every box), `tv`, `backwards`. `"shots": {"12": {...}}` overrides one shot.

## `02_FOOTAGE/rights.json`
```json
{"S01": {"url": "https://www.pexels.com/video/34396530/", "creator": "K", "license": "Pexels License",
         "license_url": "https://www.pexels.com/license/", "commercial_use": "Yes", "status": "VERIFIED licence page"}}
```

## Written by hand when needed
- `colour.json`: `{"river": {"wb": [1.05, 0.99, 0.98], "sat": 0.9}}`, values chosen by eye. Names: `wb lo hi gamma contrast mix sat sky tame clean`.
- `accept.json`: `{"PAN_REVERSED 17-18": {"false_alarm": "a lamp post crosses the picture, the camera keeps its way", "proof": "_gate/proof_17.jpg"}}`: only mistakes of the check, soft codes only, at most 3. Real faults are repaired.
- `review.json`: `{"film_md5": "...", "shots": {"1": "ok: what the picture shows"}}`, every shot, written while viewing `_gate/view_*.jpg`.

## `packaging.json` - what goes with the film, checked by `pack.py`
```json
{"title": "The Porto Bridge Eiffel Lost to His Former Partner", "thumb": "ONE IRON ARCH",
 "queries": ["dom luis bridge porto", "porto bridge history", "eiffel bridge porto"],
 "description": "first two lines carry the words of the queries", "tags": ["porto"],
 "chapters": [["0:00", "Halfway across"]],
 "shorts": [{"from": "05", "to": "12", "first_line": "new opening sentence", "screen": "words on the picture"}]}
```
`from` and `to` are sentence ids of the plan. A Short lasts 20 to 55 seconds.

# What the render script has to do
```python
import gate, colour, pieces
gate.grades(film_dir, shots)                         # while writing plan.json
gate.require_pre(film_dir)                           # stops the render when gate 1 is not green
colour.cube_filter(shot, film_dir + "/04_EDIT/cube") # ffmpeg filter: put it after crop and scale, before raw frames
pieces.main(film_dir, "04_EDIT/seg/list.txt") or sys.exit(1)   # every rendered shot by the measures of gate 2, before the pieces are joined
```
Export with `setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709`, -14 LUFS, peak below -1 dB.
