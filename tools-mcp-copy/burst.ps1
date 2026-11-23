# Rajada de cliques esquerdos pela ponte de entrada (memoria compartilhada por PID). Uso: burst.ps1 -ProcessId N -X 160 -Y 280 -Count 5 -GapMs 40
param([int]$ProcessId,[float]$X,[float]$Y,[int]$Count=5,[int]$GapMs=40)
Add-Type -AssemblyName System.Core
$mmf=[System.IO.MemoryMappedFiles.MemoryMappedFile]::OpenExisting("Local\OcarinaStoryCoopMouseTest.$ProcessId")
$v=$mmf.CreateViewAccessor()
# layout: int32 sequence @0, int32 command @4, float x @8, float y @12, int32 value @16
$seq=$v.ReadInt32(0)
for($i=0;$i -lt $Count;$i++){
  $v.Write(8,[single]$X); $v.Write(12,[single]$Y); $v.Write(16,[int]0); $v.Write(4,[int]2)
  $seq++; $v.Write(0,[int]$seq)
  Start-Sleep -Milliseconds $GapMs
}
"sent $Count clicks gap=${GapMs}ms"
