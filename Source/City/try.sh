# try.sh out "list" ["import args"] : reimport, preview stage2.json on the current version (N=109 for a draft), and make a sheet in the temporary folder
cd "$(dirname "$0")";. ../Tools/unreal/env.sh;[ -n "$3" ] && bash run.sh ${N:-now} import.py "$3" | grep -v "^B map"
W=200 bash run.sh ${N:-now} capture.py "-List=$2 -Out=$1 -Tag=a -Settle=${S:-4} ${X--Swaps=${J:-stage2.json}}" | grep -vE "B (pic|map|new|done)";grep -iE "failed to compile|error X" "$TMP_H/ue.log" | head -3
python sheet.py "$TMP_H/City/$1.jpg" ${COLS:-2} $(ls -tr "$TMP_H/City/$1"/*.png)
