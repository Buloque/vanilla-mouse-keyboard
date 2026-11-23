# Lanca (ou relanca) uma instancia de teste D:\Dev\ShipTestRun-<Name> no MONITOR SECUNDARIO, sem foco.
# Passos: encerra a instancia, zera o menu do Ship salvo (gOpenWindows.Menu=0, senao ele bloqueia o mouse),
# opcionalmente desliga Zelda Online, copia o soh.exe Debug, abre minimizada, restaura na posicao pedida
# (janela da classe N64GAME, sem ativar), atualiza instances.json e os perfis do MCP.
# Uso: launch-instance.ps1 -Name S2 [-Width 640 -Height 480 -X -1240 -Y 40] [-KeepZeldaOnline] [-NoCopyExe]
param(
  [Parameter(Mandatory = $true)][string]$Name,
  [switch]$Sound, [int]$Width = 640, [int]$Height = 480, [int]$X = -1240, [int]$Y = 40,
  [switch]$KeepZeldaOnline, [switch]$NoCopyExe
)
$ErrorActionPreference = 'Stop'
if ($X -ge 0) { Write-Error 'X precisa ser negativo (monitor secundario). Regra do usuario: nada no monitor principal.'; exit 2 }
$root = 'D:\Projeto_mods\Tools\Ship-Development-MCP'
$dir = "D:\Dev\ShipTestRun-$Name"
$map = "$root\scripts\live\stage3\instances.json"
if (-not (Test-Path "$dir\soh.exe")) { Write-Error "instancia inexistente: $dir (use provision-instances.ps1)"; exit 1 }
Get-Process soh -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$dir\*" } | Stop-Process -Force
for ($i = 0; $i -lt 20 -and (Get-Process soh -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$dir\*" }); $i++) { Start-Sleep -Milliseconds 500 }
Start-Sleep 1
$cfg = "$dir\shipofharkinian.json"
$py = @'
import json,sys
p=sys.argv[1]; keep=sys.argv[2]=="keep"; sound=sys.argv[3]=="sound"
d=json.load(open(p,encoding="utf-8")); c=d["CVars"]
c.setdefault("gOpenWindows",{})["Menu"]=0
v=c.setdefault("gSettings",{}).setdefault("Volume",{})
if not sound: v["Master"]=0
elif v.get("Master",100)==0: v["Master"]=100
if not keep: c.setdefault("gZeldaOnline",{})["Enabled"]=0
json.dump(d,open(p,"w",encoding="utf-8"),indent=4)
'@
$tmp = Join-Path $env:TEMP 'launch_instance_cfg.py'
$py | Set-Content $tmp -Encoding utf8
python $tmp $cfg ($(if ($KeepZeldaOnline) { 'keep' } else { 'drop' })) ($(if ($Sound) { 'sound' } else { 'mute' }))
if (-not $NoCopyExe) { Copy-Item 'D:\Dev\ShipSource-9.2.3\x64\Debug\soh.exe' "$dir\soh.exe" -Force }
$env:SOH_DEV_BRIDGE = '1'
Start-Process "$dir\soh.exe" -WorkingDirectory $dir -WindowStyle Minimized
$p = $null
for ($i = 0; $i -lt 90 -and -not $p; $i++) { Start-Sleep 1; $p = Get-Process soh -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$dir\*" } }
if (-not $p) { Write-Error 'processo nao subiu'; exit 1 }
Start-Sleep 24  # carrega recursos; a janela ja existe minimizada
& powershell -NoProfile -ExecutionPolicy Bypass -File "$root\scripts\live\stage3\set-window-size.ps1" -ProcessId $p.Id -Width $Width -Height $Height -X $X -Y $Y
$m = if (Test-Path $map) { Get-Content $map | ConvertFrom-Json } else { [pscustomobject]@{} }
if ($m.PSObject.Properties.Name -contains $Name) { $m.$Name = $p.Id } else { $m | Add-Member -NotePropertyName $Name -NotePropertyValue $p.Id }
$m | ConvertTo-Json -Compress | Set-Content $map -Encoding ascii
$env:MCP_ROOT = $root
node "$root\scripts\live\stage3\make-profiles.mjs" $map | Out-Null
"$Name pid=$($p.Id) ${Width}x${Height} em ($X,$Y)"
