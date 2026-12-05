# Post-production reference (NN_<film>/post/<film>_post.py + final_<film>.sh)

`tools/new_film.py` writes it from `templates/post_film.py` (lucia_post.py with placeholder events, sections and key words), and it runs as-is. 16_lucia/post/lucia_post.py is the full rom-com example; 15_xmas/post/xmas_post.py is the mystery-flavoured one. Usage: `python <film>_post.py <nframes>`. It writes sfx.wav, music.wav, mix_raw.wav, mix.wav (exactly -14 LUFS) and caps.ass.

## Script layout, in order
1. **Imports and audio_core.** It execs lines 7-119 of `vendor/audio_core.py`, which provides `t_ env filt sweep thud grains whoosh deep paper step flap scratch slap`.
   - `SR = 48000`.
   - `NF` defaults to the frame count worked out from the last word (+0.9 s), and `DUR = NF/24`. Pass the real render count as the argument.
   - Words load from `../audio/narration_words.json`.
2. **SFX synths.** Small numpy functions that each return a mono array, stored in `S[name]` after `norm()`. Existing ones you can reuse:
   - puff, twinkle, rain, chomp, crack, creak, hum, snore, school bell, magic, poof, hoots, click, wah, laugh, squelch
   - bang, clank, knock, tick/tock, rumble, rattle, sleigh, swish, slurp, lamp click, powerdown, coo, squeak, giggle, wet
   - unwrap, sizzle, marker, strike, bell(f, d, k)
   - Lucia added: sneeze, inflate, boing, twang (Karplus-Strong), firework whistle and bang, fanfare, bark(s), meow, purr, pop.
3. **Event list** `ev = [(name, time_s, gain), ...]`. Each hit lands 0-0.1 s after the word it illustrates, taken from narration_words.json. Use repeated loops (footsteps, carving) as `np.arange` appends. Spot effects only: no beds.
4. **Score.** Set `BPM`, chord progressions (MAJ/MIN lists of (root, [notes])), an original `TUNE`, and `SEC = [(t0, t1, "section"), ...]` sections that follow the story beats, with a per-section `GAIN`. Write a per-beat loop that, for each section, places instruments: pizz, tuba, celesta, glock, mbox (music box), reed, kick, snap, shaker, jingle, pad. Then add risers and `deep` hits at the big moments and a sting on the last word.
   - Gags: bouncy major (pizz oom-pah, tuba, glockenspiel). Lucia used F major at 116 bpm.
   - Danger or rescue: minor staccato pulse that builds.
   - Held breath: shaker ticks plus a suspended pad.
   - Warm moment: pad plus celesta, no drums.
   - Twist: a tiptoe minor pizz walk with a reed, then a sly sparkle or sting.
   - Mystery films get a darker score of their own (drone plus lonely celesta, a minor music box).
5. **Mix.** VO from `narration.mp3`; a speech gate `g`; music `mus*.8*(1-.5*g)` (about -6 dB under speech, louder in gaps); SFX `trk*.6*(1-.22*g)`. Loudness: loudnorm measure → volume → alimiter, then up to 3 measure-and-top-up passes until I is within 0.15 of -14.
6. **Captions (ASS, 1080x1920 PlayRes)** use the Segoe UI Black 96 style with outline 5 and shadow 5, MarginV 600, and a pop-scale tag.
   - `KEY` = the set of lower-case key nouns and verbs drawn in yellow (`&H22D8FF&`). Pick 20-30 words that carry the story.
   - The last 3 words are upper-cased.
   - Each word lasts until the next word if the gap is under 0.45 s, otherwise for its own length plus 0.3 s.

## final_<film>.sh
The scaffold fills in `NAME` (the title + `.mp4`; an ellipsis inside the name is fine, but avoid `:?*"<>|`). It copies the caption font into `post/fonts/`, then does two things:
1. `frames/final/f_%04d.png` → raw.mp4 (x264 crf 14).
2. Grade (`eq=saturation=1.22:contrast=1.04`, unsharp, vignette, slight cool balance), burn in `ass=caps.ass:fontsdir=fonts`, mux mix.wav as AAC 192k with `-shortest -movflags +faststart` and write to `$OUT_DIR` (default `~/Downloads/YT shorts/`), or to the path given as its first argument.

Gotchas:
- Git Bash mangles `C:\` paths and paths with apostrophes, so use the `C:/...` form for ffmpeg outputs.
- `fontsdir=fonts` needs `post/fonts/seguibl.ttf`. On Windows the script copies it from `C:/Windows/Fonts`; elsewhere put a heavy font at `fonts/seguibl.ttf` in the repo root, or change `Fontname` in the ASS style.

## Verification
```bash
F="$HOME/Downloads/YT shorts/<title>.mp4"      # or $OUT_DIR/...
ffprobe -v error -show_entries stream=width,height,nb_frames,codec_type -show_entries format=duration -of compact "$F"
ffmpeg -hide_banner -i "$F" -af ebur128=framelog=quiet -f null - 2>&1 | grep -E "^\s+I:" | tail -1
ffmpeg -v error -y -i "$F" -vf "select='eq(n\,45)+eq(n\,400)+eq(n\,860)',scale=270:480,tile=3x1" -frames:v 1 check.jpg
```
Expect 1440x2560, nb_frames equal to the rendered count, and I ≈ -14 LUFS. Look at check.jpg for caption placement and the yellow words.
