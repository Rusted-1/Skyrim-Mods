# v0.10.0 – Good moments: starting bonuses (Stage 4 step 1)

34 of the 35 Good moments now give their starting bonus (Born to smith waits for DLL research).
Four are fully built ("Active"): The runaway atronach, Lost in a Dwemer factory, Joining the
Vigilants, Around the world. The rest are "Partly active" until their goals, chain perks, powers and
research parts are built (Stage 4 steps 2-5).

- Perks: damage to/from dragons, the undead, daedra and vampires; bows, unarmed, shock/frost/fire,
  shouts, Illusion/Alteration/healing/daedra-summon costs and strength; prices; detection;
  lockpicking; potions; smithing and heavy armor; one extra Apprentice-or-lower daedra summon.
- Abilities: fire/frost/shock resistance, Stamina, Magicka, carry weight, swim/sneak/combat speed,
  shout recharge, +15 armor in a full Dwemer set (WornApparelHasKeywordCount, like Matching Set).
- Melee swing speed (WeaponSpeedMult) in a fixed order so several sources and the Snapped bowstring
  injury add up instead of doubling.
- Hit spells: Arrow through the window 8% knockdown (4 s paralysis); Rage against the dead 10%
  cleansing light (5 fire damage/s for 10 s, Fire Resistance).
- Scripts: Dwemer constructs become allies (DwarvenAutomatonFaction.SetAlly(PlayerFaction)); Foxy's
  calm cloak for foxes, rabbits, chickens and goats; summon boosts by kind (Kinship: undead and raised
  dead; One with the snow: frost atronachs); extra vampire dust; more lockpicks and ingredients found.
- Vanilla spells given if unknown: Banish Daedra (Joining the Vigilants), Magelight (Bending the world).
- WhoAreYou.dll 0.10.0: casting speed per school (SetSchoolCastSpeed: The ice cream prank) and
  double harvests (SetHarvestDouble: The ingredient hunter).
- MCM: new page "Testing: Good moments" (add any built Good moment; Reset removes them).

Testing: `notes/stage4-testing.md`.
