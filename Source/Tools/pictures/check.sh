# check.sh [now|109] [base] : five pictures of U02 against the approved ones in baseline/, about a minute. It waits 150 pictures before each one, because the brightness of the bedroom needs that long to settle; how long depended on the size of the editor window before. "base" as second word makes the new pictures the baseline (after the owner approves a change).
cd "$(dirname "$0")";. ../unreal/env.sh;O=$TMP_H/check;rm -rf "$O"
bash ../unreal/ue.sh "$(pwd -W)/rooms.py" "-To=$O -Sky=1 -Only=live,kitchen,bed,mirror,post -Delay=150" "${1:-now}" 2>&1 | grep -E "Error|B map|no version"
python check.py "$O" $2
