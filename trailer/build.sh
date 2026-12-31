#!/bin/sh
# Renders the 31-second vertical trailer from the mod's own files (not gameplay).
# Needs moderngl with EGL, scipy, Pillow and ffmpeg; the textures in art/tex, build/ward_ao.pkl and build/n2t (tools/n2t.cpp)
# from the art step; and the Lobster and Josefin Sans fonts in the folder gl.py calls FD. About 15 minutes on two CPU cores.
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}
[ "$1" = preview ] && exec $PY reel.py p preview.png a:3.9 b:5 c:3.3 d:2
$PY reel.py r a b c d; $PY snd.py
for k in a b c d; do echo "file s_$k.mp4"; done > list.txt
mkdir -p ../dist
ffmpeg -y -v error -f concat -i list.txt -i snd.wav -map 0:v -map 1:a -c:v libx264 -b:v 13M -maxrate 20M -bufsize 26M -pix_fmt yuv420p -af volume=-1.8dB -c:a aac -b:a 256k -movflags +faststart ../dist/Hat-Man-Fallout-reel.mp4
