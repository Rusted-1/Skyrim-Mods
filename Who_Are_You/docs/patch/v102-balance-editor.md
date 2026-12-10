# v0.38.0 – the balance editor

Nothing in the game changes in this version: every number is the same as in 0.37.0 (the rebuilt plugins and
`options.json` are byte-for-byte the same). What changes is where the numbers live.

- **`tools/balance.json`**: every percentage the player reads (426) and every kill count or goal (90 — the fears'
  overcome and conquer counts, the Good chains' milestones) is in this one file. The build takes them from there
  for the effects and for the texts (`tools/balance.py`: `N('key')` for the game, `T('...{key}%...')` for a text,
  `{key*2}` and `{=...}` for numbers worked out from others).
- **`docs/Balance_Editor.html`** (made by `tools/build_balance_page.py`): every number as a box inside the
  sentences the player reads, grouped like the creator (each option, then its perks and Mastery parts), with
  search, "only my changes", undo, and "Copy my changes". Whole numbers only; a chance stops at 100 and a "less"
  or "slower" at 90 (45 where a single race doubles it).
- **Old saves:** a save keeps every script property's value from the day it was made, so the new
  `WAY_Balance` script (written by the build) holds the numbers, and `LoadBalance` gives them to
  WAY_PlayerAlias, WAY_GoodChains, WAY_ChainAuras and WAY_Army again on every load: the fears' counts, the chain
  goals, the perk-choice texts and the scripts' chances. Numbers that were typed into the scripts (the alchemy,
  combat and smithing bonuses, the Conquered chances, the family modifiers) are now read from `WAY_Balance`.
  Perk and spell strengths come from the plugins as before (a moment you already have needs "Reset my story").
- **Checks:** `simulate_creator.py` compares with the balance file instead of today's numbers (it passes with
  every number one higher, `WAY_BALANCE_PROBE=shift`), and checks every number is used by the game and shown to
  the player. `tools/check_balance.py` finds any percentage or goal still typed into a text, and any saved
  script property the balance changes that isn't given again on load.
- Boethiah's kill experience (3% of a level) left the balance file: its description says "a little experience",
  so the player never sees the number. Kinship with the dead's first perk choice now works out its "1.5 times as
  long" from the 50% in the perk.
