# v0.1.7 / v0.1.8 – player-facing attraction and prejudice text (first in-game test)

## Problem found in game
Every attraction and prejudice option showed the diagram's **design note**, the rule written for
the developer ("If a group of species, such as 'Humans'… If a single species this effect is
doubled…"). It didn't say what that particular option does.

## Fix
`tools/build_options.py` now writes each option's own player text from the rule. The numbers
are in `PREJ_BASE` / `ATTR_BASE`:
- a **people group** (Humans, Elves, Beasts) gets the base numbers, and lists its member races
- a **single race** gets them **doubled**

0.1.7 had this the wrong way round. 0.1.8 corrects it, as the original diagram said (confirmed
with Rusted-1 on 2026-12-04).

| | People group (e.g. Humans) | Single race (e.g. Khajiit) |
|---|---|---|
| Prejudice | +5% damage dealt, 2% less damage taken, intimidation 5% easier; buying, selling and persuasion 5% harder | 10% / 4% / 10% / 10% |
| Attraction | persuasion 10% easier, 5% better prices | 20% / 10% |

Example (prejudice, Khajiit): *"You deal 10% more damage to Khajiit and take 4% less damage from
them, and intimidating them is 10% easier. However, buying, selling and persuasion with them are
10% harder."*

"No one" (prejudice) keeps its own text.

## Verification
- The simulation passed 3,000 runs.
- The zip was compared file by file against its folder.
- Only `options.json` changed. Scripts and plugins are the same as 0.1.6.
