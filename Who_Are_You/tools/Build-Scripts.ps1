# Compiles Who Are You?'s Papyrus scripts into .\Scripts using ONLY the toolchain in the personal mods
# folder. It never reads or writes the Skyrim install.
#   powershell -ExecutionPolicy Bypass -File Tools\Build-Scripts.ps1 [-Toolchain "<folder>"]
#
# Toolchain layout (default C:\My very own mods\Skyrim_Mods\Tools\Papyrus):
#   Papyrus Compiler\           copied from the Skyrim SE Creation Kit (Steam app 1946180)
#   vanilla-source\Source\Scripts\  unpacked from the Creation Kit's Data\Scripts.zip (has TESV_Papyrus_Flags.flg)
#   skse-source\                SKSE64 2.2.6's Data\Scripts\Source (from the SKSE archive)
#   jcontainers-source\         JContainers' J*.psc
# Plus, in this project: Tools\deps\UIExtensions (UIExtensions' .psc, extracted from UIExtensions.bsa)
# and Tools\stubs (compile-only SkyUI stub).
param([string]$Toolchain = 'C:\My very own mods\Skyrim_Mods\Tools\Papyrus')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$compiler = Join-Path $Toolchain 'Papyrus Compiler\PapyrusCompiler.exe'
if (-not (Test-Path $compiler)) { throw "Papyrus compiler not found: $compiler" }
$imports = @(
    (Join-Path $root 'Source\Scripts'),
    (Join-Path $root 'Tools\stubs'),            # SkyUI SKI_ConfigBase (compile-only stub)
    (Join-Path $root 'Tools\deps\UIExtensions'),
    (Join-Path $Toolchain 'jcontainers-source'),
    (Join-Path $Toolchain 'skse-source'),       # SKSE's versions of Actor/Game/... must come before vanilla
    (Join-Path $Toolchain 'vanilla-source\Source\Scripts')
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
# 1.0: the compiler writes the Windows user and PC name into each .pex; replace them (Tools/scrub_pex.py)
& py -I (Join-Path $PSScriptRoot 'scrub_pex.py') $out
if ($LASTEXITCODE -ne 0) { exit 1 }
if ($failed) { exit 1 }
