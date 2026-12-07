# v0.14.1 – Rage against the dead: all-around damage reduction

Rusted-1 (2026-12-07): instead of "the undead deal less weapon damage", a simple all-around damage
reduction. While a hostile undead is within 5 m you take less damage of every kind (weapons and fire,
frost and shock spells, from anyone): second perk 10%, Mastery 30%.

- WAY_ChainAuras sets WAY_UndeadNearGlobal every second (GetHostilesNear + ActorTypeUndead); the
  perks' Mod Incoming Damage and Mod Incoming Spell Magnitude entries check it.
- Unchanged: the 3 m sun aura, slow, +10% damage taken and turning; the 5 m slow.
- Checker: both perks' weapon and spell entries check the global.

Testing: `notes/stage4-testing.md`.
