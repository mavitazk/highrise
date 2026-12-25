# models.sh a,b,c : Blender builds of u03_models.py parts, at most 6 at a time -> fbx/
cd "$(dirname "$0")";BL=$(ls -d "/c/Program Files/Blender Foundation/"*/blender.exe | tail -1);i=0
for n in ${1//,/ };do "$BL" -b --factory-startup -P u03_models.py -- $n 2>&1 | grep -E "BUILT|Error|line [0-9]" | cut -c1-420 & i=$((i+1));[ $((i%6)) = 0 ] && wait;done;wait
