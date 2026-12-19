# 01 – Which armor mods never reach leveled lists (2026-12-19)

All 80 armor plugins in the load order were scanned for every way armor reaches NPCs and loot:
- nested leveled lists, plus SkyPatcher add/remove;
- NPC outfits and inventories;
- containers;
- SPID Item / Outfit / DeathItem rules;
- SkyPatcher outfit, NPC and container rules;
- Base Object Swapper swaps;
- loose scripts that call `LeveledItem.AddForm`.

Totals: 41 reach leveled lists (Immersive Armors and Nirn Necessities do it by script), 26 only reach specific
NPCs, and 13 aren't handed out at all.

The three mods in this patch, before it:
- **Cloaks & Capes** (25 pieces): 1 in a leveled list (the Stormcloak cloak). Guard, Dawnguard, College and Dark
  Brotherhood cloaks are worn by those NPCs through outfit edits. The generic capes and fur cloaks sat only in its
  own lists, used by a few bandit-boss outfits.
- **Tail Armors** (21 tails, light and heavy, slot 40, AR 2-9): only the Wolf tail, in the Companions set.
  The ARMA races are ArgonianRace, KhajiitRace, ArgonianRaceVampire and KhajiitRaceVampire only.
- **Fashions of the Huntsmen** (43 pieces): only given to hunters through RMB SPID. None were in loot, merchant
  or enemy lists. Cuirasses are AR 20 (Colonial), 26 (leather sets) or 32 (Cyrodiilic studded, Bretonic);
  boots and gauntlets AR 6-10; helmets AR 12-14.
