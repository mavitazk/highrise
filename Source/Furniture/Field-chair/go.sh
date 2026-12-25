# go.sh "views" sheet pairs... : build and compare
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad"
blender -b --factory-startup -P field_chair.py -- "$S" $1 photo 2>&1 | grep -E "Error|error|line [0-9]|BUILT|panel"|cut -c1-300
set -- $1;[ -n "$2" ]&&bash py.sh sheet.py s1.jpg $1 $2;[ -n "$4" ]&&bash py.sh sheet.py s2.jpg $3 $4
