# v0.12.0 – Good chains: the perks, part 1 (Stage 4 step 3a)

Choosing a perk and reaching its Mastery now give it. Each part is an ability the chain script adds
(shown in Magic > Active Effects with its name and text); Masteries add to the chosen perk.

- 62 perk parts across the 24 chains: damage, armor penetration, spell cost/strength/duration by
  element and school, potion and poison strength, detection, lockpicking, carry weight, Magicka and
  Stamina (and their regeneration), shout recharge, frost resistance, sneaking and unarmed speed,
  summon limit, on-hit paralysis/knockdown/slow (hit spells; the slow is vanilla FrostSlowFFContact).
- Existing script bonuses reused: summon boosts (Kinship A, Scamps A/AM), double harvests and more
  ingredients, faster casting, Illusion casting speed, more vampire dust.
- `bonuses.CHAIN_LATER` lists what each part still lacks (new scripts in step 3b, powers in step 4,
  research in step 5); the MCM shows it when you highlight the moment.
- Reset removes every chain ability; loading a save gives perks a chain already earned.
- Checker: every perk part is built or listed as still to come; abilities wired; Reset removes them.

Testing: `notes/stage4-testing.md`.
