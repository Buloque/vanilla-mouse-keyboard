<#
.SYNOPSIS
  Regenera patches/ a partir da arvore de trabalho do Ship, que e a fonte da verdade durante o desenvolvimento
  do mod.
.PARAMETER ShipSource
  Pasta do Ship of Harkinian com as alteracoes do mod (padrao: D:\Dev\ShipSource-9.2.3).
#>
param([string]$ShipSource = 'D:\Dev\ShipSource-9.2.3')
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
$base = (git -C $ShipSource rev-parse HEAD).Trim()
$lus = (git -C "$ShipSource\libultraship" rev-parse HEAD).Trim()

# Indice temporario: inclui os arquivos novos (nao rastreados) no diff sem alterar o indice do usuario.
$tmp = Join-Path $env:TEMP 'vmk-index'
Copy-Item "$ShipSource\.git\index" $tmp -Force
$env:GIT_INDEX_FILE = $tmp
try {
    git -C $ShipSource add -N -- soh/assets/custom soh/soh/Enhancements/controls/MouseMod.h soh/soh/Enhancements/dev-bridge
    $files = @(git -C $ShipSource diff HEAD --name-only -- . ':(exclude)libultraship')
    # --output grava os bytes exatos (sem BOM/CRLF do redirecionamento do PowerShell)
    git -C $ShipSource diff HEAD --binary --output="$repo\patches\0001-vanilla-mouse-keyboard-soh.patch" -- . ':(exclude)libultraship'
} finally {
    Remove-Item Env:GIT_INDEX_FILE -ErrorAction SilentlyContinue
    Remove-Item $tmp -Force -ErrorAction SilentlyContinue
}
git -C "$ShipSource\libultraship" diff --binary --output="$repo\patches\0002-vanilla-mouse-keyboard-libultraship.patch"
$lusFiles = @(git -C "$ShipSource\libultraship" diff --name-only)

@{ shipBaseCommit = $base; libultrashipCommit = $lus; files = $files.Count + $lusFiles.Count } |
    ConvertTo-Json | Set-Content "$repo\patches\BASE.json" -Encoding ASCII
Write-Host "base=$base libultraship=$lus arquivos=$($files.Count + $lusFiles.Count)"
