# v0.5.0 – faster spellcasting: the mod's own SKSE plugin

**Hagraven** (5%) and **Inspired by a wizard** (2%) now make the player's spells charge faster.
They were the last "casting speed: plugin" parts of Stage 2 (decision 4 in the bonus spec).

## How
- `Plugin/` is a new SKSE plugin, `WhoAreYou.dll`, built with CommonLibSSE-NG 19.0.0. One DLL
  works on SE 1.5.97 and AE (tested build target: 1.6.1170) through Address Library.
- It replaces slot 0x14 of `ActorMagicCaster`'s virtual table, `SetCastingTimerForCharge`. Skyrim's
  own function runs first. Then, only when the caster is the player, the source is a hand and the
  item is a spell, `castingTimer` is divided by (1 + bonus). NPCs, shouts, powers, scrolls and staffs
  are untouched. Exit-9B's Constellations and SeaSparrowOG's Armillary hook the same function.
  Research and reasoning: `docs/design/casting-speed-plugin.md`.
- New Papyrus script `WAY_Native` (native `SetCastSpeed` / `GetCastSpeed`, plus `Loaded()`).
  `WAY_PlayerAlias` handles a new script bonus, `cast_speed`. It sends the total on every save load,
  when the story is written and on Reset (the plugin forgets it before each load).
- The plugin logs one line per player cast with the charge time before and after, so the in-game
  test doesn't need a stopwatch.
- Without the DLL nothing breaks: the MCM says the two choices are "Partly active" and names the
  missing plugin.
- Active Effects: Hagraven gets a "Hagraven's Quickness" line. Inspired by a wizard's "Wizard's
  Example" perk text now mentions the 2%.
- `tools/simulate_creator.py` checks the numbers, that `WAY_Native`'s natives match the plugin's
  registered functions, and that the alias resends the bonus on load.
- `tools/package.py` builds the FOMOD zip (it used to be a one-off command).

## License
The plugin is GPL-3.0-or-later because CommonLibSSE-NG is. The package ships the license and a
pointer to this source next to the DLL. The rest of the mod isn't affected.

## New requirement
Address Library for SKSE Plugins.
