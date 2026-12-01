# Copies Who Are You?'s plugins, scripts and options.json into the game's Data folder for testing.
#
#   powershell -ExecutionPolicy Bypass -File Tools\Deploy-ToGame.ps1 [-Data "<game Data folder>"]
#
# These copies are NOT managed by Vortex (it will report them as "external changes": keep them).
# Once the mod is packaged (Stage 6) it becomes a normal Vortex mod and these copies get removed.
param([string]$Data = 'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$data = $Data

$copies = @(
    @{ From = '.';                       To = '.';                       Filter = 'WhoAreYou*.esp' },
    @{ From = 'Scripts';                 To = 'Scripts';                 Filter = 'WAY_*.pex' },
    @{ From = 'Source\Scripts';          To = 'Source\Scripts';          Filter = 'WAY_*.psc' },
    @{ From = 'SKSE\Plugins\WhoAreYou'; To = 'SKSE\Plugins\WhoAreYou'; Filter = '*.json' }
)
foreach ($c in $copies) {
    $dst = Join-Path $data $c.To
    New-Item -ItemType Directory -Force $dst | Out-Null
    Get-ChildItem (Join-Path $root $c.From) -Filter $c.Filter -File | ForEach-Object {
        Copy-Item $_.FullName $dst -Force
        Write-Host "deployed $(Join-Path $c.To $_.Name)"
    }
}
