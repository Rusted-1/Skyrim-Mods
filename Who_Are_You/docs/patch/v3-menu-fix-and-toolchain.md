# v0.1.2 – menu fix, isolated toolchain, leveling redesign

## Bug fixed: menu picks were treated as "Back"
UIExtensions' list menu sends each entry's *callback* value along with a pick. Our entries keep
the default callback `-1`, which `UIListMenu.OpenMenu()` also uses to mean "Back", so it returned
0 for **every** pick. `RunMenu()` trusted that return value, so nothing could ever be chosen. The
creator would just redraw its menu.

`RunMenu()` now ignores `OpenMenu()`'s return value and reads `GetResultInt()` instead, which is
only `-1` when the menu was closed without a pick. This is how other mods use UIListMenu.
Checked in the compiled `WAY_Creator.pex` (disassembly: no comparison on `OpenMenu`'s result).

## Safer AP patch detection
`Game.GetLightModByName`'s "not found" value isn't documented. `IsAPPatchInstalled()` now looks
up the pedestal the patch places (`Game.GetFormFromFile(0x800, "WhoAreYou - Alternate
Perspective.esp")`), which behaves the same for ESL and regular plugins.

## Isolated build toolchain
After the game reinstall, the build no longer reads anything from the Skyrim install.
`tools/Build-Scripts.ps1` takes `-Toolchain` and compiles from a separate folder holding:
- the Creation Kit's Papyrus compiler
- the vanilla sources from `Scripts.zip`
- SKSE 2.2.6's sources
- JContainers' sources

See the README. The Creation Kit was only installed to copy the compiler out, never run. A
read-only snapshot before and after confirmed the game folder and INIs stayed identical.

## Offline creator test
`tools/simulate_creator.py` mirrors the creator's rules and plays 3,000 random sessions against
`options.json`. It checks that:
- every step can always be filled
- no defining moment repeats
- chain follow-ups only appear after their earlier moment
- changing an answer drops follow-ups that no longer fit
- menus stay under UIListMenu's 128 entries
- descriptions fit the details screen
All passed.

## Design (diagram)
- **Good chains now level up in three stages:** milestone → a choice of two perks → a bigger
  milestone → a Mastery perk.
- **Mastery milestones** are mostly 250 kills (fire, frost, shock, one-handed, two-handed).
- **Smithing order fixed:** the middle perk makes gear half weight, and Mastery makes it one third.
- **Undead Mastery powers designed:** Summon the Legion and Summon the Swarm. See
  `docs/design/undead-powers.md`.
- **Spelling pass re-applied** to the new boxes.

The in-game menus (`options.json`) are unchanged: Stage 1 only uses the starting moments.

## Verification
- All four scripts compile with the isolated toolchain.
- The creator simulation passed.
- The FOMOD zip was rebuilt and compared file by file against its folder.
- In-game test pending.
