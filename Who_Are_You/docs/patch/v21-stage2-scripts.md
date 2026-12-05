# v0.4.0 – Stage 2 step 3: scripted bonuses

Everything left in Stage 2 that isn't a summon, a power or faster casting now works. The numbers
live in `tools/bonuses.py` (`SCRIPTS`); `WAY_PlayerAlias` runs them, and the creator hands it the
story's numbers ("type": "script" in options.json). Full details: `docs/design/stage2-bonus-spec.md`,
"Step 3".

- **Persuasion** (Dark Seducer, Dibella, Mara, Boethiah, Sanguine, A lord's helper, "No one",
  attraction, prejudice): while you talk to someone, the speech-check globals SpeechEasy..VeryHard
  (the ones vanilla's Persuasion perk lowers by 30%, `QF_PerksQuest_0005F596`) are lowered by the
  total % for that person and put back when the dialogue closes.
- **Container finds** (Imperial 2% + generations, Street thief 5% gold, Budding alchemist 10%
  ingredients, Minor clerk 25% scrolls): `OnItemAdded` from containers and dead bodies. Not
  from living people or while trading. A container you put that item into yourself never gives a bonus.
- **Skill books** (Minor clerk): a first read (`QueryStat("Skill Books Read")` goes up) gives 25% of
  a level via `ActorValueInfo.AddSkillExperience`.
- **Kills** (Azura, Boethiah, Molag Bal): a hidden watcher cloak (`WAY_AbWatcher`, 200 ft, works like
  vanilla Flame Cloak) puts `WAY_WatchEffect` on everyone nearby, which reports the player's hits
  (`OnHit`) and kills (`OnDying`). Boethiah: 3% of a level to the skill used. Azura: +5% charge to
  equipped enchanted weapons per animal (item-charge actor values, as SKSE advises). Molag Bal:
  vanilla `TrapSoul` + Conjuration XP equal to Soul Trap's cost.
- **Kynareth**: `WAY_AbKyneCalm` (100 ft) applies Kyne's Peace's calm effect to animals that
  aren't in `WAY_ProvokedFaction`. The watcher puts animals you hit, and your animal companions, in there.
- **Sanguine**: drinks (food with the ITMPotionUse sound) are drunk a second time.
- **Winged Twilight**: 5% less fall damage is a perk (entry point 58, like Cushioned).
- **"No one"** (prejudice) gets the bonuses its text promises (persuasion, block, armor, healing
  cost). It was wrongly a no-bonus choice before.
- Script-only choices (Kynareth's calm, Sanguine, Minor clerk, Imperial) get an Active Effects line.
  The MCM's "Active bonuses" list hides the two helper cloaks.

Picked numbers (not in the design, approved by Rusted-1 2026-12-05): Street thief 5%, alchemist 10%, clerk 25% /
25% of a level, Boethiah 3% of a level.

## Verification
- `simulate_creator.py` passes. New checks:
  - every script bonus is handled by `WAY_PlayerAlias`
  - race lists resolve to Skyrim.esm races
  - the cloaks are wired (cloak → spell → effect, matching casting type and delivery)
  - every script attached in the plugin exists, is compiled, and declares each property the
    plugin fills, with a matching form type
- All 6 scripts compile. HEDR record count matches (284).
