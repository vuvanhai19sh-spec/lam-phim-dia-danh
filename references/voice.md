# Voice

Model: Ming-3.0-tts, 0.5B, voice `UK_George` (https://github.com/inclusionAI/Ming-3.0-tts, runs locally, own Python 3.11 environment). Paths in `config.json`: `tts_code`, `tts_model`.

- `film/_voice/say.py` splits the narration into sentences and writes numbers as words (`SUB`).
- `film/_voice/gen.py "[7]"` speaks every sentence with seed 7. Another seed for one sentence: `gen.py "[8]" 06`, then `SEED={('06',1):8}` in `make.py`.
- `film/_voice/make.py` sets speed (`FAST`), pauses and loudness, writes `04_EDIT/voice/<line>.wav`.
- `chk.py` and `chkall.py` transcribe with faster-whisper and show every difference. Names and numbers are heard by eye and ear, not only by the count.
- Target 120 to 140 words a minute. Nothing else uses the graphics card meanwhile (8 GB are full).
