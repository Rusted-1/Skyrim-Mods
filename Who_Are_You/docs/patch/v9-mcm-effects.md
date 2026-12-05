# v0.1.9 – MCM shows what each part gives and what's active (first in-game test)

## Request from the in-game test
- The MCM should show the effects each part of the story gives.
- There should be a way to see whether the effects are actually active.

## Answer: what's active in Stage 1
Only three **test** bonuses are built so far:
- **Kynareth:** +5 stamina
- **Arkay:** +5 health
- **Nord** anywhere in the family tree: the ability "Nord Blood (test)", 3% frost resist

Every other choice is recorded but has no bonus yet. Those arrive in Stage 2. A story without
those three picks correctly gets nothing.

## Changes (`WAY_MCM`, `WAY_Creator`)
- **Highlight** any question or answer: the info bar says whether that choice's bonuses are active,
  not built yet, or waiting for the story to be confirmed.
- **Select** an answer: a pop-up shows the choice's name and its full description (SkyUI
  `ShowMessage`).
- **New "Active bonuses" section:** lists what `ApplyStory` actually gave the character, by spell
  or perk name, or as "+5 Health" for stat bonuses. It says "None yet" when empty. This reads the
  creator's undo log, so it always matches what was applied.
- **New `WAY_Creator` helpers:** `ChoiceDesc`, `ChoiceEffectCount`, `AppliedCount`,
  `AppliedLabel`.
- **Compile stub:** gains `OnOptionSelect` / `OnOptionHighlight`. Their signatures were checked
  against SkyUI's real `SKI_ConfigBase.pex`.

## Verification
- Scripts compile.
- The simulation passed.
- The zip was compared file by file against its folder.
- Plugins and options are the same as 0.1.8.
- In-game check pending.
