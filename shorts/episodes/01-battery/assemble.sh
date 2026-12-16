#!/bin/bash
# Join composited shots, add the mix at -14 LUFS, verify the export spec.
set -e
cd "$(dirname "$0")"
OUT="${1:-final.mp4}"
( cd comp && ls S*.mp4 | sort | grep -v part | sed "s/^/file '/; s/$/'/" > list.txt )
ffmpeg -v error -y -f concat -safe 0 -i comp/list.txt -c copy comp/video_only.mp4
ffmpeg -v error -y -i comp/video_only.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate -show_entries format=duration -of compact "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
