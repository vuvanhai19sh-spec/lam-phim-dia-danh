# Visual sequencing and anti-repetition (owner, 2026-12-23) - production standard

Goal: every cut changes how the viewer sees the place, not only the subject. A film, not a slideshow.

1. **Shot size:** wide > medium > close-up > detail > wide. A deliberate guide, not a formula.
2. **Angles rotate:** aerial high, aerial low, eye level, low angle, high angle, top-down, front, side, diagonal, foreground framing. Never only drone from above.
3. **Movement rotates:** forward, pull-back, tracking, pan, tilt, orbit, static, vertical. A well-composed static shot is welcome.
4. **Repetition limits (error detectors, not a formula):**
   - at most 2 neighbours with the same angle + height + direction;
   - the same kind of picture not 3 times within 5 shots;
   - no run of aerials at one height and heading, of centred subjects, of similar horizons, or of moves in one direction.
5. **Six attributes for every clip, judged from the picture, never from the title:** shot size, camera height, camera angle, camera direction, camera movement, composition. Not certain = Unknown.
6. **Audit before the storyboard is final:** table of all shots with a similarity warning; compare thumbnails or key frames; clips with different IDs can still be the same picture.
7. **Repair:** another angle, a new order, a useful medium/close/detail shot, or more sources. A beautiful clip goes if it makes the chain monotonous.
8. **Storyboard fields:** scene, time, length, footage ID, size, height, angle, direction, movement, composition, description, narration, transition purpose, warning.
9. **Before the rough cut:** all four sizes present? drone heights varied? diagonal high shots limited? direction varied? 4-5 look-alikes in a row? moves closer and opens out again?

Tool: `engine/sequence_audit.py`.
