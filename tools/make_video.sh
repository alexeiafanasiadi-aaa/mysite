#!/usr/bin/env bash
# Rebuilds the two video edits from the edited stills and the Pulse 102 track.
# Requires FFmpeg with libx264 + AAC. Run from the project root:  bash tools/make_video.sh
set -euo pipefail
F=${FONT:-/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf}   # any bold TTF works
A=assets
T=$(mktemp -d)

# ---------- 1. Steppe — A Colour Story (montage) ----------
kb() {  # 4 s Ken Burns push-in (12 %) at 1280x720
  ffmpeg -loglevel error -y -loop 1 -i "$1" \
    -vf "scale=2560:-2,zoompan=z='min(zoom+0.0009,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=120:s=1280x720:fps=30,format=yuv420p" \
    -t 4 -c:v libx264 -preset veryfast -crf 20 "$2"
}
kb $A/images/steppe-before.jpg  $T/c1.mp4
kb $A/images/steppe-after.jpg   $T/c2.mp4
kb $A/images/steppe-duotone.jpg $T/c3.mp4
kb $A/images/light-trails.jpg   $T/c4.mp4
kb $A/images/archive-after.jpg  $T/c5.mp4

ffmpeg -loglevel error -y -i $T/c1.mp4 -i $T/c2.mp4 -i $T/c3.mp4 -i $T/c4.mp4 -i $T/c5.mp4 -i $A/audio/pulse-102.mp3 -filter_complex "
[0][1]xfade=transition=fade:duration=0.8:offset=3.2[a];
[a][2]xfade=transition=wipeleft:duration=0.8:offset=6.4[b];
[b][3]xfade=transition=circleopen:duration=0.8:offset=9.6[c];
[c][4]xfade=transition=slideup:duration=0.8:offset=12.8[d];
[d]drawbox=x=0:y=ih-90:w=iw:h=90:color=black@0.45:t=fill:enable='between(t,0.3,16.5)',
drawtext=fontfile=$F:text='STEPPE — A COLOUR STORY':fontsize=54:fontcolor=white:x=(w-tw)/2:y=(h-th)/2:alpha='if(lt(t,0.4),0,if(lt(t,0.9),(t-0.4)/0.5,if(lt(t,2.2),1,if(lt(t,2.7),(2.7-t)/0.5,0))))',
drawtext=fontfile=$F:text='01  RAW CAPTURE':fontsize=30:fontcolor=white:x=48:y=h-62:enable='between(t,0.3,3.4)',
drawtext=fontfile=$F:text='02  CURVES + SPLIT TONING + VIGNETTE':fontsize=30:fontcolor=white:x=48:y=h-62:enable='between(t,3.6,6.6)',
drawtext=fontfile=$F:text='03  DUOTONE VARIATION':fontsize=30:fontcolor=white:x=48:y=h-62:enable='between(t,6.8,9.8)',
drawtext=fontfile=$F:text='04  LIGHT STUDY':fontsize=30:fontcolor=white:x=48:y=h-62:enable='between(t,10,13)',
drawtext=fontfile=$F:text='05  RESTORED ARCHIVE':fontsize=30:fontcolor=white:x=48:y=h-62:enable='between(t,13.2,16.5)',
fade=t=in:st=0:d=0.5,fade=t=out:st=16.2:d=0.6,format=yuv420p[v];
[5]atrim=0:16.8,afade=t=in:d=0.3,afade=t=out:st=15.3:d=1.5[au]" \
  -map "[v]" -map "[au]" -c:v libx264 -preset veryfast -crf 25 -movflags +faststart -c:a aac -b:a 128k $A/video/steppe-colour-story.mp4

# ---------- 2. Beat Cut / 100 BPM ----------
# 100 BPM → 1 beat = 0.6 s; every shot lasts 2 beats = 1.2 s
srcs=(
  "mandelbrot=s=1280x720:rate=30,hue=h=200"
  "life=s=320x180:mold=10:rate=30:ratio=0.2:death_color=#140c2a:life_color=#ff5a1f,scale=1280:720:flags=neighbor"
  "gradients=s=1280x720:rate=30:speed=0.05:c0=#ff5a1f:c1=#1d2b8f:c2=#141416:nb_colors=3"
  "cellauto=s=320x180:rate=30:rule=110,scale=1280:720:flags=neighbor,lutrgb=r=val*1:g=val*0.35:b=val*0.12"
)
: > $T/list.txt
for k in $(seq 0 11); do
  if [ $((k % 3)) -eq 2 ]; then   # every third shot: vertical pan over Neon Almaty
    ffmpeg -loglevel error -y -loop 1 -i $A/images/neon-almaty.jpg \
      -vf "scale=1280:-2,crop=1280:720:0:'(ih-720)*t/1.2',eq=contrast=1.15:saturation=1.3,format=yuv420p" \
      -t 1.2 -r 30 -c:v libx264 -preset veryfast -crf 20 $T/s$k.mp4
  else
    ffmpeg -loglevel error -y -f lavfi -i "${srcs[$((k % 4))]}" -vf "eq=contrast=1.1:saturation=1.2,format=yuv420p" \
      -t 1.2 -r 30 -c:v libx264 -preset veryfast -crf 20 $T/s$k.mp4
  fi
  echo "file '$T/s$k.mp4'" >> $T/list.txt
done
ffmpeg -loglevel error -y -f concat -safe 0 -i $T/list.txt -c copy $T/cuts.mp4
# music offset by 2.4 s so the first kick lands on the first cut after the title
ffmpeg -loglevel error -y -i $T/cuts.mp4 -ss 2.4 -i $A/audio/pulse-102.mp3 -filter_complex "
[0]drawtext=fontfile=$F:text='BEAT CUT  /  100 BPM':fontsize=64:fontcolor=white:borderw=3:bordercolor=black@0.6:x=(w-tw)/2:y=(h-th)/2:enable='lt(t,2.4)',
drawbox=x=40:y=ih-120:w=460:h=72:color=0xff5a1f@0.92:t=fill:enable='between(t,2.4,14)',
drawtext=fontfile=$F:text='Edited on the kick drum':fontsize=30:fontcolor=white:x=62:y=h-102:enable='between(t,2.4,14)',
fade=t=out:st=13.8:d=0.6,format=yuv420p[v];
[1]atrim=0:14.4,afade=t=out:st=13.2:d=1.2[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 27 -movflags +faststart -c:a aac -b:a 128k $A/video/beat-cut.mp4

# ---------- 3. Animation: 240 PNG frames → MP4 with the success sound at 6.4 s ----------
python3 tools/make_animation.py $T/frames
ffmpeg -loglevel error -y -i $A/audio/ui-sound-kit.mp3 $T/ui.wav
ffmpeg -loglevel error -y -framerate 30 -i $T/frames/f%04d.png -i $T/ui.wav \
  -filter_complex "[1]atrim=10.3:12,adelay=6400|6400,apad,atrim=0:8[a]" -map 0:v -map "[a]" \
  -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 96k $A/animation/squash-and-stretch.mp4

# ---------- posters ----------
ffmpeg -loglevel error -y -ss 5   -i $A/video/steppe-colour-story.mp4 -frames:v 1 -vf scale=960:-2 -q:v 6 $A/video/steppe-colour-story.jpg
ffmpeg -loglevel error -y -ss 4   -i $A/video/beat-cut.mp4            -frames:v 1 -vf scale=960:-2 -q:v 6 $A/video/beat-cut.jpg
ffmpeg -loglevel error -y -ss 7.5 -i $A/animation/squash-and-stretch.mp4 -frames:v 1 -vf scale=960:-2 -q:v 5 $A/animation/squash-and-stretch.jpg
rm -rf "$T"
echo "Videos rebuilt."
