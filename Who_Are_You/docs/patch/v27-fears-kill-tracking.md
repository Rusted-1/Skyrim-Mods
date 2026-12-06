# v0.7.0 – Fears and kill tracking (Stage 3 step 1)

Stage 3 starts. Spec and decisions: `docs/design/stage3-fears-spec.md`.

- **All 12 fears have their penalty.** Damage and poison through the fear's perk; the stat
  penalties through hidden effects that switch on only while one of "them" is fighting you
  (Falmer, wolves) or while you are indoors in a cave, dungeon, mine or crypt (Trapped in a cave).
- **The penalties a perk can't do** are in `WAY_PlayerAlias`: half the gold, gems, potions,
  ingredients, arrows and soul gems from bandit bodies and bandit-camp containers (never weapons,
  armor, notes or keys); bear pelts and claws go back on the bear; atronach and Dremora spells
  can't be equipped; soul gems don't fill (including Molag Bal's soul trap) while you fear the undead.
- **Kill tracking.** Only the player's own kills count, from the moment the story is written.
  Necromancers count 2 toward Kidnapped by necromancers. "Magic users" are people who fight with
  Destruction or Conjuration spells, and Hagravens. Trapped in a cave counts Skyrim's own
  "Dungeons Cleared" stat. The Dawnguard and Dragonborn creatures count when those DLCs are loaded.
- **Overcoming** removes the fear's whole ability, with "You have overcome your fear of …".
  Kills keep counting toward the Conquered number (the Conquered perks are step 2).
- **MCM:** a new "Your fears" section shows each fear's count ("Bandits killed 12 / 25", then
  "Overcome, 30 / 75"), and Active bonuses marks an overcome fear "(overcome)".
- `WAY_WatchEffect` tells the alias when a nearby enemy starts fighting the player; the alias
  checks every 2 seconds until the fight ends and sets the "fighting them" globals.
- Tools: array script properties (`tools/esp.py`); the fear table, match forms and row labels in
  `tools/bonuses.py`; `tools/simulate_creator.py` reads array properties and checks the fears
  (arrays match the table, abilities and globals wired, the script hooks present).

Testing: `notes/stage3-testing.md`.
