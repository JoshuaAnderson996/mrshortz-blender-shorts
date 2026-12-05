#!/usr/bin/env bash
# like final_my.sh but with the music bed: audio = mix.wav from music_my.py (VO + SFX + ducked music, already -14 LUFS)
set -e
cd "$(dirname "$0")"
OUTDIR="${OUT_DIR:-$(cygpath -m "$USERPROFILE" 2>/dev/null || echo "$HOME")/Downloads/YT shorts}"; mkdir -p "$OUTDIR"
OUT="${1:-$OUTDIR/My Little Sister Can Copy Anyone (music).mp4}"
[ -f raw.mp4 ] || ffmpeg -v error -y -framerate 24 -i ../08_sister_blender/frames/final_my/f_%04d.png -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p raw.mp4
ffmpeg -v error -y -i raw.mp4 -i mix.wav -filter_complex "[0:v]eq=saturation=1.28:contrast=1.04,unsharp=5:5:0.35,vignette=angle=0.42,colorbalance=rs=0.02:bs=-0.03:rm=0.02:bm=-0.02,ass=caps.ass:fontsdir=fonts[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "done: $OUT"
