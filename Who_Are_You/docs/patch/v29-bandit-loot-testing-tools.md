# v0.7.2 – Bandit loot cut before you see it; MCM testing tools

0.7.1 passed in game on 2026-12-06 (all the fears work). Rusted-1: watching bandit loot vanish as you
pick it up is "super annoying", and testing should be easier and quicker.

**The bandit raid: the loot is cut before you see it**
- **Bodies:** when a bandit dies (whoever killed them), `WAY_WatchEffect.OnDying` calls
  `WAY_PlayerAlias.BanditBodyDied`, which waits half a second (so the gold they carry is on the
  body) and removes half of their gold, gems, potions, ingredients, arrows and soul gems.
- **Chests in bandit camps:** WhoAreYou.dll 0.7.2 watches activations (`TESActivateEvent`). The first
  time the player opens a container in a location with `LocTypeBanditCamp`, it fills the
  container's leveled lists and removes half of the same kinds of loot (never quest items, keys,
  notes, weapons or armor) before the container menu opens. Cut containers are kept in the plugin's
  save data (SKSE co-save, record `CUTS`), so a chest is never cut twice. New native:
  `WAY_Native.SetBanditLootCut(percent, campKeyword, gemKeyword)`, sent with the soul-trap block by
  `SendFearsToPlugin` on every load and fear change.
- The cut-on-pickup and its message are gone. Instead, entering a bandit camp shows "The raid comes
  back to you. You can't bring yourself to take it all." once per camp.

**Testing tools (MCM > Testing > Testing tools)**
- Per fear in the story: **Spawn** its enemies in front of you (bandits, Falmer, spiders, wolves, a
  bear, flame atronachs, vampires, a werewolf, fire mages, skeletons, Forsworn; low-level or
  leveled) and **Add 5 to the count**. Trapped in a cave's button goes to Swindler's Den instead.
- Learn Soul Trap + 5 soul gems (fear of the undead); learn Conjure Flame Atronach (fear of daedra).
- The table is `FEAR_TEST` in `tools/bonuses.py`; the checker checks every spawn is a Skyrim.esm NPC.

Testing: `notes/stage3-testing.md` (0.7.2, sections 0 and 3).
