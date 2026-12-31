# Film QC

This folder is the only copy of the checks. A correction is made HERE first, then the film is run through it. "Owner" is the person the film is made for; reply in their language, short.

- Scripts: `scripts/`, run with `PYTHONIOENCODING=utf8`.
- File formats and what a render script must call: `references/files.md`.
- **The frame of every landmark film: `references/frame.md`. Read it first, before the narration.**
- **The content frame of every film: `references/content.md`** (version 2.0, owner, 2026-12-30: unchanged until the owner changes it). What is told and in which order it is made.
- Paths and the newest film of this machine: `local/notes.md`, if it exists.

## A. The road of a film (no step may be skipped)

| Step | Do | Gate |
|---|---|---|
| 0 | Choose ONE landmark, not a city. The story never leaves it; the town is only background. | |
| 0 | Story first, footage later. See "The yt-* skills" below: `yt-viral`, then `yt-script`. One thread, people, a loss, a turning point, like a travel feature in a big newspaper. Clusters of about 5 sentences: wide, closer, explore, detail, payoff. | the owner approves the wording |
| 0a | **The content frame**: research of the place as it is today, three story angles, the best one, blueprint, narration, review and score. Before that only the two ends are searched (drone opening, lit landmark at night), other clips after the owner has approved. | **`content.py <script.json>`** before the owner reads it; `CONTENT` in gate 1 |
| 0b | **The road** (owner, 2026-12-26): introduction all drone, best pictures first; down to medium shots and a slow push towards the landmark; then step by step from outside to inside; last sentence, whole landmark at night. The NARRATION has to run in this order first: `part` and `place` for every line. | **`frame.py <script.json>`** before the owner reads it; `PARTS`, `AIR`, `DOWN`, `AWAY`, `THING_BACK`, `NOT_EVENING`, `NIGHT_END` in `gate.py pre`: hard |
| 1 | Narration fixed by the owner: word for word. Picture chain in `story*.json`: every shot has a job and new information. | |
| 1b | The opening has ONE form for every film (owner, 2026-12-26): 3 shots from the air, 14.7 s. Title NAME + COUNTRY: large, bottom middle, over all three shots from 0 to 14.7 s (owner, 2026-12-29). Shot 1: widest aerial, "This is <name>, in <region>, <country>." Shot 2: the surprising thing. Shot 3: the question. Story from 14.7 s. Title and timing come from `scripts/opening.py`, never drawn by hand. LOCKED (owner, 2026-12-27): only name, region, country, surprise and question change; no film sets its own times, letters or place. | `OPENING` in `gate.py pre` (plan) and `post` (the title is read on the finished picture) |
| 1c | **The film is one walk.** Write the stages in order (`route` in `facts.json`), give every shot its stage (`zone`) and its `light`. Forward only, at least two shots per stage, one light per stage, a low sun never comes back. Choose clips for the stage and the light first, for beauty second. When the best clip does not fit its stage, it is not used. | `NO_ROUTE`, `ROUTE`, `HOP`, `LIGHT`: hard, `accept.json` has no effect |
| 1d | **The whole film is one frame** (owner, 2026-12-26: "the whole video follows the frame, not each sentence"). Use the skill `director-brain` before choosing clips. One subject at a time: wide, medium, close (or the reverse), then the next subject; a subject never comes back. Neighbours never have the same size, side and height. The film goes far, closer, inside, out again, evening, night (the older ending "next morning" is no longer used), and holds its last picture 5 to 10 s after the last word. Write `set`, `side`, `height`, `whole` for every shot AFTER looking at the pictures in a row. | `NO_SET`, `SET_SPLIT`, `SET_THIN`, `SET_ORDER`, `SAME_ANGLE`, `WHOLE`, `FEW_CLOSE`, `MANY_AERIAL`, `FRAME`, `END_HOLD`: hard |
| 2 | LOOK at every clip at full size, then write `facts.json`: place, time, season, spot, proof, shows, inside. Write under `must` the things a sentence names. | |
| 3 | Lay the clock with `timing.lay` from the recorded sentences. Write `plan.json` with the colour correction of every shot. | **`gate.py pre <film dir>`** |
| 4 | Look at before/after pictures of the colours. Fix the plan until gate 1 is green. Only then render, once, in the background. | `gate.require_pre` stops the render without it; `pieces.py` measures every rendered shot like gate 2 and stops before sound and film are put together |
| 5 | Mix and mux. Then the whole examination in one command, with every other size of the film as a further argument. It runs the finished-film gate, sound, title pack, edge pictures, all logs and all files. | **`check.py <film dir> <film> [720p file]`**, last line `CHECK: PASS` |
| 6 | View EVERY `_gate/view_*.jpg` and `_gate/ends_*.jpg` (first and last frame of every shot): picture against sentence, direction, colour, pairs. Answer section D. Write one line per shot in `review.json`; for a new or changed shot write a new line. `packaging.json` comes from the yt-* skills. | **`gate.py deliver <film dir> <film> <target.mp4>`** |

### The yt-* skills (sibling folders; where each one belongs)
| When | Skill | Result |
|---|---|---|
| Choosing the landmark | `yt-viral`, `yt-plan` | outliers against each channel's own median; order of the next films |
| Step 0, wording | `yt-script` | five openings scored, two shown to the owner |
| Step 6, after `post` | `yt-package`, `yt-seo`, `yt-chapters`, `yt-shorts` | `packaging.json`, checked by `pack.py` |
| Step 6, the edit | `yt-edit` | only its REPEAT list; its DEAD list are the pauses this owner wants, never cut them |
| After the owner has published | `yt-retention`, `yt-comment`, `yt-audit` | need the owner's Studio export, pasted comments, a channel with films |

Their scores count words. They are a hint, never a reason to change a fact, to promise what the film does not show, or to call something good.

Nothing reaches the owner without `deliver`. **No known fault is handed over** (owner, 2026-12-29): repair it first, however soft its code is; also a shot I would name as weak myself. When no clip or framing repairs it, the film is not sent: tell the owner what is missing and ask.

### Outside eyes (after step 6, while there is time to change the film)
When other reviewers are at hand (a person, or another AI that can watch video), show them the finished film, not the plan: the film itself in halves to one that takes video, sheets of frames with times and sentences to one that takes pictures. Ask for: seconds where a stranger leaves, the ten weakest shots, pauses that are too long and pauses worth keeping, wrong facts, checks this skill does not have.
- FIRST tell each reviewer, in one page: what the channel is for, what a good film of it is, what is fixed and not to be discussed (narration, sources, length of shots), what they may judge, and the story line by line. A reviewer without this judges against a goal of its own. Read the first answer for the goal it assumes; when it is wrong, correct it before using anything it says.
- Their answers are advice, not orders. Write for each one: taken, or refused with the reason. Measure first: "shaky" and "too long" are numbers.
- When two reviewers name the same shot, replace it.
- A fault they find that a check could have found goes through section B like a fault of the owner.

## A2. How to examine, whatever happens

The film is judged as a file, not as a plan and not as a set of stills. Each kind of fault has one way of being seen; the wrong way shows nothing.

| Situation | How it is seen | Not enough |
|---|---|---|
| Frozen, held, jerking picture | movement between ALL pictures of every shot (`STUTTER`, `UNEVEN`, `LIFELESS`) | three stills per shot |
| Repeated view | matching points between all pairs, and the `view` written for each clip (`SAME_VIEW`, `SAME_SPOT`), then all shots on one sheet | file names, my memory |
| Order of time and light | labels, then the sky measured (`TIME_BACK`, `DUSK_BACK`) | the label alone |
| Picture against word | `sync.py` before rendering, the view sheets after | the sentence as a whole |
| Order of places and light | all shots on ONE sheet in film order, sound off, before rendering (`ROUTE`, `HOP`, `LIGHT`) | each shot against its own sentence |
| Whole film as one frame | subject, size, side and height of all shots in a table and on one sheet (`SET_*`, `SAME_ANGLE`, `FRAME`) | one good picture per sentence |
| Colour | source against result, then the finished file | the finished file alone |
| Broken file, wrong or old sound | full decoding, equal lengths, all logs read (`DAMAGED`, `STREAMS`, `LOG_ERROR`) | the word PASS of one step |
| Something new that no line here covers | look at the exact second, measure it, then section B | "it looks fine" |

Rules for the examiner:
1. After ANY change, however small, `check.py` runs again on the new file. A green result belongs to one md5.
2. A repair is a new source of faults: examine the repaired shot and both neighbours first.
3. A fault in one shot is looked for in all shots before anything is rendered.
4. An alarm is a fault until measured otherwise. Excusing one needs a number, never an impression.
5. A message in a log is a fault, also when the step after it says PASS.
6. Never send while one point is open. Say "not yet" and why.
7. Report only what was seen or measured on this file. Say what was not examined.

## B. When the owner or I find a fault

1. Look at the exact seconds in the finished file, frame by frame. Say what is true, also when it is my fault.
2. Ask: which rule would have stopped this in EVERY film? Not: how do I repair this shot?
3. Add the check to `scripts/gate.py` (or `colour.py`), before rendering if it can be known then.
4. Add the real case to `scripts/test_gate.py`. For pictures keep the source and the wrong result in `scripts/samples/`.
5. `python scripts/test_gate.py`: all green, and the new case fails without the new check.
6. Add one line to the ledger (section E). Commit. Push when the owner has agreed to it (see `local/notes.md`).
7. Run `gate.py pre` on the whole film. The same fault is usually in other shots too: fix all of them in one go, render once.
8. A threshold may be changed only if the test cases stay green. Never loosen a check to let one film pass.

If a check can not be written (taste, meaning, sound), add a question to section D.

## C. What the gates check

**Repeats** `REUSED_FRAMES`, `SAME_VIEW` and `SAME_SPOT` one camera position used twice (also day and dusk, also two pieces of one video; never excusable), `NO_VIEW`, `LOOKALIKE`, `SAME_INFO`, `SUBJECT_BACK`, `SAME_VIDEO`, `NO_GAP`, `NO_ORIGIN`, `THREE_ALIKE`, `THREE_DRONE`, `SAME_SIZE`, `MAPS` more than two maps.
**Order and direction** `TIME_BACK`, `DUSK_BACK` the evening gets lighter again between two dusk shots, `PAN_REVERSED`, `ZOOM_REVERSED`, `WHIP`, `BACKWARDS`.
**Frame of the whole film** `NO_SET`, `SET_SPLIT` a subject comes back, `SET_THIN` a subject without different sizes, `SET_ORDER`, `SAME_ANGLE`, `WHOLE` the landmark from outside too often, `FEW_CLOSE`, `MANY_AERIAL`, `FRAME` a quarter of the film lacks a size or a side, `END_HOLD`.
**Road of the film** (`frame.py`) `PARTS` the narration itself goes back or lacks a part, `AIR` a shot of the introduction is not from the air, `DOWN` the way down goes up again, has no medium shot or no move forward, `AWAY` a view from outside after we are in, `THING_BACK` a thing comes back under another name, `NOT_EVENING` daylight labelled as evening (measured), `NIGHT_END` the film does not end on the whole landmark at night.
**Picture fits the words** `PROMISE` the sentence names a thing and no shot shows it, `WRONG_NUMBER` the sentence names a tram, bus, line or gate by its number and the sign in the picture reads another one (write what it reads in `reads`), `WRONG_PLACE`, `PLACE_UNPROVEN`, `SEASON`, `SCENE_BROKEN`, `NO_FACTS`, `OFF_SUBJECT` the landmark of the film is not in the picture, `LINE_SPILLS` a sentence is spoken over the pictures of another one.
**Colour** `TINTED` the correction coloured clouds, greys or shadows, `SKY_LOST` blue sky no longer blue, `CAST` whites are not white, `SKY_COLOUR`, `GAUDY`, `EXPOSURE`, `CLIPPED`, `COLOUR_JUMP` neighbours look like two different days, `NO_GRADE`; on the finished file `COLOUR_DRIFT` and `COLOUR_TAGS`.
**Technique** `LONG` over 4.9 s, `BRIEF` under 4.9 s, `SHORT_SOURCE`, `SOURCE_CUT`, `HDR` the source is HDR and looks grey, `BORDER`, `SPEED`, `SOFT`, `BLURRY`, `SHAKY` the camera trembles, `LOGO` a name, logo or badge on the picture (measured by `mark.py` on the source and on the film, never excusable; a mark outside the crop is allowed, see Footage), `TV`, `NO_RIGHTS`, `NOT_FREE`.
**Pace** `DEAD_AIR` a silence of more than 3.2 s (2.6 s in the first half minute), `SLOW` the pauses of the whole film are too long on average. A longer silence needs a picture worth it: name the sentence and the reason under `rest` in `facts.json` (up to 4.8 s).
**Packaging** `TITLE_LENGTH`, `TITLE_SHOUTS`, `THUMB_WORDS`, `THUMB_REPEATS`, `QUERIES`, `QUERY_MISSED`, `TAGS`, `CHAPTERS`, `CHAPTER_NAME`, `SHORTS`, `SHORT_LINE`, `SHORT_LENGTH`, `SHORT_OPENING`.
**Motion** `STUTTER` copied pictures inside a shot or held ones at its start or end, `SKIPS` pictures left out in a fixed rhythm (repair with `scripts/pace.py`), `UNEVEN` steps of different length, `LIFELESS` so little moves that it looks like a photograph; both before and after rendering, never excusable. Repair a stuttering clip with `scripts/even.py`, replace a lifeless one.
**Calm, clean, one light** (owner, 2026-12-26: "no pieces that shake too much, burnt pictures, not the same colour, suddenly a far view") `SHAKY` measured on the source and again on the finished film; `stab` in the plan is no excuse, `SMEARED` soft and sharp with the shaking, `BURNT` white holes in the source or after the correction, `MOOD_JUMP` neighbours outdoors feel like two lights, `MIXED_LIGHT` warm and cold in one introduction, `JUMP_OUT` going away more than one step at a cut (close, medium, wide, whole landmark from the air). None can be accepted. Look for calm seconds with `steady.py` first; steady moderate shaking with `vidstabdetect` + `vidstabtransform`; throw away the rest.
A still, grainy or very dark clip that fails `UNEVEN` moves only by its grain: every built in-between picture is smoother than the real ones and the picture pulses. Take the grain out first (`hqdn3d=2:2:20:20`), then choose the speed so that every real picture is shown twice (speed = 15 / source rate: .6256 for 23.976).
**Framing** `TOP_CUT` the top of the landmark (spire, statue, tower) runs out of the picture at the top edge: another piece, crop or less zoom. Never excusable.
**Finished file** (`check.py`) `LOG_ERROR`, `STREAMS`, `OTHER_FILM`, `RED`; (`post`) `DAMAGED` the file does not decode cleanly, `LENGTH`, `BLACK`, `STRAY`, `BLENDED`, `FROZEN`, `SOFT_CUT`, `BRIGHT_JUMP`, `NOT_THE_PLAN`, `LOUDNESS`.
**Narration** (`speech.py`) `NOT_HEARD`, `OUT_OF_PLACE`, `UNCLEAR`, `EXTRA_WORDS`, `NAME` the name of the place is heard as another word.

Hard codes can only be fixed. A soft code is a real fault too and is repaired. `accept.json` takes only a mistake of the check itself, `{"false_alarm": what is really in the picture, "proof": the picture}`; a written reason alone blocks. More than 3 in one film (`EXCUSES`): repair the check.

### Colour recipe (`scripts/colour.py`)
- Smallest correction that brings a shot into the family of the film. Natural colour first, style last.
- White balance only from what is white in the source, and only when nothing in the picture is truly grey. Never from the average: yellow stone is not a colour cast.
- Blue sky stays blue, clouds stay white, a sunset stays orange, shadows stay neutral.
- The correction is one LUT per shot inside ffmpeg, forecast on the source before rendering and measured again on the film.
- Values chosen by eye go into `<film dir>/colour.json`, never into the code. After a value by eye run `pre` again: pushing one number usually breaks another.

### Footage
- Before saying "there is no such footage", search inside the videos: `<Python with torch> scripts/find.py <out.jpg> <videos or folders> -- "text" or picture.jpg`. The picture form also proves where a clip was filmed.
- `place` is what the lens shows. `proof` is `landmark:` (two things only that place has), `sign:` or `source:`; write `title` when only the stock title says so. Titles are often wrong.
- Never change facts, rights or labels to get a PASS.
- Cutting rule of the owner: free sources only; a piece taken from a video is exactly 4.9 s, then 4.9 s are skipped, so pieces begin at least 9.8 s apart; on screen every shot runs the whole 4.9 s, not cut short to fit the sentence; a picture that outlasts its sentence is a pause, and the next sentence starts with its own picture (`timing.lay`: `at` puts a word on the cut to the second picture, `tight` keeps a pair of sentences close, all other pauses are spread evenly); two pieces of one video never side by side; no second used twice. Use every usable YouTube clip, fill gaps from other sources. Write the start second in `origin` when a piece is downloaded.
- The cutting rule is an editing rule. It gives no right to a clip and does not protect against a claim, so the licence record and the credits stay. A Creative Commons label is not proof of ownership: record it as unverified and credit the clip.
- A full 4.9 s shows things a short piece hid: look at six moments of every shot over its whole length, the very first and the very last frame included, before rendering (people who look into the camera, a subject that leaves the frame, a pan that starts late). A continuous moment shorter than 4.9 s is slowed down, never joined with the next one; test-render speeds under 0.5 and look for torn edges.
- No logo, name or badge may be seen in the film. Owner 2026-12-28: a beautiful clip with a mark at its edge is used from the inside: take the inner 16:9 part and leave the edge with the mark out. Write the box of every mark into `facts.json` (`logo`), keep the crop clear of it, and look at the first and last picture. Only when the licence allows changes (CC BY, CC0) and the author stands in the credits comment. Never blur, paint over or cover a mark. If the mark sits in the middle or the inner part no longer shows the thing, take another clip. No TV footage, no AI, no stills, no other place shown as this one.
- In-points chosen by eye are stored by hand in one place, so a new automatic run can not lose them.

## D. Questions for the eye (step 6)
1. Sound off: does the chain of pictures alone tell the sentence?
2. Does each shot add something the shots before did not say? A new angle is not new content.
3. Is the action complete (the hammer lands, the wine reaches the glass)? Check frame by frame before writing that it does or does not.
4. Would a person from this city find a wrong place, season or custom?
5. Do sky, stone and skin look the way the eye sees them?
6. Does every cluster go wide, closer, explore, detail, payoff, with a reason for each jump in space? Is there a close-up?
7. Is the title true for someone who has seen the film?
8. Which three shots are the weakest? Replace them before sending, not after the owner finds them.
9. A sentence that runs over two pictures: which words fall on which picture? Run `scripts/sync.py <film dir>` before rendering. A named thing has to be on screen when its word is spoken; if not, move the sentence (`at` in the clock) or swap the two shots.
10. From gold to night: put the sky of every evening shot side by side. Does it only get darker, never lighter again?
11. Does the MOOD of the picture agree with the sentence? No sunny tourists over a disaster. Show the past through a thing that still exists.
12. What should the viewer look at? A stranger must be able to point at it within one second. A named thing that is small or behind something else is not shown.
13. How many shots show the whole landmark from the side? Write the number down. More than one in a chapter needs a reason; use a part of it instead.
14. Does the film stay on a subject for 3-5 shots and use it up, or does it jump away and come back? One chapter = one space.
15. Put the middle pictures of ALL shots on one sheet and name every pair that a viewer would call the same picture. A pair is replaced, not excused.
16. Stills can not show a freeze. Play the finished film, or read the movement between ALL its pictures, also the first and the last five of every shot.
17. Put all drone shots of the collection on one sheet. Do the most beautiful ones stand in the introduction, the best one first?
18. Before writing "this subject is finished before the next one" or any other claim about order: view the finished film in order and check it against the pictures, not against the labels.
19. In every view of the whole landmark: is its top inside the picture from the first to the last frame? A crop or a tilt that cuts the spire off is replaced (film 17 v4: two shots, seen on the sheet before rendering). A statue inside a building is not measured (no sky behind it): look at its head yourself.
20. Read `size` of every shot beside its picture on the sheet. Would a stranger use the same word (close, medium, wide)? Never write a size because a check asks for one: change the crop or the clip.
21. Does anything but the camera move? Some uploaders push or tilt over a still photo; the gate only sees "it moves". People, water, leaves, flags or real depth (near things pass far things) prove a filmed picture.
22. Look at the first AND the last picture of every shot on one sheet: an effect of the uploader (zoom blur, cross-fade, a face fading in) often begins inside the last half second of a clip.
23. BEFORE rendering, look at every boat, vehicle, jacket, bag and building at full size, first and last frame (after rendering: `big_*.jpg`, three moments of every shot): can a name or a brand be read? Take a moment when it can not be read, or another clip.
24. Read `sync.py` beside the plan BEFORE every render: every named thing is on the picture while its word is said, not one shot later. After ANY change of a crop, an in-point or a clip, read the sentence again beside the NEW picture: is the named thing still there, whole, and is the landmark still the brightest and largest building? A neighbour that shines more than the subject is the wrong subject. Then read the list of `scripts/sync.py` line by line: may the words that fall on this picture be heard over it, or does the picture say the opposite?
25. Does the last picture of every shot (`ends_*.jpg`) still show its subject sharp? A handheld clip often swings away in its last half second. The numbers can not tell it from a wanted pan (measured on six films), so look, and begin the piece earlier.
26. In every medium and wide shot cut out of an upright phone clip: is the tip of the landmark (spire, dome, cross) inside the picture? `TOP_CUT` only knows the tops that a sentence names. Read it on the source before choosing the crop, first and last picture.

The gates can not hear. Speech is checked by transcription and loudness by meter; nobody has judged how the voice sounds. Music and background sound need no report: the owner does not mind them.

## E. Ledger of faults (each one is a test case)

| Film | What the owner got | Check |
|---|---|---|
| 2 | Bridge again and again, night back to day | `SUBJECT_BACK`, `TIME_BACK` |
| 8 | Roofs of the wrong bank, market scene left the market | `WRONG_PLACE`, `SCENE_BROKEN` |
| 8 | Last shot played backwards, camera turning round at cuts | `BACKWARDS`, `PAN_REVERSED`, `ZOOM_REVERSED` |
| 8 | Hidden cut inside a stock clip | `SOURCE_CUT` |
| 9 | Same hillside twice, Christmas lights in June, camera jerk | `LOOKALIKE`, `SEASON`, `WHIP` |
| 9 | Clouds pink and cyan, sky cream, sunset purple, blue sky lost: 21 of 66 shots | `TINTED`, `SKY_LOST`, `CAST` |
| 9 | File did not state its colour standard | `COLOUR_TAGS` |
| 9 | Leeks named, never shown | `PROMISE` |
| 9 | One soft shot among sharp ones | `BLURRY` |
| 9 | Too many faults excused in the report instead of fixed | `EXCUSES` |
| 10 | Saturation pushed by hand to please one check turned a hazy sky pink (caught before delivery) | `TINTED` |
| 11 | Silences of 3 to 5 s over plain pictures: the film dragged. Both outside reviewers saw it | `DEAD_AIR`, `SLOW` |
| 11 | Hand-held shots that tremble, up to .47 % of the width | `SHAKY` |
| 11 | One picture per sentence, always: even three-word sentences got their own picture, it felt like slides | `timing.flow`: a sentence may run over two shots, a shot may hold two sentences |
| 11 | Told but never shown: where Ceuta is, how far the grapes are from the barrels | two maps; `MAPS` keeps it at two |
| 10 | Second gate crashed halfway and I reported it as passed (not delivered) | end-to-end test of `post`; read the last line `POST: PASS`, not the exit code of a wrapper |
| 10 | Sunlit roofs taken for white on the finished film: false alarm | whites are judged where the source shows them; `COLOUR_DRIFT` ties the film to that forecast |
| 10 | A film could be delivered without the narration check | `speech.py`, required by `deliver` |
| 10 | Speech check stopped a correct line: first word stretched into the pause | measured at the end of the first and the start of the last word; before believing an alarm about sound, compare with the recorded line itself |
| 11 | Correct lines reported at the wrong time or as not heard, because long pauses follow every sentence (not delivered) | `speech.py` hears a reported line a second time: the recording `04_EDIT/voice/<id>.wav` must lie at its place in the film with beginning, middle and end, and a line that was not heard is transcribed alone |
| 11 | Sunlit vines cut straight into a dark cellar; found only after a full render (not delivered) | `BRIGHT_JUMP` is now forecast in gate 1 |
| 11 | A stranger at the edge in the first half second of two shots; my preview sheet began later than the shot (not delivered) | previews must hold the very first and the very last frame of a shot; on the finished film look at the first frame after every cut |
| 11 | I took a soft shot for a false alarm of `BLURRY` and wanted to change the measure; on films 9 to 11 the new measure called the same shot even softer | measure on older films before changing a check; replace the shot |
| 12 | An outside reviewer asked for engravings, archive film and an ending the channel does not make: it had never been told the goal. The owner saw it first | section "Outside eyes": the goal goes first |
| 12 | A lantern in a black sky was reported as a shaking camera (not delivered) | `SHAKY` measures only when the points are spread over the picture |
| 12 | A clip was made again under the same name and the gate kept the old measurement (not delivered) | the measurement belongs to name, time and file size |
| 12 | A map was colour-corrected like a photograph (not delivered) | `map: true` keeps its colours |
| 12 | Camera turned left, then right at a cut; gate 1 had called the second shot still, only the finished film showed it (not delivered) | the forecast of a held shot follows the camera's real path: it still moves at both ends |
| 12 | One film about a whole city: the owner felt "four places in one video" | one film = one landmark; `landmark` in `facts.json`, `OFF_SUBJECT` blocks every shot without it |
| bridge | Two clips carried a thin black edge of the filmmaker's own (not delivered) | `BORDER` |
| bridge | "The upper deck" was said while the lower deck was still in the picture; no gate can see this (not delivered) | question 9 in section D; fix with `at` in `timing.flow` |
| 10 | Two pairs of pieces lay only 3 s apart in the source video | `NO_GAP`, `NO_ORIGIN` |
| 13 | Re-ordered fact list: "simple, no depth" (stopped before recording) | step 0: one story, wording approved before any footage |
| 13 | An unsourced sentence about the dead slipped in while an opening was made stronger (caught before the owner saw it) | after every rewrite compare each new sentence with the fact list |
| 13 | Title that a word counter scored highest promised deaths on the wrong bridge (not used) | question 7; scores are hints |
| 14 | Four downloaded pieces had cuts of their own inside; a sheet of three frames per clip hid them (not delivered) | `SOURCE_CUT`; run a scene-change scan over a new piece before choosing its in-point |
| 14 | Dusk shots in the wrong order: orange sky after dark blue, all labelled `dusk`, so `TIME_BACK` was silent (not delivered) | question 10 |
| 14 | A 3 s piece slowed to half speed froze for 7 frames because its source repeats frames (not delivered) | `FROZEN` in gate 2; do not slow a source that repeats frames below .6 |
| 14 | Delivered with every shot marked ok: people dining under parasols over the 1809 disaster, stone pillars too small to notice, about a dozen side views of the whole arch, a jump from lower deck to upper deck and back (found when viewing again) | questions 11-14 |
| 15 | The bus was named over a picture of walkers and the close train came before "it rolls by" (seen before rendering) | `sync.py`, question 9 |
| 15 | Orange sky after dark blue again, one shot apart (seen after the first render, not delivered) | `DUSK_BACK` replaces the eye of question 10 |
| 15 | Delivered with six pairs from one camera position (tracks 28-32, front arch 2-4, deck and river bend by day and dusk 29-41, cable car 25-27, quay houses 7-16, hillside roofs). The limit of 45 matching points let 23-38 pass, and the one pair that was reported I excused | `SAME_VIEW` from 20 points and hard, `SAME_SPOT` from the `view` written for every clip |
| 15 | Jump cut inside one scene, sky and deck alike on both sides (found before rendering) | `SOURCE_CUT` second case |
| 15 | Delivered with pictures that stand still: four shots with 4 to 36 % copied pictures (the uploader had turned 12 real pictures a second into 30) and one tripod shot like a photograph. I had only looked at stills | `STUTTER`, `LIFELESS`, `even.py`, question 16 |
| 15 | After that repair two shots still began with four held pictures; the check needed movement on both sides (found by measuring every picture, not delivered) | `repeated` also reads the ends of a shot |
| 15 | One finished shot had broken data in the file; the message went by in a log while every gate said PASS (not delivered) | `DAMAGED`; never ignore a decoder message |
| 15 | The sound step died with "Access is denied", the film was joined with the old sound, all gates were green (not delivered) | `check.py` reads every log; `colour.py` survives two processes making one table |
| 15 | Again and again a check done by hand was forgotten once | `check.py`: one command, required by `deliver`; section A2 |
| 15 | First picture of six shots shown twice (in-point just after a source picture) and uneven steps at speeds like .65 or .98 (not delivered) | `STUTTER` also for one held picture at an end. In the renderer: in-points sit just before a source picture; build steps in between unless speed x source rate / 30 is a whole number |
| 15 | Name and country spoken only at 14-20 s, every film opened differently; the owner wants one 15 s form for all films | `opening.py`, `OPENING` |
| 16 | Drone clips ticked: stock files saved as 25 pictures a second out of 30 or 60 by leaving some out. One clip stopped at `UNEVEN` after rendering, eight more were just under its limit (found by measuring every step, not delivered) | `SKIPS` before rendering, `pace.py` |
| 16 | "The Mont" was spoken so that it sounded like "the moat"; 98 % of the words were heard and the check passed (found by reading the transcription, not delivered) | `NAME` in `speech.py` |
| 16 | Delivered in disorder: bridge, far meadow, roofs, spire, far away again, gate; gold, blue and grey light by turns. `scenes` in `facts.json` was an empty list, so the order check had nothing to check and said PASS | `ROUTE`, `HOP`, `LIGHT`; an empty declaration is now a fault (`NO_ROUTE`) |
| 16 | The helper that runs gate 1 printed the old log with PASS when the gate itself had crashed (seen at once, not delivered) | delete the old log before every run |
| 17 | Delivered as one related picture per sentence, although every sentence fitted: no wide, medium, close of one subject, the whole rock in 20 of 51 shots, the picture ended 1.2 s after the last word; `director-brain` had not been used | `coverage` in `gate.py` (`NO_SET` to `END_HOLD`); step 1d |
| 17 | The helper ran the gate on the old plan after the step before it had failed (seen at once, not delivered) | `set -o pipefail` in every helper |
| 17 | The same shop sign by day and again by night; seen on the sheet of all shots, no gate saw it (not delivered) | question 15 in section D |
| 17 | `DUSK_BACK` measured the uncorrected source, not what the viewer gets | it measures the corrected picture |
| 17 v3 | Delivered as "in order" with every order check green: the bridge in shots 4, 5, 10 and 43 (called "the low ground" in two of them), up to the spire and back down to the bridge. My labels were compared with my labels | `THING_BACK` uses the group of the story file; the part of a shot comes from its sentence; question 18 |
| 17 v3 | The approved narration itself went bridge, horizon, spire, bridge | `PARTS`, `frame.py` before the owner reads a narration |
| 17 v3 | Second shot from the ground, although `director-brain` had reported it; I kept it as "approved form" | `AIR`, `OPENING` for all three shots |
| 17 v3 | Three shots in plain daylight labelled sunset | `NOT_EVENING` measures the corrected picture |
| 17 v3 | Ended in morning light; the owner wants the whole landmark at night | `NIGHT_END` |
| 17 v4 | An all-drone introduction followed by the way down raised `THREE_DRONE` although the frame asks for exactly that | `three_drone` counts after the introduction only |
| 17 v4 | A night flight ticked: 30 pictures a second saved as 24, a rhythm the tool did not know; `UNEVEN` stopped the finished film (not delivered) | `pace.py` finds and repairs `30 to 24`, `SKIPS` reports it before rendering |
| 17 v4 | Spire without its statue at the top edge in six shots, two of them while the narration names the statue. All gates were green and two of the six carried no label (seen on the last sheets, not delivered) | `TOP_CUT`: measured in nine pictures of every shot, with the zoom of the renderer, before and after rendering; needs no label against plain sky; question 19 |
| 17 v4 | Helicopter clips by hand: no copies and no rhythm, yet `SKIPS` and `STUTTER` were red (caught before delivery) | steady the clip first (`vidstabdetect` + `vidstabtransform`), then `pace.py ... move`; `even.py` and the rhythm mode are the wrong tools for a hand-held clip |
| 17 v4 | Delivered: eight shaking walks passed because `stab` was written in the plan | `SHAKY` looks at the source and at the finished film, with or without `stab` |
| 17 v4 | Delivered: white skies without any drawing (5 to 17 % of the picture) | `BURNT`, `roof` in `colour.py` |
| 17 v4 | Delivered: warm, cold and grey shots side by side; `COLOUR_JUMP` only compares whites and blue skies | `MOOD_JUMP`, `MIXED_LIGHT` |
| 17 v4 | Delivered: from a close shot straight to a far one, again and again | `JUMP_OUT` |
| 17 v5 | The shake measure gave 0.00 for every clip slower than .39: the window was longer than the clip (caught before rendering) | pictures per second of the FILM, `sway` refuses too few pictures |
| 17 v5 | Gate 1 was green, but on the sheet a whole island from the air was called "medium" and a wide arcade "close": the label had been written to please `JUMP_OUT` and `FEW_CLOSE` (caught before rendering) | question 20 in section D |
| 18 | 57 pairs of one landmark called look-alike, a day wall and a night wall too, so the real repeats were lost in the list (caught before rendering) | `LOOKALIKE` also needs the same build of the picture (`layout`, from .5); measured on films 9 and 15, real repeats there reach .54 and more |
| 18 | False alarm on the finished film: a tripod shot at night "shook" by 6.5 % while it faded to black (not delivered) | `lit`: shaking is measured without the fade |
| 18 | Five walking shots passed gate 1 with the stabiliser and still shook on the finished film, .22 to .32 (not delivered) | before rendering, measure the stabilised shot itself on small pictures; slowing a walk to .7-.8 calms it more than a stronger stabiliser |
| 18 v1 | Delivered: shot 2 flew in for 3 s and then ran backwards; the uploader had played his clip forward and then in reverse. The gate compared directions only ACROSS cuts, never inside a shot; I had seen three stills and called it fine. A second shot swung down and up again | `TURNS_BACK` before and after rendering (`rewind.py`), hard |
| 18 v1 | The fixed opening was checked only in the plan and left room for other times | `OPENING` with exact sentence, times and shots, and `opening.seen` on the finished film |
| 18 v2 | Delivered: ugly drone in the introduction. Shot 2 was a 62 % cut-out of a flight, grey and soft like a satellite map; two more were 60 and 62 % cut-outs with the same view of the ring. While repairing the reversed shot I only asked for "moves forward", not for "beautiful" | `CUT_AIR` (at least 85 % of the source picture), `DULL_AIR` (colourfulness from 18); a replacement in the introduction is chosen on ONE sheet with all drone flights, question 17 |
| 18 v3 | `wb` in `colour.json` read in the wrong order: a picture meant to become warmer went green (seen on the sheet, not delivered) | `wb` is red, green, blue: warmer = first number up, last number down; look at the corrected first, middle and last picture of the whole introduction on one sheet before rendering |
| 18 v3 | Gate 1 green, gate 2 red for the same two roads: a pale blue comes out up to 9 degrees greener on the finished film (not delivered). My first explanation was wrong, the measurement of 16 shots showed it | `near_cyan`: gate 1 keeps 9 degrees (pale) or 3 degrees (strong) from the limit; measure before believing an explanation |
| 19 | A YouTube clip looked like a camera move but was one photo pushed by software; another shot ended in the uploader's zoom blur (both seen on the sheet, not delivered) | questions 21 and 22 in section D |
| 19 | Fixing one block made another: 68, 42, 22, 21, 13, 6, 4, 0. Neighbours were changed one by one (caught before rendering) | before changing a shot write down its two neighbours: video, size, direction, subject; change the group in one go |
| 19 | Gate 1 green, gate 2 red for shake (2 shots), turning back (2) and sharpness (2): slow walks and hand-held tilts measured on the source look calmer than on the film (not delivered) | `scripts/onshot.py` measures one shot as the renderer shows it; slower speed cured three, a wider crop one, a stronger stabiliser none |
| 19 | Two pictures of the same side wall and dome, by day and at the end by night, first excused in `accept.json`; the third excuse was then needed elsewhere (not delivered) | an excuse is a loan: before writing one, try another framing of the same clip. Cropped to the wall alone, shot 12 fitted its sentence better and the dome was kept for the end |
| 19 | The first half second of a shot showed two pictures over each other: the uploader's own dissolve. Both gates and every number were green; seen on `view_1.jpg` (not delivered) | `BLENDED` in both gates (`scripts/blend.py`): a camera move can be undone, a dissolve can not |
| 20 | Gate 1 blocked a steadied shot for a sway of the hand that is gone in the rendered picture, while `onshot.py` found it clean (nothing delivered) | `TURNS_BACK` before rendering follows the movement the stabiliser leaves (`rewind.held`); long swings still block, and gate 2 measures the film itself |
| 20 | First plan: eight flights over the bridge, six of them built the same way (river, bridge, skyline); three tries by hand to replace them (caught before rendering) | test candidates against each other BEFORE they enter the plan: `scripts/alike.py` asks the gate's own likeness measure |
| 20 | `UNEVEN` on two calm shots: in one only the grain changed (false alarm), in the other the camera stood still and the BOAT jumped twice as far in one step of five. I first took both for grain; following the boat itself showed the truth (caught before delivery) | `moving` in `gate.py`: no jerk is reported where nothing moves; `pace.py ... x,y,w,h` reads the rhythm at the boat |
| 20 | `onshot.py` with another `src=` measured the old clip all the time: three different repairs gave the same .33 (seen because equal numbers from different clips are impossible, not delivered) | the clip table is set too; equal results for different input = look at the picture first |
| 20 | A hand-held close shot swung too far for the stabiliser | `poly.py`: puts the camera on a smooth path and can make the swing smaller; `level` takes back the brightness a phone changes by itself (`BLENDED` had stopped the finished film for that) |
| 21 | Changing crops to satisfy the numbers of gate 1 broke the meaning three times: the row of supports named in the sentence was gone, a head was cut off, the Blue Mosque shone brighter than Hagia Sophia. The gate was green each time (seen on the sheet before rendering) | question 23: the sentence is read again beside every changed picture |
| 21 | Gate 2 stopped the first render for seven shots: two hand-held shots jerked, two began with a held picture (one because a webm was cut in the middle), three were soft because a 1080 clip had been cropped to 70-80 % (not delivered) | `onshot.py` prints copies and jerks too, with the numbers of gate 2: run it on EVERY shot with a crop below .9 of a 1080 clip, a webm or a hand-held clip before the first render. A webm is turned into mp4 first |
| 21 | "This was a church" was heard over hundreds of people in Muslim prayer: the picture belonged to the next sentence. Both gates were green, found by reading `sync.py` beside the finished sheets (not delivered) | question 23, second half: do it BEFORE the first render |
| 21 | `onshot.py` printed "shake 0.21" and I rendered the whole film, because the number stood there without a verdict (not delivered) | `onshot.py` says `ok` or `BAD <fault>` itself and ends with an error; it is run on ALL shots before every full render |
| Tower Bridge | Published with a pilot's name across the sky in the very FIRST shot and a walker's badge in shot 14. I had seen both, written a reason in `accept.json` and not told the owner | `LOGO` is hard now; `mark.py` finds marks by itself, so it no longer depends on my label. `why_not` lets the inner part of such a clip through |
| Golden Gate | Crops taller than a very wide source stopped gate 1 with a Python error that named no shot (before rendering) | `crop_fits`: names every such shot and the largest width that fits |
| Porto new | My narration said 1475; the event was in 1474, 1475 is the year of the king's letter. The first outline of the new frame also had a royal order to repair the house (no source) and a siege shared to the end (he left earlier). Found by reading the research itself (nothing built) | `CONTENT`: every claim carries status and source, a disputed one is spoken as somebody's word |
| Porto new | The approved opening says "in the north of Portugal"; the check of the fixed opening only knew "in northern Portugal" and refused words the owner had approved (before rendering) | `opening.py` accepts both forms; the country is still required |
| Porto new | False alarm: a statue standing whole in its niche inside a church was reported as cut off; the narrow thing at the edge was a carved band of the wall (before rendering) | `TOP_CUT` by the label "statue" or "spire" only outside; `whole` and plain sky are still measured everywhere; question 19 for inside |
| Porto new | The owner wants name and country larger, in the middle at the bottom, for the whole opening of 15 s; the old title was small, at the left, 4 s | new locked form in `opening.py`; `seen` reads the title at nine times across the three shots and after both cuts |
| Porto new | The film told the story of a whole city; the owner asked "city or landmark?" and ordered one specific landmark for every later film | `CONTENT` needs `subject` with name, kind and town; a city is refused |
| Golden Gate, Porto new | Handed over with 3 and 2 known faults, each with a written reason. Owner: "when there is a fault, repair it yourself, then hand over the film" | a reason in `accept.json` no longer counts, only a false alarm proven by a picture |
| Statue of Liberty | Four shots of films from 1898 to 1906 in the plan; owner: "take the old film part out" | `OLD_FILM`; content.md: sentences that pictures of today can carry |
| Statue of Liberty | Checks that were wrong, found before rendering: the approved "in the United States" refused, paving from above judged as a sky, green copper judged as a white wall | `opening.py` long(), facts `down` and `no_white` |
| Havana Capitol | The narration was nearly all history (theft of 1946, builders of 1929); owner: the place today is the subject, history only a tool (nothing built) | `CONTENT`: `when` and `explains` for every line, at most a third history, people of today, three angles, one question |
| Statue of Liberty | A brand on a jacket and the names of two ferries, seen by eye only after three renders | question 23, to be answered before rendering |
| Havana Capitol | The owner approved the narration; only then I found that no free film shows the Capitol lit at night and only one free drone film shows its dome. `frame.md` already ordered this check before the text, nothing enforced it (nothing built) | `CONTENT` needs `ends`: two drone films and one lit night view, each with address, second, licence and what is seen |
| Parthenon | `SAME_VIEW` called different buildings a repeat: 64 matching points of fluted columns fell on one single spot (found before rendering) | points count only when they lie on at least 8 different spots in both pictures |
| Parthenon | Deep blue skies washed out to slate grey and honey stone to white in 3 shots, because I turned the colour down to please the neighbour check (seen while viewing, not delivered) | `SKY_LOST` also for dark skies; first lower the frame or use natural values, not less colour |
| Niagara | Three whole exports to learn that 8, then 3 shots shook, jerked or were too dark: `onshot.py` on ALL shots was already the rule, but it had to be started by hand and I forgot it. My own replacement for it measured the old clip for every candidate, the trap of film 20 again (seen on its picture, not delivered) | `pieces.py`, called by the render script itself, not by memory: 50 shots in 38 s, then only the new ones. A tool for a job is looked up in `scripts/` before a new one is written |
| Niagara | Sun glitter and mist with a faint pink that every number accepted (seen on the sheet at full size, not delivered) | question for the eye: is white water, mist and glitter white at full size, not only on the small sheet? A camera clips glitter to pink by itself: take red out until it is white |
| Brooklyn Bridge | A YouTube night walk came down as HDR: grey towers, no real colours (seen on the first sheet, not delivered) | `HDR`: refused before rendering, take the SDR format of the same video (`yt-dlp -F`, 271 = 1440p SDR) |
| Brooklyn Bridge | A shot ended just as the uploader's own dissolve began: the last frames were a faint double picture. Both gates were green, seen on `ends_2.jpg` (not delivered) | `BLENDED` now reads 6 source frames past the end of every shot (`blend.with_next`), so a dissolve that is only beginning is seen before rendering |
| Brooklyn Bridge | Two sentences and their pictures were one shot apart ("black specks" over pink stone): read with `sync.py` before rendering, not after (not delivered) | question 24 |
| Brooklyn Bridge | A red sticker and lettering on the roof of a van in the close shot of the steel: all gates green, not seen on the small sheets, found by enlarging (not delivered) | `ends.py` writes `big_*.jpg`, three large pictures of every shot, and `check.py` asks for them. Measured: a text reader does not find such upside-down, half covered letters, so the eye must. First use found five more at once: a car name on a grille, two caps with a team logo, a taxi with an advert, a red neon sign, a double edge of a stone |
| Hungarian Parliament | The sentence says "the number two tram", the tram in the picture carried the sign 23: my own notes called it tram 2 and every gate was green (seen on the rendered piece, not delivered) | `WRONG_NUMBER` |
| Hungarian Parliament | The shot of the "no filming" sign ended in a smeared swing of the camera; every gate was green (seen on the view sheet, not delivered) | question 25 |
| Hungarian Parliament | Two crops of upright clips cut the tip of the dome off, and a small maker name showed on a rucksack (seen on `big_*.jpg`, not delivered) | questions 23 and 26 |
| Charles Bridge | The approved text itself leaves the bridge ("here he is a few streets away"), and `OFF_SUBJECT` had no word for that | `elsewhere` in `facts.json`: the exact words of the narration, only the lines told there, at most a fifth of the film |
| Charles Bridge | Walks over one bridge at night all look alike: 41 faults at the first gate (not rendered) | question before the plan: which light tells which chapter? Tell the lamps by day, then at dusk, then at night |
| Burj Khalifa | A cannon fired in one unbroken shot was taken for a hidden cut and for a smeared picture: the one shot the story needs was refused (found before rendering) | `struck`: a flash after which the drawing stands in its old place is no cut; sharpness is compared before and after it |
| Burj Khalifa | Racing clouds above a spire that is completely in the picture were read as a cut tip, in two of nine pictures (found before rendering) | `TOP_CUT`: for a standing camera the nine pictures are first laid over each other, clouds vanish, the building stays |
