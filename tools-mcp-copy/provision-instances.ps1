param([Parameter(Mandatory=$true)][string[]]$Names)   # ex.: S1 S2 S3
$A='D:\Dev\ShipTestRun'
foreach($n in $Names){
  $dir="D:\Dev\ShipTestRun-$n"
  New-Item -ItemType Directory -Force $dir,$dir\Save,$dir\logs,$dir\mods | Out-Null
  Copy-Item D:\Dev\ShipSource-9.2.3\x64\Debug\soh.exe $dir\soh.exe -Force
  Copy-Item $A\soh.o2r,$A\oot.o2r,$A\gamecontrollerdb.txt,$A\shipofharkinian.json $dir\ -Force
  Copy-Item D:\Backup\ShipDev\etapa3-baseline-save\file1.sav,D:\Backup\ShipDev\etapa3-baseline-save\global.sav $dir\Save\ -Force
  if(-not (Test-Path $dir\assets)){ cmd /c mklink /J "$dir\assets" "D:\Dev\ShipSource-9.2.3\x64\Debug\assets" | Out-Null }
}
