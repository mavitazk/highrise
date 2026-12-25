# shared paths and the names of versions. ROOT = the Highrise folder (C:/ form, Unreal needs it)
T=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -W);ROOT=$(cd "$T/../../.." && pwd -W);TMP_H="$(cygpath -m "$LOCALAPPDATA")/Temp/highrise";mkdir -p "$TMP_H"
export PYTHONPATH=$ROOT/Source/Tools/python-libs PYTHONDONTWRITEBYTECODE=1
# version now -> the current apartment; 109 or v109 -> that draft, or that number in History; /Game/... stays as it is
version(){ case "$1" in ""|now)echo /Game/Highrise;;/Game/*)echo "$1";;*)n=${1#v};if [ -f "$ROOT/Apartment/Content/Drafts/v$n.umap" ];then echo /Game/Drafts/v$n;else f=$(ls "$ROOT"/Apartment/Content/History/v${n}_*.umap 2>/dev/null | head -1);[ -z "$f" ] && { echo "no version $1" >&2;return 1; };echo /Game/History/$(basename "$f" .umap);fi;;esac; }
