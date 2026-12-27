#!/usr/bin/env bash
# frames -> raw.mp4 ; + mix.wav (VO + SFX + score, -14 LUFS) + caps.ass -> Downloads/YT shorts
set -e
cd "$(dirname "$0")"
OUTDIR="${OUT_DIR:-$(cygpath -m "$USERPROFILE" 2>/dev/null || echo "$HOME")/Downloads/YT shorts}"; mkdir -p "$OUTDIR"
NAME="In this town, we always set one EXTRA chair.mp4"; OUT="${1:-$OUTDIR/$NAME}"
mkdir -p fonts; cp -n ../../09_post/fonts/*.ttf fonts/ 2>/dev/null || true; cp -n ../../fonts/*.ttf fonts/ 2>/dev/null || true; [ -f fonts/seguibl.ttf ] || cp /c/Windows/Fonts/seguibl.ttf fonts/ 2>/dev/null || true
ffmpeg -v error -y -framerate 24 -i ../frames/final/f_%04d.png -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p raw.mp4
ffmpeg -v error -y -i raw.mp4 -i mix.wav -filter_complex "[0:v]eq=saturation=1.22:contrast=1.04,unsharp=5:5:0.35,vignette=angle=0.45,colorbalance=rs=-0.01:bs=0.03:rm=0.0:bm=0.01,ass=caps.ass:fontsdir=fonts[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "done: $OUT"
