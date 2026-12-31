# Director Brain

Code: `director/` of this skill (run commands there). You do the thinking; the code refuses skipped steps and weak work.
Reply to the owner in short Vietnamese. If the script, place or channel is unclear, ask before starting.

## Frame of every landmark film (profile `destination`)
Read `qc/references/frame.md` before step 1. Road: introduction all drone, best pictures first; down to medium and push in; outside to inside; last sentence, whole landmark at night. `part` in `script.json` is one of air, down, enter, through, inside, out, night, and `python "D:\claude mới\.claude\skills\film-qc\scripts\frame.py" <script.json>` must say PASS before the owner reads the narration. An ERROR about the opening is never kept.

## Order (locked, never skip)
1. **Script** -> `script.json`: lines with id, text, translation, part.
2. **Scene thinking** -> `thinking.json`, one entry per line. No footage search yet. Ask for every line:
   - Who or what is this about, doing what, where, when? Not stated: write `UNKNOWN`.
   - What should the viewer understand or feel? Do not repeat the sentence.
   - What must be seen for that (`must_see`)? What is the tempting wrong picture (`avoid`)?
   - Does the line name a small thing? Then `names_detail: true`: it needs a close picture.
   `python -m brain <folder> thinking --profile destination|documentary`
3. **Shot design** -> `design.json`. For every `must_see`: shot type (wide, medium, close, timelapse), side of the subject (front, back, left, right, top, low), height, movement, coverage (context, subject, detail, human/action), purpose, and why this shot follows the one before.
   - Order: far to near, top to bottom, outside to inside, before to after. Reverse only on purpose.
   - Neighbours of one subject differ in angle or action. A different subject filmed with the same camera is still a repeat.
   - Not every subject needs all six sides or all four coverages; choose what makes the story clear.
   `python -m brain <folder> design`, then `python -m brain.report <folder>` and show the owner the list. Wait for approval unless the owner asked for the video in one go.
4. **Footage**: search for the designed shot, not for the keyword. Look at frames of every clip; labels from the local model were right only 24 % (angle) to 50 % (size) of the time. Record source, owner, licence evidence, place evidence, watermark. No evidence means HOLD. Missing footage: report it, never swap in an unrelated or wrong-place picture. Suggest labelled 3D only in the documentary profile.
5. **Sequence** -> `sequence.json` (chosen clips in order, seconds, rights, labels). `python -m brain <folder> sequence`. Fix every ERROR. Answer each WARN: fix it or say why it stays.
6. **Rough cut and QA**: use `qc/CHECKS.md`: facts, gate before rendering, gate on the finished file, viewing, delivery. A fault reported by the owner is first turned into a check in that skill, then the film is fixed. Nothing is sent to the owner without `gate.py deliver`.

Durations and volumes in `profiles/*.json` are the owner's reference points, not laws. A real reason may break a WARN; write it in `repeat_reason` or in the report.

## Learn from published films
Read `references/library/DIRECTOR_LESSONS.md` before steps 1-3: one chapter = one space, 3-5 shots that use up one subject, the full landmark is rationed, the past is shown through a thing that still exists, and every narration paragraph goes thing you see > fact > why it matters.

## Never
- Search footage before step 3 passes. Choose a picture only because it is beautiful.
- Remove or hide a watermark, or treat short cuts as a way around Content ID.
- Change labels, rights or the profile just to get a PASS.
- Present a reconstruction as real footage. Upload anything.

Finished example: `examples/porto`.
