# v0.21.1 – the Legion's armor no longer crashes the game

Rusted-1 (2026-12-07): "It's causing my game to crash." (crash log crash-2026-12-07-19-14-34.log)

## Why it crashed
- The crash log names one of the Legion's fitted armor parts, `WAY_SkAA_NordPlateCuirassAA` (the steel
  plate cuirass made for skeletons), while the game was loading meshes.
- Vanilla's armor parts (ARMA) are saved in an older record format (form version 39 or 40). The game
  reads their model and texture data by that number. The copies in 0.21.0 were labelled as the newest
  format (44), so the game read that data in the wrong layout and crashed.

## Fixed
- The fitted armor copies (and their armor records) keep vanilla's form version. Nothing else changed.

## Checker
- Every fitted armor and armature copy keeps the form version of the vanilla record it copies.

DLL 0.21.1 (version only). Testing: `Docs/Stage4_Testing.md`.
