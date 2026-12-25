# perf.sh now|104 tag "x y z pitch yaw" ["command,command,"] : frame rate at 3840 x 1600 standing still at one spot, with the cost per step. Saves nothing. The compiled light runs here, without weather; the mirror and shadow settings come from the project.
cd "$(dirname "$0")";. ../unreal/env.sh;export MSYS_NO_PATHCONV=1;T=opt_$2;M=$(version "$1") || exit 1
until ! tasklist | grep -q UnrealEditor.exe;do sleep 2;done
C0=$([ "$4" ] && for c in $(echo "${4%,}" | tr ' ,' '~ ');do echo -n "130:$c," | tr '~' ' ';done)
"C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "$ROOT/Apartment/Apartment.uproject" $M -game -windowed -ForceRes -ResX=3840 -ResY=1600 -RenderOffscreen -unattended -nosplash -nosound -novsync -ExecCmds="t.MaxFPS 0,r.VSync 0,r.GPUCsvStatsEnabled 1" -log -abslog="$ROOT/Apartment/Saved/Logs/perf_$T.log" -csvCaptureFrames=1500 -csvExecCmds="100:ke * SetDayOfYear 355,110:ke * SetTimeOfDay ${HOUR:-14.25},120:ke * UpdateSun,${C0}200:BugItGo $3 0" -ModelContextProtocolPort=8019 -ExitAfterCsvProfiling >/dev/null 2>&1 &
P=$!;for i in $(seq 1 100);do sleep 1;kill -0 $P 2>/dev/null||break;done;kill -0 $P 2>/dev/null&&{ echo "timeout, stopping my own run";kill $P; }
echo "== $2";python read.py "$(ls -t "$LOCALAPPDATA"/UnrealEngine/5.8/Saved/Profiling/CSV/*.csv|head -1)"
