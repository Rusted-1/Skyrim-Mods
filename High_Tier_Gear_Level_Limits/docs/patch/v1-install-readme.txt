High Tier Gear Level Limits  v1.0  (2026-12-19)
================================================

Stops endgame armor and weapons from showing up on low-level enemies. The
level checks use the ENEMY's level, not yours.

What it changes
---------------
1. NorthernGodArmorSpid_DISTR.ini  (replaces the copy from Northern God Armor - "Use this One")
   Bandit Chiefs only get the Northern God outfit at level 30 or higher.

2. Nites4thDaedricLord_DISTR.ini  (replaces the copy from Daedric Armor - SPID)
   The Daedric Lord outfit and the Xtudo Daedric dagger, sword and greatsword
   only go to bandits, reavers, Forsworn, vampires, cultists and mages at level
   45 or higher.
   Unchanged: Dremora (Daedric gear fits them) and Redoran Guards (allies).

3. NitesDremoraMarkynaz_DISTR.ini  (replaces the copy from Dremora Markynaz Armor - SPID)
   The Markynaz outfit only goes to bandits, reavers, Forsworn, vampires,
   vampire thralls and cultists at level 45 or higher. Dremora are unchanged.

4. High Tier Gear Level Limits.esp  (ESL-flagged, uses no plugin slot)
   The two AR 36 Legendary Alpha Shields (Spiked and Spiked Metal, Daedric-
   shield strength) move from level 12 to level 32 in the six vanilla heavy
   shield lists, including the bandit boss list. The 28 AR 26 shields stay at
   level 12 (Dwarven-shield strength). Nothing else in those lists is changed.
   Requires: Legendary Alpha Shields.esp.

Not included: Deadly Wenches. Its "Ebony" vampire pieces are flagged
non-playable, so they can never be looted. They are only how those vampires
look.

Install (Vortex)
----------------
1. Add the zip with "Install From File" and enable it.
2. Vortex will report file conflicts for the three _DISTR.ini files. Set this
   mod to load AFTER:
     - Northern God Armor ("Use this One")
     - Daedric Armor - SPID
     - Dremora Markynaz Armor - SPID
   Then deploy.
3. Enable High Tier Gear Level Limits.esp. It must load after Legendary Alpha
   Shields.esp (its master, so LOOT places it automatically). It must also load
   after any later mod that edits the vanilla heavy shield lists.
   If you build a Bashed Patch or a Synthesis leveled-list patch later, include
   this plugin in it.

Notes
-----
- Enemies that already spawned in your save may keep what they have. Newly
  spawned enemies, and areas that respawn, follow the new limits.
- If one of the three SPID mods updates, its new _DISTR.ini replaces this one.
  Reapply the patch (or ask for a rebuild) after updating any of them.
- To uninstall, disable the mod in Vortex. The original files come back.

Built from: Legendary Alpha Shields 1.4 (Xtudo patches), Daedric Armor - SPID 2.0,
Dremora Markynaz Armor - SPID 2.0, Northern God Armor SPID ("Use this One") 1.0.
