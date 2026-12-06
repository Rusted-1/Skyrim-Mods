# v0.7.1 – Kidnapped by necromancers: you can't fill soul gems

Rusted-1's rule (2026-12-06): while you fear the undead you **can't fill** soul gems, but filled gems
you find, buy or are given still work. 0.7.0 got this wrong: Skyrim fills Petty to Greater gems
(and Azura's Star) by attaching a soul to the same item, which 0.7.0 couldn't see, and it emptied
filled gems from quests or the console. Research and plan: `docs/design/soul-trap-block-plan.md`.

- **WhoAreYou.dll 0.7.1** hooks the jump inside Papyrus `Actor.TrapSoul` that leads to the game's
  `Actor::TrapSoul` (Address Library 53948/54772 +0x6 → 37863/38818, IDs from YASTM, MIT). While the
  fear is on and the player is the caster it returns "no soul trapped" and sends the mod event
  `WAY_SoulTrapBlocked`; otherwise it calls whatever the jump pointed to, so the game and soul trap
  mods that replace `Actor::TrapSoul` run unchanged. It checks the code before patching and logs
  instead of patching if it isn't the expected jump. New natives: `WAY_Native.SetSoulTrapBlocked`,
  `WAY_Native.SoulTrapBlockWorks`.
- **Script-based soul trap mods (GIST)** fill gems by swapping an empty gem for a filled one
  themselves. `WAY_PlayerAlias` undoes that swap: a filled gem arriving with no source within
  2 seconds of a soul gem leaving with no destination. Filled gems from chests, shops, quests or the
  console aren't a swap, so they stay filled. The 0.7.0 filled-gem list is gone.
- One message, "You can't bring yourself to keep the soul.", even when GIST tries a star and a gem.
- `tools/simulate_creator.py` checks the hook IDs, that the fear state reaches the DLL (load,
  overcome, reset) and that the DLL is newer than its source.

Testing: `notes/stage3-testing.md` (0.7.1).
