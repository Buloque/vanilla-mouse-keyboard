<#
.SYNOPSIS
  Applies the Vanilla Mouse/Keyboard mod to a clean copy of Ship of Harkinian (ocarina-coop fork, base 7b912675).
  Aplica o mod numa copia limpa do Ship of Harkinian (fork ocarina-coop, base 7b912675).
.PARAMETER ShipSource
  Source folder, clean checkout at the base commit in patches\BASE.json.
  Pasta do codigo-fonte, checkout limpo no commit-base de patches\BASE.json.
#>
param([Parameter(Mandatory = $true)][string]$ShipSource)
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
$info = Get-Content "$repo\patches\BASE.json" -Raw | ConvertFrom-Json

if (-not (Test-Path "$ShipSource\.git")) {
    throw "Not a git checkout / Nao e um checkout git: $ShipSource"
}
if (-not (Test-Path "$ShipSource\libultraship\.git")) {
    throw "libultraship is missing. Run / Falta o libultraship. Rode: git -C $ShipSource submodule update --init --recursive"
}
$head = git -C $ShipSource rev-parse HEAD
if ($LASTEXITCODE -ne 0) { throw 'git rev-parse failed / falhou.' }
if ($head.Trim() -ne $info.shipBaseCommit) {
    Write-Warning "HEAD ($head) is not the base commit ($($info.shipBaseCommit)); the patches may not apply. / HEAD difere do commit-base."
}

$items = @(
    @($ShipSource, '0001-vanilla-mouse-keyboard-soh.patch'),
    @("$ShipSource\libultraship", '0002-vanilla-mouse-keyboard-libultraship.patch')
)
# Check everything first, so a failure never leaves a half-patched tree.
# Confere tudo antes, para uma falha nunca deixar a pasta aplicada pela metade.
foreach ($item in $items) {
    $dir = $item[0]
    $dirty = git -C $dir status --porcelain --untracked-files=no --ignore-submodules
    if ($LASTEXITCODE -ne 0) { throw "git status failed / falhou: $dir" }
    if ($dirty) { throw "Local changes found; use a clean checkout. / Ha alteracoes locais; use um checkout limpo: $dir" }
    git -C $dir apply --check --ignore-whitespace "$repo\patches\$($item[1])"
    if ($LASTEXITCODE -ne 0) {
        throw "Patch does not apply, nothing was changed. / O patch nao aplica, nada foi alterado: $($item[1])"
    }
}
foreach ($item in $items) {
    git -C $item[0] apply --ignore-whitespace "$repo\patches\$($item[1])"
    if ($LASTEXITCODE -ne 0) { throw "Patch failed / O patch falhou: $($item[1])" }
    Write-Host "OK: $($item[1])"
}
Write-Host 'Done. Next step: compile (see the README). / Pronto. Proximo passo: compilar (veja o README).'
