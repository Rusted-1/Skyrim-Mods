# v1 design (2026-12-19)

- **No overrides.** The ESL plugin holds only new LVLI records (IDs 0x800-0x80F, form version 44, flags
  "calculate from all levels" + "each item", entries sorted by level). Injection happens through SkyPatcher at
  runtime, so other mods' edits to the vanilla lists survive (my order has no Bashed patch).
- **Huntsmen odds = vanilla odds.** Each sublist is added at every level, and as many times, as its vanilla match
  appears in that list:
  - Hide tier matches ArmorHide*.
  - Leather tier matches ArmorLeather*.
  - Scaled tier matches ArmorScaledCuirass / SublistScaledCuirassVariants / ArmorScaledGauntlets.

  Target lists: LItemArmor{Cuirass,Boots,Gauntlets,Helmet}Light, their Blacksmith and Town versions,
  LItemBanditCuirass, LItemBanditBoots, LItemBanditGauntlets50 and LItemBanditHelmet50.
- **Cloaks**: one pick-one sublist of 13 generic capes and cloaks, added once to LItemClothesAll (Radiant
  Raiment, a "use all" list, so one cloak per restock) and once to LItemClothesRegular (general stores' clothing).
- **Tails**: leveled lists can't filter by race, so SPID gives tail sublists as items. Each rule is a faction
  AND one of the four beast races (`0x1BCC0~Skyrim.esm+0x13740~Skyrim.esm,...`, the syntax Colovian Prince uses).
  - Material tail levels follow vanilla: hide/iron 1, leather/steel 6, elven/dwarven 12, steel plate 18,
    scaled 19, orcish 25, ebony 32, glass 36, dragonplate 40, dragonscale 46, daedric 48.
  - Chances (picked by me): 50% for bandits, Forsworn, guards, Stormcloaks and Imperials; 100% for Blades.
  - Not handed out: the Wolf tail (already in the Companions set) and the Falmer tail (Falmer aren't a beast race).
- **Known side effect**: tails and Cloaks & Capes cloaks share slot 40. A beast-race guard who wears a cloak may
  switch to the tail.
