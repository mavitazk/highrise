# go.sh name "tag key=v .." "tag2 .." : runs the variants side by side, then a clay sheet
cd /c/Users/you/Documents/ChatGPT/Highrise/Source/Furniture/Soft-things;export PYTHONPATH=C:/Users/you/Documents/ChatGPT/Highrise/Source/Tools/python-libs OPENBLAS_NUM_THREADS=2;n=$1;shift;F=""
for a in "$@";do py -3 pucker.py $n $a & F="$F cache/${n}_${a%% *}.npz";done;wait
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 8 -P clay.py -- "C:/Users/you/Documents/ChatGPT/Highrise/Source/Furniture/Soft-things/cache/s_$n.png" $F 2>&1 | grep -i "error" 
