# film-qc

A quality gate for narrated films cut from existing footage. It refuses to render or deliver a film that repeats a shot, runs time or camera direction backwards, shows the wrong place, names a thing without showing it, or has wrong colours. Every fault that ever reached the owner is a test case.

- `CHECKS.md`: the process, the checks, the colour recipe and the ledger of faults. An AI assistant starts here.
- `references/files.md`: the files a film folder needs, with examples.
- `scripts/`: `gate.py` (checks), `colour.py` (one correction per shot), `timing.py` (clock: full shots, pauses after the sentences), `even.py` (repair a clip with copied pictures), `sync.py` (which word falls on which picture), `speech.py` (is every sentence heard), `find.py` (search inside videos by words or by a picture), `test_gate.py`.

## Install
1. FFmpeg and ffprobe on PATH, Python 3.12 or newer (tested with 3.14).
2. `pip install -r requirements.txt`. Torch may live in another environment: put the path of that Python into the variable `FILM_QC_PYTHON` or into `local/python.txt`.
3. Claude Code: clone into `.claude/skills/film-qc` of the project. Other assistants: let them read `AGENTS.md`.
4. `python scripts/test_gate.py` must end with OK.

The gate checks a film. It does not choose footage, write the story or render: your own render script asks it for permission (`gate.require_pre`). It can not hear, and it can not verify rights.
