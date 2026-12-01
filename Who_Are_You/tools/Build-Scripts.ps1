# Compiles Who Are You?'s Papyrus scripts into .\Scripts
#   powershell -ExecutionPolicy Bypass -File Tools\Build-Scripts.ps1 [-Game "<Skyrim SE folder>"]
# Needs UIExtensions' .psc files in Tools\deps\UIExtensions (see README: extract them from UIExtensions.bsa
# with Tools\bsa_extract.py).
param([string]$Game = 'D:\SteamLibrary\steamapps\common\Skyrim Special Edition')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$game = $Game
$compiler = Join-Path $game 'Papyrus Compiler\PapyrusCompiler.exe'
$imports = @(
    (Join-Path $root 'Source\Scripts'),
    (Join-Path $root 'Tools\stubs'),          # SkyUI SKI_ConfigBase (compile-only stub)
    (Join-Path $root 'Tools\deps\UIExtensions'),
    (Join-Path $game 'Data\Scripts\Source'),  # SKSE + JContainers
    (Join-Path $game 'Data\Source\Scripts')   # vanilla (has TESV_Papyrus_Flags.flg)
) -join ';'
$out = Join-Path $root 'Scripts'
New-Item -ItemType Directory -Force $out | Out-Null
$failed = 0
Get-ChildItem (Join-Path $root 'Source\Scripts') -Filter *.psc | ForEach-Object {
    & $compiler $_.FullName '-f=TESV_Papyrus_Flags.flg' "-i=$imports" "-o=$out" -q
    if ($LASTEXITCODE -ne 0) { $failed++ ; Write-Host "FAILED: $($_.Name)" -ForegroundColor Red }
    else { Write-Host "ok: $($_.Name)" }
}
# stubs must never end up in the mod
Get-ChildItem $out -Filter 'SKI_*.pex' -ErrorAction SilentlyContinue | Remove-Item
if ($failed) { exit 1 }
