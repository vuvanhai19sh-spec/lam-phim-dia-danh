# one road from plan to checked film; stops at the first red gate
G="@SKILL@/qc/scripts/gate.py"; export PYTHONIOENCODING=utf8
python "$G" pre . || exit 1
python filmb.py audio > audio.log 2>&1 & A=$!
set -o pipefail; python parb.py video 2>par.err | grep -v '^(' || { wait $A; echo PIECES RED; exit 1; }; wait $A || { tail -3 audio.log; echo AUDIO FAILED; exit 1; }; tail -1 audio.log
python filmb.py mux || { grep -a Error par.err | tail -3; exit 1; }
ffmpeg -v error -y -i 05_EXPORT/charles_1440p.mp4 -vf scale=1280:720 -c:v libx264 -preset medium -b:v 850k -maxrate 1500k -bufsize 3000k -c:a aac -b:a 128k -movflags +faststart "05_EXPORT/charles 720p.mp4" &
wait; export HF_HOME=@HF@
python texts.py > /dev/null; echo RENDERED
