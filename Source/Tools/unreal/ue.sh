# ue.sh script.py "-Args" [now|109|/Game/map] : run one Unreal script offscreen on the apartment. Waits until no other Unreal is running.
. "$(dirname "$0")/env.sh";export MSYS_NO_PATHCONV=1;M=$(version "$3") || exit 1
until ! tasklist | grep -q UnrealEditor.exe;do sleep 2;done
powershell -ExecutionPolicy Bypass -File "$T/run_unreal.ps1" -Map "$M" -Script "$1" -Extra "$2"
