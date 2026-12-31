# Publication on YouTube

Only on the owner's order. The owner stays signed in in their own browser; never type or ask for a password, never export cookies, never go around a bot check.

**Files:** `05_EXPORT/<slug>_1440p.mp4`, `thumb.jpg`, `<slug>.srt` (English), `phu_de/de.srt, nl.srt, no.srt`, `Tiêu đề và mô tả để đăng.txt`.

**Texts:** description of 2 to 4 simple sentences, chapters, three hashtags. The list of sources goes into a comment that is posted and pinned as the channel after publication (licences need the names).

**Settings:** not made for kids; paid promotion no; schedule 7:00 or 22:00 Vietnam time. The question about altered or AI content is answered truthfully for every film: it asks about a real person faked, real footage altered, an invented realistic scene, or AI music as the main thing.

By hand in YouTube Studio: Create > Upload videos > file > texts > thumbnail > audience > tags > Next until Visibility > Schedule > Schedule button. Then Subtitles: add German, Dutch, Norwegian from file; for English open the automatic captions, three dots, Upload file, and publish.

Traps
- After Schedule a window "We're still checking your content" can appear: press "Got it", only then is the film scheduled.
- Choose the time from the list; typing it does not take. The default date is tomorrow.
- Tags become chips only after a real click in the box plus Enter.
- Never press Escape in the upload window: it closes it (the film stays as a draft).
- English subtitles: only after YouTube has finished its automatic captions, an earlier upload is lost.
- Google Translate in the browser changes the texts shown in Studio and even the text inside the boxes: compare with the file before saving.
- After publication: post the comment once, pin it, reload, look for the pin, check that all four subtitles are there, write down the views.

## In the owner's Chrome, step by step

1. Split the film: `split -b 9900000 -d -a 2 film.mp4 p_` into a folder the browser tool may read. Beside it `meta.json`, `thumb.jpg`, `en/de/nl/no.srt`.
2. Open `https://studio.youtube.com/channel/<channel id>/videos/upload`. Add an own file input to the page that keeps every file in `window.PP`; give it one part per call. Join the parts into one `File`, compare the SHA-256 with the original.
3. Create > Upload videos. Give the joined file to `input[name=Filedata]` through a `DataTransfer`.
4. Title and description are the first two `#textbox`; insert the text with `execCommand` and compare it afterwards. Thumbnail through `#file-loader`. Not made for kids. `#toggle-button` shows the rest: AI question answered truthfully, paid promotion no, tags (insert, real click in the box, End, Return).
5. Step "Initial check" must be clean. Step "Visibility": `#second-container-expand-button`, date, time from the list, Schedule, then "Got it".
6. Subtitles on `/video/<id>/translations`: remember the file input that the page opens (override `HTMLInputElement.prototype.click`), Add language > Manual subtitles > Upload file > Continue > give the file > look at the first lines > Publish. English last, over the automatic captions.
7. A screenshot that times out does not mean that the page is dead. Clicks need the real position: look at a new picture after every change of the page.

## After the film is public

1. Text of the comment: the credits file without its first instruction line, kept as a file with its SHA-256.
2. Look first whether the comment is already there. Watch page, pause, scroll until the comments are loaded, click `#placeholder-area`, insert the text, compare it, click Comment.
3. Three dots of the comment > Pin > confirm. Load the page again and look for `#pinned-comment-badge`.
4. `python -m yt_dlp --list-subs <url>`: four languages. Write views, likes and subscribers into `private/channel.md`.
