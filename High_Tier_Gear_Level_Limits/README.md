# High Tier Gear Level Limits

Backup of my patch that stops endgame armor and weapons from showing up on low-level enemies in my load
order. The level limits use the **enemy's** level, not the player's.

| Gear | Before | After |
|---|---|---|
| Northern God Armor (Bandit Chiefs, SPID) | any level, 50% male / 10% female | level 30+ |
| Nite's Daedric Lord outfit + Xtudo Daedric dagger, sword, greatsword (bandits, reavers, Forsworn, vampires, cultists, mages) | any level | level 45+ |
| Nite's Markynaz outfit (same groups + vampire thralls) | any level | level 45+ |
| Legendary Alpha Shields: Spiked and Spiked Metal (AR 36) in 6 vanilla heavy-shield lists | level 12 | level 32 |

Dremora and Redoran Guard rules are unchanged. The 28 AR 26 Alpha Shields stay at level 12.

**This folder holds no installer.** All four shipped files are edited copies of other authors' work: three
SPID `_DISTR.ini` files and a copy of Legendary Alpha Shields' list records. The repo only holds my own work,
so it keeps the scripts that rebuild them from the installed originals.

## Mods it needs
| Mod | File |
|---|---|
| Northern God Armor SPID ("Use this One", Nexus 71043) | `NorthernGodArmorSpid_DISTR.ini`, `NorthernGodArmorSPID.esp` |
| Daedric Armor - SPID 2.0 (Nexus 123697) | `Nites4thDaedricLord_DISTR.ini` |
| Dremora Markynaz Armor - SPID 2.0 (Nexus 122761) | `NitesDremoraMarkynaz_DISTR.ini` |
| Legendary Alpha Shields 1.4, Xtudo's patches (Nexus 79895) | `Legendary Alpha Shields.esp` |
| Spell Perk Item Distributor | |

## Rebuild
Run from `tools/`, with the original SPID files deployed (not this patch's copies):
```
mkdir out
py -I build_spid.py   "<Skyrim>\Data" out
py -I build_plugin.py "<Skyrim>\Data" out
py -I check_patch.py  "<Skyrim>\Data" out "%LOCALAPPDATA%\Skyrim Special Edition\plugins.txt"
```
`check_patch.py` must print `ALL CHECKS PASSED`. Zip the contents of `out` with
`docs/patch/v1-install-readme.txt` as `Docs/High Tier Gear Level Limits/README.txt`.

## Install and load order
Install through Vortex. Set the mod to load **after** the three SPID mods (file conflicts), and load
`High Tier Gear Level Limits.esp` (ESL) after `Legendary Alpha Shields.esp`.

## Status
1.0 (2026-12-19). Installed and deployed byte for byte; verified at file level. **In-game test pending.**

Known since install: LOOT now loads `Armor Variants Expansion - Lawless Patch.esp` after Legendary Alpha Shields.
That plugin wins `LItemBanditBossShield` and has no Alpha Shields in it at all. Bandit bosses therefore get no Alpha
Shields, and this patch's copy of that one list has no effect. The other five lists still work as intended.
