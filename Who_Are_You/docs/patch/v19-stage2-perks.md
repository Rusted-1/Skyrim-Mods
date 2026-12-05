# v0.3.0 – Stage 2 step 2: perks

## What's built
**73 perks**, modelled on vanilla perks: Overdraw, Armsman, Barbarian, Augmented Flames, Haggling,
Allure, Intimidation, Agile Defender, Juggernaut, Shield Wall, Light Fingers, Stealth, Alchemist,
Poisoner, Regeneration, Soul Squeezer, the smithing perks, Conditioning, the standing stones (skill
rate) and Ileth vs Dragons. They cover:
- **Bloodlines:** fire/frost spells, shouts, unarmed, melee, bows, power attacks, damage to the
  opposite/same sex, dragons/daedra/undead/animals/bandits and Forsworn, prices, intimidation,
  skill rates, poisons, pickpocketing/lockpicking, the Vampire Lord's drain on melee hits, and
  Werebear's 5% less damage.
- **Births, homelands and youth:** armor ratings, blocking, detection, prices, two-handed,
  animals, armor weight, pickpocketing, potions, spell cost, healing, smithing and soul gems.
- **Family tree:** Orsimer (heavy armor and smithing) and Khajiit (unarmed). They use the same
  2% + generation math. The script sets the perk's multiplier with SKSE `SetNthEntryValue` and
  sets it again on every load.
- **Attraction** (prices) and **prejudice** (damage dealt and taken, intimidation, prices), for
  all 13 groups and races.
- Nocturnal and Elsweyr: faster while sneaking. Speed effects that switch on and off carry a
  hidden carry-weight nudge, so the speed applies at once.

## How it's built
- Each perk rides on a "carrier" effect inside the choice's ability. The carrier is a copy of
  vanilla `NN01PerkEffect`, which applies a perk at DATA+0x88, made a Script-archetype effect.
  The perk shows under Active Effects, and the Hide option covers it.
- Conditions use vanilla's function numbers, read from Skyrim.esm with the new
  `tools/perk_dump.py`.
- OR groups end with AND, as vanilla's do.

## Where Skyrim differs from the text
These are listed in `docs/design/stage2-bonus-spec.md`. In short:
- Persuasion becomes a script in step 3.
- "Less damage from X" covers weapons only, except dragon breath.
- NPCs have no bounties, so Jyggalag covers bandits and the Forsworn.
- Perk bonuses multiply, so +5% and +5% give +10.25%.

## Verification
`simulate_creator.py` now also checks the perks:
- every carrier points at a perk, and every perk is carried
- entries are closed properly
- condition functions are known, and their forms exist in Skyrim.esm
- no condition group ends with OR
- the hit spell exists
- the Hide patch hides every effect and is otherwise identical

All scripts compile, and the zip was compared file by file against its folder. SSEEdit and the
in-game test are pending (`notes/stage2-testing.md`).
