# Builds Who Are You?'s SKSE plugin into .\build\Release\WhoAreYou.dll. Never touches the game.
# Needs: Visual Studio 2026 with C++ (CMake comes with it), vcpkg in Skyrim_Mods\Tools\vcpkg.
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
$cmake = Join-Path $vs 'Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe'
$vcpkg = (Resolve-Path (Join-Path $here '..\..\Tools\vcpkg')).Path
$env:VCPKG_ROOT = $vcpkg
# CommonLibSSE-NG (GPL-3.0) lives in extern\, pinned to the commit the plugin was written against.
$clib = Join-Path $here 'extern\CommonLibSSE-NG'
$clibCommit = '645723cf22c207e648db86b7170429eada48bad6'   # v19.0.0, branch ng
if (-not (Test-Path (Join-Path $clib '.git'))) {
    git clone --branch ng https://github.com/alandtse/CommonLibVR.git $clib
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
    git -C $clib checkout $clibCommit
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
}
& $cmake -S $here -B (Join-Path $here 'build') -G 'Visual Studio 18 2026' -A x64 `
    "-DCMAKE_TOOLCHAIN_FILE=$vcpkg\scripts\buildsystems\vcpkg.cmake" '-DVCPKG_TARGET_TRIPLET=x64-windows-static-md'
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $cmake --build (Join-Path $here 'build') --config Release
exit $LASTEXITCODE
