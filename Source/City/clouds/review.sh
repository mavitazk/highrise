# bash review.sh PHOTODIR WORKDIR    review pictures and the four-floor clip (photos stay out of the repo)
cd "$(dirname "$0")"; export PYTHONPATH=$(cd ../../Tools/python-libs && pwd -W); P=$1 F=$2; mkdir -p review $F
node shoot.mjs $F views-review.json 1600x1200 32 | grep -v 404
f(){ for n in "$@"; do echo $F/$n; done; }
python sheet.py review/1-photos.jpg 2 $P/your_photo_16-26.jpg $(f floor_52_sunset.png) $P/your_photo_17-00.jpg $(f floor_52_dusk.png) $P/your_photo_morning.jpg $(f floor_52_morning.png) &
python sheet.py review/2-floors.jpg 2 $(for p in 52 47 44 41; do f floor_${p}_480s.png floor_${p}_395s.png; done) & wait
[ -n "$NOCLIP" ] && exit; mkdir -p $F/clip; node shoot.mjs $F/clip '{"clip":{"frames":384,"from":330,"secs":0.5,"floors":[52,47,44,41],"wind":4,"look":"sunset"}}' 960x540 8 | grep -v 404
D="fontfile=C\\\\:/Windows/Fonts/segoeui.ttf:fontsize=26:fontcolor=white:shadowx=1:shadowy=1:x=18:y=14"
ffmpeg -v error -y $(for p in 52 47 44 41; do echo -framerate 24 -i $F/clip/f${p}_%04d.jpg; done) -filter_complex "[0]drawtext=$D:text='Floor 52'[a];[1]drawtext=$D:text='Floor 47'[b];[2]drawtext=$D:text='Floor 44'[c];[3]drawtext=$D:text='Floor 41'[d];[a][b]hstack[x];[c][d]hstack[y];[x][y]vstack,format=yuv420p" -c:v libx264 -crf 19 -preset fast -movflags +faststart review/floors-12x.mp4
