# get.sh name id "from-to" : one section of a video, highest quality up to 2160p
python -m yt_dlp --no-warnings -q --write-info-json -f "bv*[height<=2160][dynamic_range=SDR][ext=webm]/bv*[height<=2160][dynamic_range=SDR]" --download-sections "*$3" -o "$1.%(ext)s" "https://www.youtube.com/watch?v=$2" 2>&1 | grep -v '^$' | tail -1
