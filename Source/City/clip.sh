# clip.sh shot [webp width] [webp fps] [quality] [first frame] [speed-up] [mp4 width] [mp4 quality, lower is better] : the temporary movie folder, <shot>/*.png -> <shot>.mp4 (1280 wide) and .webp (plays by itself on GitHub, like a GIF)
P=$(cd "$(dirname "$0")" && pwd -W);cd "$LOCALAPPDATA/Temp/highrise/movie";F=$(python -c "import json;print(json.load(open('$P/shots.json')).get('$1'.replace('_loop','').replace('_new',''),{}).get('fps',20))");S=${5:-0};X=${6:-1}
python - $1 <<'P'
# Unreal leaves spare bytes after the end of each picture; ffmpeg stumbles over them
import glob,sys
for f in glob.glob(sys.argv[1]+'/*.png'):
    d=open(f,'rb').read();i=d.find(b'IEND\xaeB`\x82')
    if 0<i<len(d)-8:open(f,'wb').write(d[:i+8])
P
ffmpeg -y -loglevel error -framerate $F -start_number $S -i $1/%04d.png -vf "scale=${7:-1280}:-2:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf ${8:-24} -movflags +faststart $1.mp4 &
ffmpeg -y -loglevel error -framerate $F -start_number $S -i $1/%04d.png -vf "setpts=PTS/$X,fps=${3:-15},scale=${2:-880}:-2:flags=lanczos" -c:v libwebp_anim -lossless 0 -q:v ${4:-62} -compression_level 5 -loop 0 $1.webp &
wait;ls -la $1.mp4 $1.webp | awk '{print $5,$9}'
