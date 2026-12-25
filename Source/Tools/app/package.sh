# package.sh [Development|Shipping] [folder] : makes the app from the current apartment. Development shows measurements and a log; Shipping is the finished kind.
# Close Unreal first. Shipping goes to Documents/Highrise App (outside the project), Development and the log to the temporary folder. try.sh tests the Development app.
export MSYS_NO_PATHCONV=1;cd "$(dirname "$0")/../../..";P="$(pwd -W)";C=${1:-Development};T="$(cygpath -m "$LOCALAPPDATA")/Temp/highrise/app";mkdir -p "$T"
O="${2:-$([ $C = Shipping ] && echo "$(cygpath -m "$USERPROFILE")/Documents/Highrise App" || echo "$T/test")}";[ -d "$P/Apartment/Build" ] || OWN=1
tasklist | grep -q "UnrealEditor" && { echo "Unreal is open: close it first";exit 1; }
printf '%s\r\n' '@echo off' "call \"C:\\Program Files\\Epic Games\\UE_5.8\\Engine\\Build\\BatchFiles\\RunUAT.bat\" BuildCookRun -project=\"$P/Apartment/Apartment.uproject\" -noP4 -platform=Win64 -clientconfig=$C -cook -build -unrealexe=\"C:\\Program Files\\Epic Games\\UE_5.8\\Engine\\Binaries\\Win64\\UnrealEditor-Cmd.exe\" -stage -pak -iostore -compressed -prereqs -nodebuginfo -utf8output -unattended -stagingdirectory=\"$T/stage\" -archive -archivedirectory=\"$O\"" > "$T/package.bat"      # through a file, because of the spaces in the path
cmd /c "$(cygpath -w "$T/package.bat")" > "$T/package.log" 2>&1;R=$?
[ "$OWN" ] && rm -rf "$P/Apartment/Build/Windows/FileOpenOrder" && rmdir "$P/Apartment/Build/Windows" "$P/Apartment/Build" 2>/dev/null      # only what this build put there. Apartment/Binaries stays: the editor needs it to open the project
grep -E "BUILD |ERROR|Error:|AutomationTool exiting" "$T/package.log" | tail -15 | cut -c1-300;[ $R = 0 ] && du -sh "$O";exit $R
