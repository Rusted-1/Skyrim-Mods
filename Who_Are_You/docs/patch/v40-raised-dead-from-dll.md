# v0.11.3 – Raised dead counted from the DLL

- Rusted-1's test of 0.11.2: raised dead still didn't count (with or without Practical Necromancy).
  Cause: the watcher cloak tells the script about an actor once, when it first reaches it, and skips
  the dead. A corpse you raise was reached while it was alive, so it was never reported again.
- WhoAreYou.dll 0.11.3: new read-only native `GetPlayerSummons()` returns every actor the player
  commands (the player's process list `commandedActors`): summons and raised dead, from any mod that
  uses Skyrim's summoning. No hook.
- WAY_GoodChains: a second after every cast (spell, scroll or staff) it reads that list and counts
  each new undead / raised corpse (Kinship with the dead) or daedra (Scamps for chores) once. The
  watcher path stays as well.
- Each summon seen writes "Summon seen: <name> (<kind>)" to WhoAreYou.log, for testing.
- Checker: array return types in WAY_Native are read correctly.

Testing: `notes/stage4-testing.md`.
