# try.sh name [pictures|clear|light|speed] [QHigh|QLow] : runs the Development app out of sight (package.sh makes it). Results and log go to the temporary folder.
# pictures: the five check pictures of U02 in overcast weather, 3 seconds after arriving (the bedroom keeps getting lighter after that), laid beside the approved ones (../pictures/baseline). clear: the same five in clear weather.
# light: every value of the light in 342 places, compared with Play; run light.sh first. speed: stands in the living room at 3840 x 1600 and measures (read with ../measure/read.py).
export MSYS_NO_PATHCONV=1;cd "$(dirname "$0")";H="$(cygpath -m "$LOCALAPPDATA")/Temp/highrise";D="$H/app/$1";M="${2:-pictures}";Q0="${3:-QHigh}";rm -rf "$D";mkdir -p "$D";X="$H/app/test/Windows/Apartment.exe"
# the app starts on floor 50; U02 is higher up
C="60:DisableAllScreenMessages,100:Highrise.Click FColor $Q0 Winter U02 LOff,120:Highrise.Click FloorUp,140:Highrise.Click FloorUp,160:ke * SetDayOfYear 355,165:ke * SetTimeOfDay 14.19,170:ke * UpdateSun,180:Highrise.Sky $([ $M = pictures ] && echo 1 || echo 0)"
W="-ResX=3840 -ResY=1600";N=1500
case $M in
light) W="-ResX=960 -ResY=400 -UseFixedTimeStep -FPS=10";E=",r.ScreenPercentage 25,Highrise.Check $D/app.txt quit";;
speed) C="$C,250:Highrise.Look 600 -120 3206 150 -330 3156 90";;
*) f=500;while read n l;do C="$C,$f:Highrise.Look $l,$((f+150)):HighResShot 2560x1318 filename=$D/$n.png";f=$((f+240));done <<'V'
live 600 -120 3206 150 -330 3156 90
kitchen 560 -250 3206 980 -60 3156 90
bed 330 -800 3206 60 -650 3136 90
mirror 1080 -190 3206 950 -115 3197 90
post 480 -150 3206 300 0 3196 60
V
N=$((f+20));;
esac
[ $M = light ] || Q=(-csvCaptureFrames=$N "-csvExecCmds=$C" -ExitAfterCsvProfiling)
"$X" -windowed -ForceRes $W -RenderOffscreen -unattended -nosplash -nosound -novsync -log -abslog="$D/app.log" -ExecCmds="t.MaxFPS 0,r.VSync 0,r.GPUCsvStatsEnabled 1,r.HighResScreenshotDelay 30$E" "${Q[@]}" >/dev/null 2>&1 &
P=$!;for i in $(seq 1 240);do sleep 1;kill -0 $P 2>/dev/null||break;done;kill -0 $P 2>/dev/null&&{ echo "timeout, stopping my own run";kill $P; }
ls "$D";grep -E "Error:|Fatal|Failed to load|Script Msg|LogHighrise" "$D/app.log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | sort | uniq -c | sort -rn | head -20 | cut -c1-260
[ $M = light ] && python light_diff.py "$H/light/python.txt" "$D/app.txt"
[ $M = pictures ] && python ../pictures/check.py "$D"
