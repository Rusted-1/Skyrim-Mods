# Compiles both patches' Papyrus scripts with the Creation Kit's compiler, into the FOMOD package.
# It never reads or writes the Skyrim install.
#   powershell -ExecutionPolicy Bypass -File tools\Build-Scripts.ps1 -Toolchain "<folder>" -GyhSource "<folder>" -OStimSource "<folder>" -PapyrusUtilSource "<folder>"
#
# Toolchain:   folder with "Papyrus Compiler\", "skse-source\" and "vanilla-source\Source\Scripts\"
# GyhSource:   Source\Scripts from the unzipped Glad You're Here archive
# OStimSource: Scripts\Source from the unzipped OStim Standalone archive
# PapyrusUtilSource: folder with PapyrusUtil's MiscUtil.psc
param(
    [Parameter(Mandatory)][string]$Toolchain,
    [Parameter(Mandatory)][string]$GyhSource,
    [Parameter(Mandatory)][string]$OStimSource,
    [Parameter(Mandatory)][string]$PapyrusUtilSource
)
$ErrorActionPreference = 'Stop'
$package = Join-Path (Split-Path -Parent $PSScriptRoot) 'FOMOD\More Stress Gone FOMOD'
$compiler = Join-Path $Toolchain 'Papyrus Compiler\PapyrusCompiler.exe'
$failed = 0
foreach ($patch in @(@('GladYoureHere', $GyhSource), @('OStim', "$OStimSource;$PapyrusUtilSource"))) {
    $src = Join-Path $package "$($patch[0])\Source\Scripts"
    $out = Join-Path $package "$($patch[0])\Scripts"
    # SKSE's versions of Actor, Game... must come before vanilla
    $imports = @($src, $patch[1], (Join-Path $Toolchain 'skse-source'), (Join-Path $Toolchain 'vanilla-source\Source\Scripts')) -join ';'
    Get-ChildItem $src -Filter *.psc | ForEach-Object {
        & $compiler $_.FullName '-f=TESV_Papyrus_Flags.flg' "-i=$imports" "-o=$out" -q
        if ($LASTEXITCODE -ne 0) { $failed++; Write-Host "FAILED: $($_.Name)" } else { Write-Host "ok: $($_.Name)" }
    }
    # the compiler writes the Windows user and PC name into each .pex; take them out
    & py -I (Join-Path $PSScriptRoot 'scrub_pex.py') $out
    if ($LASTEXITCODE -ne 0) { $failed++ }
}
if ($failed) { exit 1 }
