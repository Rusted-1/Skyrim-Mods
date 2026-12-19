# Leveled List Additions – Cloaks, Tails, Huntsmen

Backup of my patch that puts three armor mods into the game's leveled lists. Before it, the game almost
never handed their pieces out:

- **Fashions of the Huntsmen**: all 43 pieces now appear in dungeon loot, enemy gear, blacksmiths, general
  stores and on bandits. Each piece sits next to the vanilla Hide, Leather or Scaled piece it matches, at the
  same levels and just as often.
- **Cloaks & Capes**: the 7 linen capes, the leather cape and the 5 fur cloaks are sold by clothing merchants.
  Guard and faction cloaks are left as the mod set them.
- **Tail Armors**: tails go only to Argonian and Khajiit NPCs (including vampire ones) who are bandits, Forsworn,
  hold guards, Stormcloaks, Imperial soldiers or Blades. Material tails follow the NPC's level.

All three files are my own records. The plugin adds new sublists only and overrides nothing, so it can't
drop other mods' leveled-list edits.

| File | What it does |
|---|---|
| `LLA_CloaksTailsHuntsmen.esp` | ESL-flagged, no plugin slot. 16 new pick-one sublists (9 Huntsmen, 1 cloaks, 6 tails). |
| `SKSE/Plugins/SkyPatcher/leveledList/LLA_CloaksTailsHuntsmen.ini` | Adds the Huntsmen sublists to 16 vanilla armor lists, and the cloak sublist to 2 clothing lists, while the game loads. |
| `LLA_CloaksTailsHuntsmen_DISTR.ini` | SPID: each tail rule needs a faction **and** one of the four beast races. |

## Mods it needs
| Mod | Plugin |
|---|---|
| Cloaks & Capes | `Cloaks&Capes.esp` |
| Tail Armors | `TailArmors.esp` |
| Fashions of the Huntsmen (RMB SPIDified version in my order) | `Fashions_Of_The_Huntsmen.esp` |
| SkyPatcher, Spell Perk Item Distributor | |

## Install
Zip the contents of `FOMOD/Leveled List Additions - Cloaks Tails Huntsmen/`. It's a plain Vortex package; there's
no fomod step. Install it through Vortex, deploy, and enable `LLA_CloaksTailsHuntsmen.esp`. LOOT places it after
its masters. No file conflicts are expected.

## Rebuild and check
From `tools/`:
```
py -I build.py "<Skyrim>\Data" "<output folder>"      (the output folder needs SKSE\Plugins\SkyPatcher\leveledList\)
py -I check.py "<Skyrim>\Data" "<output folder>" "%LOCALAPPDATA%\Skyrim Special Edition\plugins.txt"
```
`check.py` must print `ALL CHECKS PASSED`. It uses `armor_channels.py` and `armor_plugins.txt` to count each
vanilla list's entries, including other SkyPatcher additions, against the 255 limit.
Also here: `armor_channels.py` (every way an armor reaches the game), `ll_targets.py`, `ll_lost.py`.

## Status
1.0 (2026-12-19). Installed and deployed byte for byte; verified at file level (47 checks). **In-game test pending.**
