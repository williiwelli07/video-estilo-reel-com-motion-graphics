#!/usr/bin/env bash
# Gera os dois vídeos. Uso: bash build.sh [pasta_de_saida]   (padrão: videos)
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-videos}"; mkdir -p build "$OUT"
python3 music.py
node render.js fiel 0 366 build/fiel.mp4 & p1=$!
node render.js mg 0 366 build/mg.mp4 & p2=$!
wait $p1; wait $p2
mux(){ ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000" -c:a aac -b:a 256k -t 12.2 -movflags +faststart "$3"; }
mux build/fiel.mp4 build/music_fiel.wav "$OUT/1-arvore-de-gatos-modelo-original.mp4"
mux build/mg.mp4 build/music_mg.wav "$OUT/2-arvore-de-gatos-motion-graphics.mp4"
