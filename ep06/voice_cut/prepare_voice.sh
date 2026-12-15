#!/bin/bash
set -euo pipefail
: "${1:?Pass an authorised original recording; edit.csv must exist separately}"
test -f edit.csv
ffmpeg -y -v error -i "$1" -ar 48000 -ac 1 -f f32le source.raw
set -e
python voice.py > cut.log
ffmpeg -y -v error -f f32le -ar 48000 -ac 1 -i rawcut.raw -af 'volume=3.8dB,alimiter=limit=0.78:attack=5:release=110:level=false:latency=true' -ar 48000 -c:a pcm_s24le clean.wav
ffmpeg -y -v error -i clean.wav -ar 48000 -ac 1 -b:a 150k -c:a aac -movflags +faststart EP06_原声精剪.m4a
