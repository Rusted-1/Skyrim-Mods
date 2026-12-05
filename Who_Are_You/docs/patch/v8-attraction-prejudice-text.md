# v0.1.7 – player-facing attraction and prejudice text (first in-game test)

## Problem found in game
Every attraction and prejudice option showed the diagram's **design note**, the rule written for
the developer ("If a group of species, such as 'Humans'… If a single species this effect is
doubled…"). It didn't say what that particular option does.

## Fix
`tools/build_options.py` now writes each option's own player text from the rule. The numbers
are in `PREJ_BASE` / `ATTR_BASE`. A **single race** gets the base numbers, and a **people group**
(Humans, Elves, Beasts) gets them **doubled** (decided 2026-12-04). Groups list their members.

| | Single race (e.g. Khajiit) | People group (e.g. Humans) |
|---|---|---|
| Prejudice | +5% damage dealt, 2% less damage taken, intimidation 5% easier; buying, selling and persuasion 5% harder | 10% / 4% / 10% / 10% |
| Attraction | persuasion 10% easier, 5% better prices | 20% / 10% |

Example: *"You deal 5% more damage to Khajiit and take 2% less damage from them, and intimidating
them is 5% easier. However, buying, selling and persuasion with them are 5% harder."*

Attraction had no new numbers, so the diagram's 10% / 5% are used for a single race, doubled
for a group to match prejudice. "No one" (prejudice) keeps its own text.

## Verification
- The simulation passed 3,000 runs.
- The zip was compared file by file against its folder.
- Only `options.json` changed. Scripts and plugins are the same as 0.1.6.
