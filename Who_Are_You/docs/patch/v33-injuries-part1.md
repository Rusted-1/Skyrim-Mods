# v0.9.0 – Injuries and Losses, part 1 (Stage 3 step 3)

Rusted-1 answered the spec (2026-12-06, `docs/design/stage3-injuries-spec.md`, "Decisions"). This
build has the always-on and place-based parts of 12 of the 15 injuries and losses; the moment parts
(eating, crafting, shouting, casting, harvesting, jumping, catching fire, sun damage) are part 2.

- Abilities with Active Effects texts: Damaged Lungs, Broken Ribs, Forge Burns, Sun Allergy, Can't
  Swim, Bad Legs, Cut Fingers, Magic Sickness, Botched Alchemy, Brain Damage, Foxy's Memory, Dwemer
  Dread. Not yet: Ate the alchemist's shop, A weak stomach, The Fus mishap (moments only).
- New hidden effects: Stamina regeneration and carry weight down, and WeaponSpeedMult (as vanilla
  Quick Shot and Dual Flurry use it: 0.85 = 15% slower; with one of those boosts on, -0.15 instead).
- Conditions: direct sunlight = vanilla vampires' check (daytime, outdoors, not Sovngarde) + clear or
  cloudy weather; rain = outdoors and raining, not swimming; swimming (50% slower, Rusted-1: "greatly
  slow the player"); a Dwemer ruin = indoors + `WAY_InDwemerRuin` (set on location change) + a
  follower or an animal companion.
- Perks: Smithing learning -25%, all skills 1.5x slower, prices 25% worse, 5% more damage from sneak
  and power attacks, potions you make 25% weaker, spells 50% dearer, 5% less damage to small animals
  and with weapons and bows. Persuasion 25% harder is the existing persuasion script.
- Falmer conquered: 1.5 m instead of 3 m (Rusted-1).
- MCM Testing page: an "Injuries and losses" section (add any or all; Reset removes them).
- `tools/simulate_creator.py` checks options, statuses, abilities, carriers, globals and the page.

Testing: `notes/stage3-testing.md` (0.9.0).
