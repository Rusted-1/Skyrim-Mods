# v0.11.2 – Summons counted by what appears

- Kinship with the dead and Scamps for chores now count a summon when the creature shows up, not by
  the spell. The watcher cloak sees every actor the player commands (WAY_Native.IsPlayerSummon):
  undead (ActorTypeUndead) or a raised corpse (it carries the raising spell's effect) count for
  Kinship, daedra (ActorTypeDaedra) for Scamps. Raised dead now count (Rusted-1's test of 0.11.1), and
  other mods' summons that use Skyrim's summoning count too.
- Each summon counts once (the last 32 are remembered). Scrolls and staffs count as well; the mod's
  own powers don't. Without WhoAreYou.dll the old count by spell is used.
- Scamps for chores now gets the watcher cloak.

Testing: `notes/stage4-testing.md`.
