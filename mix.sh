#!/bin/sh
# Junta a narração (voz/1..5.mp3) ao vídeo e ao fundo gerados por build.py
set -e
cd "$(dirname "$0")"
f=""; n=1
for d in 500 6300 12400 18400 23900; do
  f="$f[$((n+1)):a]aresample=48000,loudnorm=I=-16:TP=-2,aresample=48000,adelay=$d:all=1[v$n];"; n=$((n+1))
done
f="$f[v1][v2][v3][v4][v5]amix=inputs=5:normalize=0,pan=stereo|c0=c0|c1=c0,apad,atrim=0:30,asplit=2[voz][sc];[1:a]volume=0.55[bed];[bed][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=500[duck];[voz][duck]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
ffmpeg -y -v error -i short_783hz.mp4 -i audio.wav -i voz/1.mp3 -i voz/2.mp3 -i voz/3.mp3 -i voz/4.mp3 -i voz/5.mp3 \
  -filter_complex "$f" -map 0:v -map '[a]' -c:v copy -c:a aac -b:a 256k -t 30 -movflags +faststart short_783hz_narrado.mp4
