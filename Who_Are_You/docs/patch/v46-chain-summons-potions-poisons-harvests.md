# v0.15.0 – Good chains: summons, potions, poisons, harvests (Stage 4 step 3b build 2b)

The last script parts of the chain perks before the speed build.

- **Kinship with the dead:**
  - First perk: undead summons get 30% more Health (and the armor).
  - Second perk: in a fight, Magicka regenerates 10% faster per undead summon, counted up to 6.
    WAY_ChainAuras counts them into WAY_UndeadAlliesGlobal every second, and the ability has six
    conditioned effects.
  - Second perk: every 10 s in a fight, a 10% chance a skeleton rises for 30 s. It uses the mod's
    summoned skeleton and WAY_GoodChains.SpawnHelper, so it shares the helper limit.
- **Scamps for chores:** daedra summons get 25% more Health and Stamina (first perk) and 40% more
  Health (Mastery). WAY_PlayerAlias.NoteSummon adds them once, when the boost goes on, from
  SummonBoostHealthPct / SummonBoostStaminaPct.
- **The freezing Argonian:**
  - A potion you made (FormID starting with FF) restores 5 Health, Stamina and Magicka (first perk).
    With the Mastery, followers and summons within 10 m get the potion too.
  - Poisons: a kill within 30 s of poisoning spreads the poison within 5 m (second perk). With the
    Mastery, every poisoned hit is 3x as strong and spreads within 10 m, and a death spreads it
    within 20 m at 3x.
  - A poisoned hit is either the poison as the hit's source or a weapon that still carries a poison
    (WornObject.GetPoison). Both are logged for testing.
- **The ingredient hunter:** a 10% triple chance (second perk). The Mastery adds 40% triple, 30% x4
  and 10% x5, for 50/30/10 in all.
- **DLL:**
  - SetHarvestMore: one roll in the existing harvest listener.
  - GetAlliesNear: followers and summons near a spot.
  - CastPotion: the game's own instant cast; a potion is drunk by the target, and a poison is cast
    by the player.
  - None of these are new hooks.
- **Still to come (research):** potions and poisons lasting 15% longer; double undead from Novice
  and Apprentice spells.
- **Checker:**
  - The summon stat arrays, Kinship's six global-checked effects, and the harvest totals.
  - The new natives are declared and registered, and the poison wiring is in place.

Testing: `notes/stage4-testing.md`.
