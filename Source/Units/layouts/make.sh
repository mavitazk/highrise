#!/bin/bash
# Models of homes from their plan files: missing doors first, then walls, kitchens and windows, up to four homes at a time. make.sh 4709 4105 ...
cd "$(dirname "$0")";export PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf8;BL=$(ls -d "/c/Program Files/Blender Foundation/"*/blender.exe | tail -1);T="$(cygpath -m "$LOCALAPPDATA")/Temp/highrise/layouts"
python - "$T/doors-missing.json" "$@" <<'P'
import sys,json,plan
o=dict(leaves={},frames={})
for n in sys.argv[2:]:
    for k,v in plan.Plan(n).missing().items():o[k].update(v)
json.dump(o,open(sys.argv[1],'w'));print('doors to make:',sum(map(len,o.values())))
P
grep -q '": {"w"' "$T/doors-missing.json" && DOORPLAN="$T/doors-missing.json" "$BL" -b --factory-startup -P ../doors/door_models.py 2>&1 | grep -E "Error|Traceback"
one(){ for m in "" sets;do "$BL" -b --factory-startup -P build.py -- $1 $m > "$T/$1-build$m.log" 2>&1;grep -E "^BUILT (all|sets)|Error|Traceback" "$T/$1-build$m.log" | cut -c1-200;done; }
for n in "$@";do rm -f "$T/$n"/*.fbx;one $n & while [ $(jobs -r | wc -l) -ge 4 ];do sleep .5;done;done;wait
bad=0;for n in "$@";do for m in "" sets;do grep -qE "^BUILT (all|sets)" "$T/$n-build$m.log" || { echo "NOT FINISHED: $n $m, see $T/$n-build$m.log";bad=1;};done;done;[ $bad = 0 ] && echo "all homes finished";exit $bad
