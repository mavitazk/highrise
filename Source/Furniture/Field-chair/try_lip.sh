# try a few front-lip thicknesses at once, each in its own folder
S=C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad;H=$(pwd -W)
for t in $1; do ( d=$S/lip$t; mkdir -p $d/f/fbx $d/r $d/U02/textures; cp ../../Units/U02/textures/T_Weave.png $d/U02/textures/; cp *.py *.json *.npy *.npz $d/f/; cd $d/f; echo "== lip $t"; bash $H/py.sh inner.py 8.139243696 30 3 $t </dev/null | grep -E "B seam|thick|Error"; blender -b --factory-startup -P field_chair.py -- $d/r photo weave EV_1 EV_2 2>&1 | grep -E "SEAT|BUILT|Error|line " ) > $S/lip$t.log 2>&1 & done; wait; cat $S/lip?.*log
