# v0.1.3 – five new Good chains, Oblivion powers, stacking rules

## New Good chains (diagram)
Each has the three-stage layout: starting moment → milestone → a choice of two perks → a bigger
milestone → a Mastery perk.

| Starting moment (menu title) | Skill | Milestones |
|---|---|---|
| Born to sneak | Sneak | reach Sneak 50 → Sneak 100 |
| The useful lockpick | Lockpicking | 50 → 100 locks opened |
| The ice cream prank | Illusion | 100 → 200 Illusion spells cast |
| Bending the world | Alteration | 100 → 200 Alteration spells cast |
| Scamps for chores | Daedra conjuration | 100 → 200 daedra summoned |

The five starting moments are now in the creator's Good-moment menus, for 35 in total. A new
mod-side spell (**Minor Oblivion Gate**) and power (**Breach of Oblivion**) come from the
daedra chain. Foxy, Friend-onach and Drain Knowledge now list their spell levels.

## Balance changes after review
- Sneak "silent" path: 30% harder to detect (65% stacked). 5 seconds of invisibility with a
  15-second cooldown.
- Illusion quick path: 55% cheaper stacked. 15% chance to paralyze for 5 seconds.
- Alteration Mastery: absorbs 20% of magic attacks (was 50%).

## Design rules confirmed (2026-12-04)
- **Perks stack.** The starting moment, the chosen perk and the Mastery perk all stay active.
- **Percentages add together** (+10% and +30% = +40%), instead of Skyrim's default
  compounding, so totals match the diagram.
- **Overlapping counts** (e.g. "2 arrows" vs "5 arrows"): the higher one replaces the lower.
  Different effects and summons never replace each other.
- **Summons ignore Skyrim's summon limit** unless a perk specifically says otherwise. They're
  placed as scripted allies, not conjure effects.
- **Undead powers:** a formation and spawn-order diagram, the equipment and the commander
  auras are in `docs/design/undead-powers.md`.

## Not changed
Scripts and plugins are the same as 0.1.2. Only `options.json` (the menu data) changed.

## Verification
- A spelling pass was run on all new text.
- The creator simulation passed 3,000 runs with 163 options.
- The 0.1.3 FOMOD zip was compared file by file against its folder.
- In-game test pending.

## Known open point
Breach of Oblivion (up to 30 daedra for 5 in-game hours) can run alongside the Swarm. Watch
performance in testing.
