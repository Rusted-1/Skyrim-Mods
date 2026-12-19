# 01 – Why low-level bandits had Daedric and Northern God armor (2026-12-19)

Scan of every NPC, outfit, leveled list, SPID, SkyPatcher and Base Object Swapper rule in the load order,
compared against vanilla tier levels (light: hide 1, leather 6-8, elven 12, scaled 19, glass 36, dragonscale 46;
heavy: iron 1, steel 6, dwarven 12, steel plate 18, orcish 25, ebony 32, dragonplate 40, daedric 48).

## Real problems
- **SPID files with no level filter** (4th field `NONE`):
  - `NorthernGodArmorSpid_DISTR.ini`: Bandit Chief, 50% male / 10% female.
  - `Nites4thDaedricLord_DISTR.ini`: 68 outfit rules + 168 weapon rules for bandits, reavers, Forsworn, vampires, cultists, mages.
  - `NitesDremoraMarkynaz_DISTR.ini`: 33 outfit rules, same groups + vampire thralls.
- **Legendary Alpha Shields** puts Spiked / Spiked Metal (AR 36, Daedric-shield strength) at level 12 in six
  vanilla heavy-shield lists, including `LItemBanditBossShield`, which reached 104 NPC types.

## Not a problem after all
- **Deadly Wenches**: its vampire "Ebony" pieces (DW_ArmorEbony*, AR 43 cuirass) at level 1 are flagged
  **non-playable** (record flag 0x4). They can never be looted; they only change how those vampires look.
  Raising their level would leave low-level vampires half-dressed, so they're left alone.
- Dremora in Daedric gear, and quest-world enemies, are intended.

## Smaller issues found, not patched
Sexy Riekling circlet, the 1FS steel helmet (AR 17), King of the Murkmire, S&S/CC bandit armor, and RFM steel
weapons that hit at Glass damage through SkyPatcher.
