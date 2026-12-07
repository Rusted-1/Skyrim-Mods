# v0.17.2 – Summon Foxy and Friend-onach get your Conjuration perks too

Rusted-1 (2026-12-07), asked whether Foxy and the Friend-onach should get the same treatment as Bone Ship:
"Yes, do both".

## What changed
- `WAY_PlayerAlias.PerkSummon(summon, spell)`: the summon's time is its record's 60 s after the
  player's duration perks (`WAY_Native.GetPerkSpellDuration`, the game's own perk function, so vanilla,
  Ordinator and this mod's perks all count), then this mod's summon boosts that fit it
  (`BoostSummon`). Returns the time, which the log line for each cast now ends with.
- Foxy: after his Health is set. Friend-onach: after its Stamina-based Health and Variable09 are set,
  so a boost that adds a % of Health adds it to that.
- Their effects keep the keywords they copied from vanilla (Conjure Familiar: MagicSummonFamiliar;
  Conjure Flame Atronach: MagicSummonFire), so familiar / fire-atronach perks see them as such.
- Raised-undead perks (Dark Souls and the like) stay Bone Ship's only: neither is undead.
- New properties `FoxySpell`, `FriendOnachSpell`.

## Which boosts reach them
- Foxy: the conquered-fear boosts that work on every summon.
- Friend-onach (a daedra): those, plus Scamps for chores A / A Mastery.

## Checker
- Both properties wired; PerkSummon asks for the duration, sets the lifetime and boosts; Foxy and
  the Friend-onach go through it, the Friend-onach after its Health is set.

DLL 0.17.2 (version only). Testing: `notes/stage4-testing.md`.
