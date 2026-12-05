#!/usr/bin/env bash
# reference post/final.sh, my paths: frames -> raw.mp4 -> colour polish + caps + VO+SFX (no music) -> -14 LUFS
set -e
cd "$(dirname "$0")"
OUTDIR="${OUT_DIR:-$(cygpath -m "$USERPROFILE" 2>/dev/null || echo "$HOME")/Downloads/YT shorts}"; mkdir -p "$OUTDIR"
FR=../08_sister_blender/frames/${1:-final_my}
OUT="${2:-$OUTDIR/My Little Sister Can Copy Anyone.mp4}"
ffmpeg -v error -y -framerate 24 -i "$FR/f_%04d.png" -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p raw.mp4
ffmpeg -v error -y -i raw.mp4 -i ../03_audio/narration.mp3 -i sfx.wav -filter_complex "[0:v]eq=saturation=1.28:contrast=1.04,unsharp=5:5:0.35,vignette=angle=0.42,colorbalance=rs=0.02:bs=-0.03:rm=0.02:bm=-0.02,ass=caps.ass:fontsdir=fonts[v];[1:a]aresample=48000[vo];[2:a]volume=0.55[fx];[vo][fx]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[aout]" -map "[v]" -map "[aout]" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "done: $OUT"
