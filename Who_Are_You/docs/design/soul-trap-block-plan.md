# Kidnapped by necromancers: blocking soul trapping (research, 2026-12-06)

Rusted-1's rule: while you fear the undead you **can't fill** soul gems, but filled gems you find, buy
or are given **still work**. 0.7.0 doesn't do this right; this is the plan to fix it.

## How soul gems get filled
- **Vanilla:** the soul trap effects (SoulTrapFFActor, EnchSoulTrapFFContact,
  EnchSoulTrapFFAimedArea and two dungeon ones) run `magicSoulTrapFXScript`, which calls
  `Actor.TrapSoul` → the game's `Actor::TrapSoul`. In Skyrim.esm only Grand and Black gems point to a
  separate "filled" item; Petty to Greater (and Azura's Star) keep the same item and get a soul
  attached, which Papyrus can't see or remove.
- **GIST (in Rusted-1's load order):** replaces `magicSoulTrapFXScript`. For normal gems it never calls
  `TrapSoul`: it removes the empty gem (`RemoveItem`, no container) and adds a filled one
  (`AddItem`, no source), including its own part-filled gems such as `ogsg_SoulGemLesserFilledPetty`.
  Only Azura's Star and the Black Star still go through `Player.TrapSoul`.
- **YASTM** (another soul trap mod, MIT license) replaces `Actor::TrapSoul` in its SKSE plugin.
  Address Library IDs: `Actor::TrapSoul` 37863 (SE 1.5.97) / 38818 (AE); the Papyrus wrapper
  `Actor.TrapSoul` 53948 / 54772, which jumps to `Actor::TrapSoul` at +0x6 (same in AE).

## The fix (two parts, both needed)
1. **WhoAreYou.dll:** hook the jump at +0x6 in the Papyrus `Actor.TrapSoul` wrapper. While the
   fear is on and the trapper is the player, return "no soul trapped"; otherwise call the game's
   own `Actor::TrapSoul` unchanged. Before patching, check that the bytes there are the expected
   jump to `Actor::TrapSoul` (as YASTM does); if not, log it and leave the game alone. The
   `Actor::TrapSoul` function itself isn't touched, so YASTM can still replace it. Papyrus turns the fear on
   and off through `WAY_Native`, like the casting speed. This covers vanilla soul trapping,
   Azura's Star and the Black Star with GIST, and any mod that calls `TrapSoul`.
2. **Papyrus, for script-based soul trap mods like GIST:** a soul gem with a soul that arrives with
   no source **at the same moment** as a soul gem leaves with no destination and no reference (the
   swap such mods do) is swapped back. Any filled gem counts (SKSE `GetSoulSize() > 0`), so GIST's
   part-filled gems are covered too. A filled gem from a quest or the console has no matching
   removal, so it stays filled.

0.7.0's current check (any filled Grand/Black gem with no source is emptied) goes away.
