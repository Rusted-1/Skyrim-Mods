# v0.14.0 – Good chains: the perks, part 3 (Stage 4 step 3b, build 2a: auras and reactions)

Auras are cloaks, like vanilla Flame Cloak: a cloak effect in the perk's ability applies a
concentration spell whose effects only reach those hostile to the player (IsHostileToActor, as
vanilla Boethiah's poison cloak), so allies and the player's own summons are left alone.

- Rage against the dead: B undead within 5 m 5% slower; B Mastery (new ability "Dawn's Ward") within
  3 m 5 sun damage/s, 15% slower, deal 30% less, take 10% more, 5% chance to be turned (vanilla Turn
  Undead via WAY_AuraTurnEffect).
- A vampire friend B: hostile vampires within 30 m 5% slower.
- Shooting star B Mastery: 5 m aura draining 10 Health and Magicka per second with a spell in each
  hand, 5 with one.
- Bending the world: B thorns (15 damage to attackers while an Alteration armor spell is on you);
  B Mastery thorns for allies, 20% spell absorption (vanilla AbsorbChance).
- Ice cream prank A Mastery: Illusion on allies gives Courage, on enemies Dread (Confidence -1), 30 s.
- New script WAY_ChainAuras (third on the player alias): Fire and flame B heal per burning enemy,
  One with the snow B frost atronach at fight start, Heart and soul Stamina/Magicka while casting
  Restoration, Dragon tongue A Speech XP per word, Born to sneak Masteries burst/vanish on crouch,
  Useful lockpick detection (WAY_LockpickingGlobal in the perk's condition) and invisibility.
- Checker: auras apply the right spell, reach only hostiles, are in a perk; WAY_ChainAuras' spells,
  numbers and wiring; GetGlobalValue and IsHostileToActor allowed in conditions.

Testing: `notes/stage4-testing.md`.
