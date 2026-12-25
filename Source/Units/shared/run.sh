# run.sh L10 script.py "-Args" [now|109] : one offscreen Unreal run of a script in this folder, for one unit. One at a time.
cd "$(dirname "$0")";bash ../../Tools/unreal/ue.sh "$(pwd -W)/$2" "-Unit=$1 $3" "${4:-now}" 2>&1 | grep -E "Error|B |no version" | cut -c1-${W:-300}
