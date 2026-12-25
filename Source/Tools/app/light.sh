# light.sh [python|python,compiled] : writes down every value of the light in 342 places in Play, for try.sh light. About a minute and a half each. python is the light of Play; compiled the light of the app, tried in Play.
cd "$(dirname "$0")";O="$(cygpath -m "$LOCALAPPDATA")/Temp/highrise/light"
bash ../unreal/ue.sh "$(pwd -W)/light.py" "-To=$O -By=${1:-python} -UseFixedTimeStep -FPS=10" now 2>&1 | grep -E "Error|^B "
[ -f "$O/python.txt" -a -f "$O/compiled.txt" ] && python light_diff.py "$O/python.txt" "$O/compiled.txt"
