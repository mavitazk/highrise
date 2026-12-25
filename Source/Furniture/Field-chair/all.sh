# every view at once, then the comparison sheets
S=C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad;rm -f $S/m_*.png
r(){ blender -b --factory-startup -P field_chair.py -- $S photo "$@" 2>&1 | grep -E "BUILT|SEAT|Error|line "; }
r bare big weave 8868 8871 8870 8866 & r big weave yours yours2 EV_1 EV_2 & r big weave EV_3 EV_4 back & r bare rake yours yours2 back 8870 & wait
bash py.sh own_sheet.py a.jpg 8868 8871 8870 8866 </dev/null
bash py.sh tile.py own/d.jpg 900 m_yours_rake_bare.png,m_yours2_rake_bare.png,m_back_rake_bare.png m_yours.png,m_yours2.png,m_back.png </dev/null
bash py.sh tile.py own/m.jpg 640 ref/FD1-LNGCHA-EV_1.png,ref/FD1-LNGCHA-EV_2.png,ref/FD1-LNGCHA-EV_3.png,ref/FD1-LNGCHA-EV_4.png m_EV_1.png,m_EV_2.png,m_EV_3.png,m_EV_4.png </dev/null
