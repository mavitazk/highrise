# run.sh now|109 script.py "-Args" : one offscreen Unreal run on that version. One at a time.
cd "$(dirname "$0")";D="$(pwd -W)"
bash ../Tools/unreal/ue.sh "$D/$2" "$3" "$1" 2>&1 | grep -E "Error|B |FAIL|no version" | cut -c1-${W:-260}
