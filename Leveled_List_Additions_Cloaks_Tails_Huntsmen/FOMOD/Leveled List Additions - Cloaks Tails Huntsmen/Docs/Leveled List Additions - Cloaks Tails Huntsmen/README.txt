Leveled List Additions - Cloaks Tails Huntsmen  v1.0  (2026-12-19)
==================================================================

Adds the armor from three mods to the game's leveled lists. Before this patch,
the game almost never handed these pieces out:
  - Fashions of the Huntsmen (all 43 pieces)
  - Cloaks & Capes (the 13 generic capes and fur cloaks)
  - Tail Armors (20 tails, beast races only)

Requires: Cloaks & Capes, Tail Armors, Fashions of the Huntsmen, SkyPatcher,
Spell Perk Item Distributor (SPID). All five are already in your load order.

Files
-----
LLA_CloaksTailsHuntsmen.esp  (ESL-flagged, uses no plugin slot)
    Only new sublists (one random piece each). It changes no existing record,
    so it can't conflict with other leveled-list mods.
SKSE\Plugins\SkyPatcher\leveledList\LLA_CloaksTailsHuntsmen.ini
    Adds the sublists to the vanilla lists while the game loads.
LLA_CloaksTailsHuntsmen_DISTR.ini  (SPID)
    Hands out the tail armor.

Fashions of the Huntsmen
------------------------
Each piece is grouped with the vanilla armor it matches:
  Hide tier     Colonial Militia cuirass, boots, gloves
  Leather tier  Bretonic (trimmed), Altmeri, Valenwood, Khajiiti, Orcish, Atmoran,
                Fletcher cuirasses; all leather boots, gauntlets, hoods, hats, helmets
  Scaled tier   Cyrodiilic Studded cuirasses, Bretonic Leather cuirass, Cyrodiilic gauntlets
Each group appears wherever the matching vanilla piece appears, at the same
levels and as often. As a group, Huntsmen leather is as common as vanilla
leather, Huntsmen hide as vanilla hide, and so on:
  - dungeon loot and enemy gear (LItemArmor*Light)
  - blacksmiths (LItemArmor*LightBlacksmith)
  - general stores (LItemArmor*LightTown)
  - bandits (LItemBanditCuirass / Boots / Gauntlets50 / Helmet50)

Cloaks & Capes
--------------
The 7 linen capes, the leather cape and the 5 fur cloaks are now sold by
clothing merchants (Radiant Raiment, and general stores' clothing stock).
Guard, Dawnguard, College and Dark Brotherhood cloaks are left alone. The mod
already puts them on those NPCs.

Tail Armors (beast races only)
------------------------------
Only Argonian and Khajiit NPCs get tails, including vampire Argonians and
Khajiit. Every SPID rule needs a faction AND one of those four races. Tail
Armors' own models only fit those four races too.
  Bandits       50%  fur tail sleeve, or a material tail by the NPC's level
  Hold guards   50%  hide / fur / iron, then leather / steel from level 6
  Stormcloaks   50%  same as guards
  Imperials     50%  Imperial light or heavy tail
  Forsworn      50%  Forsworn tail
  Blades       100%  Blades tail
Material tails start at the same level as the vanilla armor: hide/iron 1,
leather/steel 6, elven/dwarven 12, steel plate 18, scaled 19, orcish 25,
ebony 32, glass 36, dragonplate 40, dragonscale 46, daedric 48.
The Wolf tail stays in the Companions armor set, as Tail Armors set it up.
The Falmer tail is not handed out: Falmer aren't a beast race.
You can still craft any tail yourself.

Install (Vortex)
----------------
1. Add the zip with "Install From File", enable it and deploy.
2. Enable LLA_CloaksTailsHuntsmen.esp. LOOT puts it after its three masters.
No file conflicts are expected.

Notes
-----
- New loot, new merchant restocks and newly spawned enemies use the new lists.
  NPCs that already spawned in your save keep what they have.
- Tail armor and Cloaks & Capes cloaks both use body slot 40. A beast-race
  guard who wears a cloak may switch to the tail when it is better armor.
- Uninstall: disable the mod. Items already in your save stay where they are.
