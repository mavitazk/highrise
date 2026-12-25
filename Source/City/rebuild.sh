# rebuild.sh "City Extras" ... : npz -> fbx in parallel, one Blender per argument
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe";cd "$(dirname "$0")";unset PYTHONPATH
for f in "$@"; do ("$B" -b --factory-startup -P fbx.py -- $f 2>&1 | grep -E "OUT|Error") & done; wait
