# compile.sh : compiles the C++ code for the editor, in a few seconds. Close Unreal first. Run it after a change in Apartment/Source.
cd "$(dirname "$0")/../../..";P="$(pwd -W)";T="$(cygpath -m "$LOCALAPPDATA")/Temp/highrise";mkdir -p "$T"
tasklist | grep -q "UnrealEditor" && { echo "Unreal is open: close it first";exit 1; }
printf '%s\r\n' '@echo off' "call \"C:\\Program Files\\Epic Games\\UE_5.8\\Engine\\Build\\BatchFiles\\Build.bat\" ApartmentEditor Win64 Development -Project=\"$P/Apartment/Apartment.uproject\" -WaitMutex" > "$T/build.bat"
MSYS_NO_PATHCONV=1 cmd /c "$(cygpath -w "$T/build.bat")" > "$T/build.log" 2>&1;R=$?;grep -E "error|Result" "$T/build.log" | cut -c1-300;exit $R
