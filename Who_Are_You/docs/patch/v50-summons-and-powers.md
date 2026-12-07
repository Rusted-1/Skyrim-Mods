# v0.17.0 – Stage 4 step 4a: the Good moments' summoning spells and once-a-day powers

Rusted-1 (2026-12-07): "Start step 4". Step 4 is split into builds 4a–4f (see the spec's build steps).
This is 4a.

## New spells and powers (given by the Good moment, removed by Reset)
| Spell / power | From | What it does |
|---|---|---|
| Bone Ship | Kinship with the dead | Apprentice Conjuration, 50 Magicka: five skeletons for 60 s, once a day |
| Summon Foxy | Foxy's spirit | Novice Conjuration, 5 Magicka: a ghostly fox for 60 s (15 Health, bite 3 + 5 frost over 30 s and 20% slower) |
| Friend-onach | The atronach returns | Adept Conjuration, 15 Stamina: a flame atronach for 60 s; Health = half your maximum Stamina, +1 damage per 5 Stamina |
| Mechanical Defenders | Mechanical defenders | power: three Dwemer constructs for 120 s by your level (the design's bands), once a day |
| Vigilants of Stendarr | Feared by the daedra | power: two Vigilants of about your level for 120 s, once a day |

## How
- Like Spider Call: `WAY_PlayerAlias.UsePower` (3–7) places allied copies of vanilla actors
  (`bonuses.GOOD_SUMMONS`) in front of you with the summoning flash, so they never count toward the
  summon limit; `WAY_SummonedActor` sends each away after its time.
- **Once a day** is kept by the script (24 in-game hours), not the game's greater-power timer, so the
  Testing page can switch the limit off. Too soon: a note with the hours left, and Bone Ship gives its
  Magicka back.
- **Foxy's bite** and the **Friend-onach's damage** are perks on the summon, through an ability in its
  own spell list. The Friend-onach's perk adds its `Variable09` (set to your Stamina / 5 when it comes)
  to its attacks and spells: the "Add Actor Value Mult" entry function, written as vanilla
  `AlchemySkillBoosts` writes it.
- The spells copy the look of vanilla Conjure Familiar / Conjure Flame Atronach and are real
  Conjuration spells (skill, level, the half-cost perks).
- Mechanical Defenders at level 56+: three sphere masters until DLC support adds Dawnguard's ballistas.

## Testing page
- Testing: Good chains, Speed and powers: "Once-a-day limit" On/Off.

## Checker
- Each option gives its spell, each spell/power runs `WAY_PowerEffect` with its number and is the right
  kind, cost and Conjuration level, the once-a-day ones go through `DailyReady`. Every summon is allied
  with the right lifetime (and ghost look for Foxy). Foxy's and the Friend-onach's abilities are in
  their spell lists, and the Friend-onach perk adds Variable09. The level bands match, and Reset clears
  the once-a-day timers.

DLL 0.17.0 (version only). Testing: `notes/stage4-testing.md`.
