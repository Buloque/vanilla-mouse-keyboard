<#
.SYNOPSIS
  Aplica o mod Vanilla Mouse/Keyboard numa copia limpa do Ship of Harkinian (fork ocarina-coop, base 7b912675).
.PARAMETER ShipSource  Pasta do codigo-fonte do Ship (checkout limpo no commit-base de patches\BASE.json).
#>
param([Parameter(Mandatory = $true)][string]$ShipSource)
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
$info = Get-Content "$repo\patches\BASE.json" -Raw | ConvertFrom-Json
$head = (git -C $ShipSource rev-parse HEAD).Trim()
if ($head -ne $info.shipBaseCommit) { Write-Warning "HEAD ($head) difere do commit-base ($($info.shipBaseCommit)); os patches podem nao aplicar." }
$dirty = git -C $ShipSource status --porcelain --untracked-files=no
if ($dirty) { throw 'A pasta do Ship tem alteracoes locais; use um checkout limpo.' }
foreach ($item in @(@($ShipSource, '0001-vanilla-mouse-keyboard-soh.patch'), @("$ShipSource\libultraship", '0002-vanilla-mouse-keyboard-libultraship.patch'))) {
    $dir = $item[0]; $p = "$repo\patches\$($item[1])"
    git -C $dir apply --check --ignore-whitespace $p
    git -C $dir apply --ignore-whitespace $p
    Write-Host "OK: $($item[1])"
}
Write-Host 'Pronto. Proximo passo: configure/compile (veja README.md, secao Compilar).'
