# v0.4.1 – Akatosh's dragon-breath condition

SSEEdit's Check for Errors on 0.4.0 flagged `WAY_Perk_divine_akatosh`: its "Mod Incoming Spell
Magnitude" entry checked GetIsID against four dragon breath **magic effects**. That tab's subject is
the incoming **spell**, so GetIsID needs spells. With effects the condition could never match, so
the "5% less from dragon breath" part never worked (since 0.3.0). The weapon-damage part was fine.

- `DRAGON_BREATH` now lists the 24 Skyrim.esm spells that use a dragon fire/frost breath or ball
  effect: VoiceDragonFire/Frost/FireBall/FrostBall 01-05, plus the four L_ versions. Dragonrend is
  not breath and stays out.
- `simulate_creator.py` now checks the type of every form a perk condition names (GetIsRace → RACE,
  GetInFaction → FACT, keyword functions → KYWD, GetIsID → objects such as SPEL, never MGEF...).
  It reports the 0.4.0 plugin's error and passes on 0.4.1.

Limit: dragons added by other mods with their own breath spells aren't covered.
