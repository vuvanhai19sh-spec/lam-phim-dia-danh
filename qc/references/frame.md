# The frame of every landmark film

One landmark, one road: from the sky, down, in, to the heart, and out into the night. This page joins the shape the owner gave on 2026-12-26, the owner's plan GIAO AN RAW and every earlier correction. Read it before writing a narration. The newest word of the owner wins over older rules.

## 1. The road

| Part (`part`) | Pictures | Words | Checked by |
|---|---|---|---|
| `air` introduction | Drone only, from the first to the last shot of the part. The most beautiful drone pictures of the whole collection stand here, the best one first. No ground, no close-up, no daily life. | First 14.7 s have one form: name + region + country with the title, the surprising thing, the question. The part may go on after that, still from the air. | `OPENING`, `AIR` |
| `down` | The camera comes down: low drone or high viewpoint, then medium, then the ground. It pushes slowly towards the landmark. It never goes up again. | The way there, what a visitor sees first. | `DOWN` |
| `enter` | Gate, door, edge, first steps. | What changes when you are in. | `AWAY`, `THING_BACK` |
| `through` (optional) | Street, stairs, levels: each place further in than the last one. | What it is like to walk here. | same |
| `inside` | The heart of the landmark, its best detail and secret. | The strongest facts, the turn of the story. | same |
| `out` (optional) | Looking out from it; the light turns to evening. A place from the way in may be seen once more when the story answers its question there. | The answer. | `NOT_EVENING` |
| `night` | Light fades, lamps come on, then the WHOLE landmark, wide, at night. It stays 5 to 10 s after the last word. | The last sentence looks back to the question. | `NIGHT_END`, `END_HOLD` |

For a landmark without rooms (bridge, square, rock) `inside` is the middle of it: on the bridge, on the summit. If a film can not have this road, stop and ask the owner.

## 2. Order of work

1. **Narration in this order.** `03_STORY/script.json`: every line has `part` and `place` (the one physical place it speaks of; the same place always has the same name). `python scripts/frame.py <script.json>` must say `FRAME: PASS` BEFORE the owner reads it. A narration that jumps forces jumping pictures. Approved words are never changed without asking.
2. **Footage check for the two ends before the narration is shown**: enough beautiful drone shots for all of `air`, and a wide night view for the last shot, free to use. Missing: tell the owner then, not after the edit.
3. `director-brain`: scene thinking and shot design, with the same `part` words. An error it reports about the opening is a fault, never "kept because approved".
4. Choose clips: part first, light second, beauty third. In `air` beauty comes first.
5. All shots on ONE sheet in film order, sound off. Write down what the lens shows, then compare it with the labels.
6. Gate 1, render once, `check.py`, view, `deliver`.

## 3. Inside every part

- One subject at a time: wide, medium, close (or the reverse), then the next. Never leave it and come back. One physical thing has one name in the whole film.
- Neighbours differ in size, side or height. All six sides of a subject are possible: front, back, left, right, top, low. Pictures of details and people, not only of the whole.
- Every shot has a job and adds something new. A chain of pictures tells the idea; never one picture for one keyword.
- One light per part. Time runs one way: day, sunset, dusk, night. Evening is measured on the picture.
- A named thing is on screen when its word is spoken. Mood of picture and sentence agree.

## 4. What the owner has corrected before, and what holds it now

| Correction | Held by |
|---|---|
| One film = one landmark, never a whole city | `OFF_SUBJECT` |
| Story first, deep and simple, for a first-time visitor; approved words stay word for word | step 0, `speech.py` |
| No comparison with the past as the spine; the film faces the landmark itself | reading before approval |
| Same 15 s opening in every film | `opening.py`, `OPENING` |
| Introduction from the air only | `AIR` |
| Ugly drone pictures in the introduction: cut-outs, grey, soft | `CUT_AIR`, `DULL_AIR` |
| Disorder: here, there, back again | `PARTS`, `THING_BACK`, `ROUTE`, `HOP`, `SET_SPLIT` |
| The whole film follows the frame, not each sentence | `SET_*`, `FRAME`, `SAME_ANGLE` |
| Night back to day, sunset twice, daylight called evening | `TIME_BACK`, `DUSK_BACK`, `LIGHT`, `NOT_EVENING` |
| Repeated pictures, also the same spot at another hour; a look-alike is replaced, never excused | `SAME_VIEW`, `SAME_SPOT`, `LOOKALIKE`, `SAME_INFO` |
| Frozen or jerking pictures | `STUTTER`, `SKIPS`, `UNEVEN`, `LIFELESS`, `FROZEN` |
| Every shot 4.9 s; take one piece, skip one; pieces of one video never side by side | `LONG`, `BRIEF`, `NO_GAP`, `SAME_VIDEO` |
| Moderate pace with room for beautiful views; no dead air | `DEAD_AIR`, `SLOW` |
| Free sources only; no TV, AI, stills or wrong place; no logo or name seen in the film: the inner part of the clip is taken, the author is credited, nothing is painted over | `NOT_FREE`, `NO_RIGHTS`, `TV`, `WRONG_PLACE`, `LOGO` |
| Never swap or drop approved content because footage is missing: say so and ask | `PROMISE`, step 2 above |
| Natural colours, a film of one family | `TINTED`, `SKY_LOST`, `CAST`, `COLOUR_JUMP` |
| No shaking pieces, no burnt pictures | `SHAKY`, `SMEARED`, `BURNT` |
| Neighbouring shots belong to one light, the introduction is one light | `MOOD_JUMP`, `MIXED_LIGHT` |
| Never suddenly a far shot: go away one step at a time | `JUMP_OUT`; question 20 for honest sizes |
| A fault goes into the skill first, then the film is repaired | section B of SKILL.md |
| Reports: no music, no source percentages; what is weak is said plainly | reply to the owner |

Taste has no gate: whether the drone pictures are really the most beautiful ones is question 17 in SKILL.md, and in the end the owner's eye.
