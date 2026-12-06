# v0.8.0 – The Conquered perks (Stage 3 step 2)

Rusted-1 (2026-12-06): "Alright start step 2 then." The "now" parts of the 12 Conquered perks
(`docs/design/stage3-fears-spec.md`, "Conquered perks: now / later"); the "later" parts come in Stage 5.

- At a fear's Conquered number (the total, e.g. 75 bandits) the notification "Fear conquered:
  bandits." and the fear's **Conquered ability**, added by `WAY_PlayerAlias.Conquer` (never by the
  creator, so it isn't in `options.json`). Its carrier shows the text under Active Effects; the
  Hidden Bonuses patch covers it. Wolves, bears and werewolves: the notification only for now.
- What's in: bandits (10% faster and 10% more damage while fighting them, 50% more gold and gems in
  a bandit-camp chest the first time it's opened), the Falmer (no detection while you sneak more
  than 3 m away, 10% more damage, their poison 10% weaker), caves (10% faster, +20 Stamina and
  Magicka inside), spiders (frostbite venom does nothing, 10% less damage from them), daedra (one
  more summon, 20% more damage, daedra summoning 15% cheaper, summons 10% tougher and 5% faster),
  vampires (10% more damage), magic users (+20 Magicka, spells 5% stronger and 20% cheaper), the
  undead (one more summon, undead summoning 15% cheaper and twice as fast, summons 10% stronger and
  tougher), the Forsworn (15% faster while fighting, 10% more damage, 10% less taken, their armor
  15% weaker).
- How: perks like vanilla's (Twin Souls' entry point for the extra summon, "add 1" after its
  "set 2"; Bone Breaker's for armor; Stealth's for detection, with GetDistance to the player). Your
  summons get an ability when the watcher cloak reaches them; `WhoAreYou.dll` tells Papyrus whose
  summon it is (`IsPlayerSummon`), adds the bandit-chest gold and gems (`SetBanditLootBonus`) and
  speeds up undead summoning spells (`SetSummonCastSpeed`).
- The "while fighting them" globals now also run for a conquered fear (bandits, Forsworn).
- The fear options Trapped in a cave and The melted magician are now **Active** (nothing left for
  later); the others stay "Partly active".
- MCM: a conquered fear's row says **Conquered**; Active bonuses says "Fear: X (conquered)". New
  testing tool per fear: **Jump to N** (sets the count to the next number).
- Confirmed by Rusted-1 (2026-12-06): 50% more gold and gems; "summoning spells 15% cheaper" means the
  daedra ones; spiders' "venom three times more powerful" moves to Stage 5 with the venom bottles.
- `tools/simulate_creator.py` checks all of it.

Testing: `notes/stage3-testing.md` (0.8.0).
