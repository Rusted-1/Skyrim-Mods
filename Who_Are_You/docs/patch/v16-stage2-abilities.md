# v0.2.0 – Stage 2 step 1: real abilities

The first real bonuses. Every choice whose design includes a stat, resistance, regeneration, move
speed, shout cooldown or water breathing now gives one ability, named after the part of the story it
comes from ("Bloodline: Dragon", "Blessing of Arkay", "Heritage: Nord", "Raised in Skyrim", ...).
It shows under Magic > Active Effects, unless the FOMOD's Hide option is picked.

## What's built
- **13 visible effects** (the mod's own copies of vanilla enchantment effects): resist
  fire/frost/magic/poison/disease, fortify health/stamina/magicka, health and magicka
  regeneration, shout recovery, move speed and water breathing. Skyrim has no visible move-speed
  effect, so "Swiftness" is Fortify Health pointed at SpeedMult.
- **36 abilities**:
  - 17 bloodlines
  - 4 births
  - 4 homelands
  - 1 youth
  - 7 family-tree races
  - Argonian Lungs
- **Family-tree math** (decision 1, option a): a race's 2% counts once, plus the generation bonus
  of every pick of it (+1/+2/+3/+4). The script sets the number with SKSE's
  `SetNthEffectMagnitude`. A new player alias (`WAY_PlayerAlias`) sets it again on every save
  load, because that change only lasts until the game closes.
- **Argonian Lungs** (water breathing) only when a parent pick is Argonian.
- Move speed changes are refreshed with a carry-weight nudge, so they take effect at once.
- **MCM:** each choice now says "Active" (all built), "Partly active" (some built, rest later),
  "Not active yet", or "This choice has no bonuses" (prejudice: No one). Family abilities show
  their total, e.g. "Heritage: Nord +9%".
- Race descriptions now say 2% (the diagram boxes still say 3%; the generator corrects them).
- The Stage 1 test abilities (0x801, 0x809, 0x80A) are removed. Their IDs are retired.

## How it's organized
- `tools/bonuses.py` is the one table of which choice gives what. Both generators read it.
- `tools/formids.json` gives every generated record a permanent FormID, from 0x810 up.
  Retired IDs are never reused.

## Verification
- `simulate_creator.py` checks the following:
  - every ability in options.json exists in WhoAreYou.esp
  - each choice's status matches its abilities
  - the spec's example family gives Nord 9% / Breton 12%
  - an all-Nord tree gives 22%
  - water breathing comes only from an Argonian parent
- All 5 scripts compile. The zip was compared file by file against its folder.
- **Needs a new game**: the creator quest gained an alias. SSEEdit and in-game test pending
  (`notes/stage2-testing.md`).
