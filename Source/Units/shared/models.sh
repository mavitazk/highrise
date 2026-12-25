# models.sh L04 a,b,c : Blender builds of <unit>/<unit>_models.py parts, at most 6 at a time -> <unit>/fbx/
cd "$(dirname "$0")/../$1";F=$(echo $1|tr A-Z a-z)_models.py;mkdir -p fbx;BL=$(ls -d "/c/Program Files/Blender Foundation/"*/blender.exe | tail -1);i=0
for n in ${2//,/ };do "$BL" -b --factory-startup -P $F -- $n 2>&1 | grep -E "BUILT|Error|line [0-9]" | cut -c1-420 & i=$((i+1));[ $((i%6)) = 0 ] && wait;done;wait
