---
name: lam-phim-dia-danh
description: The one skill for landmark films - everything from the choice of the landmark to the published video - narration, scene thinking, free footage, voice, edit, quality checks, thumbnail, subtitles, YouTube texts, upload, comment, growth. Use it when the user asks for a new film about a place or landmark, wants to continue, check or repair a film, reports a fault in a film, or says "làm phim địa danh", "làm video", "làm video mới", "làm tiếp phim", "dựng phim", "sửa video", "kiểm tra phim", "QC", "lỗi", "lặp", "sai màu", "viết lời dẫn", "nghĩ cảnh", "chọn cảnh", "shot list", "giáo án raw", "đăng phim", "hẹn giờ đăng", "nâng cấp skill".
---

# Landmark film, from idea to published video

This is the only skill for these films. It replaces `film-qc` (now `qc/`) and `director-brain` (now `director/` and `references/shots.md`). Talk to the owner in short, simple Vietnamese. Narration, titles and descriptions of the film are in English.

| Folder | Content | Read it |
|---|---|---|
| `qc/` | the quality gate: `CHECKS.md` (all checks and the ledger of faults), `references/frame.md` (picture order), `references/content.md` (story), `references/files.md` (file formats), `scripts/` | before every film |
| `references/road.md` | commands step by step | always beside you |
| `references/shots.md`, `director/` | how a director thinks about a scene, and the program that refuses skipped steps | before the search for footage |
| `references/footage.md`, `voice.md`, `upload.md` | sources and tools, the voice, publication and comment | at that step |
| `private/` | only on the owner's computer, never in the public repository: `films.md` (every film so far, good and wrong clips), `owner_rules.md` (every decision with its reason), `channel.md` (posting habits, growth numbers) | if it exists: before a new landmark, when a rule is unclear, when posting |
| `references/briefs/` | the owner's original briefs, word for word; `README.md` there says which part is in force and what replaced the rest | when a rule is unclear |
| `references/lessons.md`, `references/library/` | lessons, style guide, editing and sound rules, studies of other channels | when the story or the rhythm is weak |
| `youtube/` | guides for titles, chapters, comments, retention, ideas (`<name>/GUIDE.md`; scores are hints, not proof; `yt-edit` is not for these films) | for texts and growth |
| `scripts/` | `new_film.py` makes a film folder, `lib/` search, download and edit modules | |
| `example_film/` | all scripts and data of one finished film (Charles Bridge), without footage | |

First use on a computer: read `README.md`, copy `config.example.json` to `config.json`, then run `python qc/scripts/test_gate.py` (last line must be `OK`).

## The road

1. **Landmark.** One specific landmark, never a whole city. Both ends must exist as free film: good daylight drone shots for the opening, and a wide night view of the whole landmark for the last picture. Look at them before writing.
2. **Narration.** Read `qc/references/content.md` and `qc/references/frame.md`. The place as it is today comes first, history is only a tool. Three story angles with scores, one question, 3 to 5 minutes. Every fact has a source. `python qc/scripts/content.py script.json` and `python qc/scripts/frame.py script.json` must pass. **The owner approves the text before editing starts**, unless they said that you may approve it yourself.
3. **Folder.** `python scripts/new_film.py --root <work folder> --slug burj_khalifa --name "Burj Khalifa" --country "United Arab Emirates"`.
4. **Scenes.** `references/shots.md`: for every sentence, what must be seen, from which side, how near, and which tempting picture is wrong.
5. **Footage.** `references/footage.md`. Look at every clip at full size. Write down what the lens shows, not what the title says.
6. **Voice.** `references/voice.md`. Then transcribe it and compare it with the narration.
7. **Plan.** `_t/plan.py` (shots), `mkfacts.py` (what every clip shows), `_t/col.py` (colours by eye). Then `bash gate1.sh` until `PRE: PASS`.
8. **Render.** `bash finishb.sh > finish.log 2>&1` in the background. It ends with `RENDERED`.
9. **Texts.** `subs.py`, `texts.py`, `pk.py`, `thumb.py`, `post.py`.
10. **Examination.** `python qc/scripts/check.py <film folder> <film.mp4> "<film 720p.mp4>"`: last line `CHECK: PASS`. Then look at every picture in `_gate/` and write `review.json` (`rev.py`).
11. **Delivery.** `python qc/scripts/gate.py deliver <film folder> <film.mp4> <target.mp4>`. Nothing reaches the owner in another way.
12. **Publication.** `references/upload.md`, only when the owner asked for it. Afterwards the pinned comment, the subtitles check, the growth log, and a new section in `private/films.md`.

## When a fault is found, by the owner or by you

First the skill, then the film: new check in `qc/scripts/`, real case in `test_gate.py`, all tests green, one line in the ledger of `qc/CHECKS.md`, commit and push this repository (it is public: no names, numbers of the channel, films not yet published, or sound files). Then run the first gate over the whole film, because the same fault is usually in other shots too.

## Rules that never bend

- No known fault is handed over. Repair first. Missing footage: say so and ask.
- Free footage only. Every shot at most 4.9 s; two pieces of one video start at least 9.8 s apart and never stand side by side.
- No television, AI pictures, stills, old films, other places shown as this one. No logo, brand or name in the picture: take the inner part of a clip or another clip, never paint over or blur a mark, always credit the author.
- No repeated, frozen, jerking, shaking or burnt pictures. One light per stage, no sudden far shot.
- The opening is always the same: 0 to 14.7 s, three drone shots of 4.9 s, name and country large at the bottom middle.
- Never change facts, labels or limits to get a PASS.
- Approved words are not changed without asking.
- Nothing is published, posted or deleted without the owner's order.
