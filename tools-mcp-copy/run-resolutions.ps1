param([int]$ProcessId)
$sizes = @(@(640,480),@(800,600),@(1280,720),@(1920,1080),@(1000,1000),@(700,1000),@(1800,700))
$env:MCP_ROOT='D:\Projeto_mods\Tools\Ship-Development-MCP'; cd $env:MCP_ROOT
foreach($s in $sizes){
  $label = "$($s[0])x$($s[1])"
  powershell -NoProfile -ExecutionPolicy Bypass -File scripts\live\stage3\set-window-size.ps1 -ProcessId $ProcessId -Width $s[0] -Height $s[1] | Out-Null
  Start-Sleep 3
  "=== $label ==="
  node scripts\live\stage3\fileselect_baseline.mjs "docs\evidence\stage3\fileselect_baseline_$label.json" 2>&1 | Select-String 'janela|FAIL|"pass"|"checked"|"fail"|^\s+"' | % { $_.Line }
}
