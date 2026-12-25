param([string]$Script,[string]$Map='/Game/Highrise',[string]$Pattern='(INV|MAT|C |MI|A4|B |C5|Error)',[string]$Extra='')
$f=(Resolve-Path "$PSScriptRoot/../../..").Path -replace '\\','/'
$o="$env:LOCALAPPDATA/Temp/highrise" -replace '\\','/';New-Item -ItemType Directory -Force $o | Out-Null;$log=if($env:UE_LOG){$env:UE_LOG}else{"$o/ue.log"}

$a=@("`"$f/Apartment/Apartment.uproject`"",$Map,"-ExecutePythonScript=`"$Script`"",'-unattended','-RenderOffscreen','-ModelContextProtocolPort=8019','-NoSound','-NoSourceControl','-nop4','-NoSplash','-NoAnalytics','-NoLiveCoding',"-abslog=$log");if($Extra){$a+=$Extra}
Start-Process -FilePath 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe' -WindowStyle Hidden -Wait -ArgumentList $a
Select-String -Path $log -Pattern "LogPython: $Pattern" | ForEach-Object { $x=$_.Line -replace '^.*LogPython: ',''; $x.Substring(0,[Math]::Min(1800,$x.Length)) }
