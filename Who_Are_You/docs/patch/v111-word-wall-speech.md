# v111 - 1.0.2: Speech experience from word walls

Reading the dragon tongue's starting bonus promised Speech experience from word walls, but only its first perk had it.

- **Starting bonus**: every Word of Power you learn from a wall gives 5% of a Speech level. The first perk gives 25%
  *instead* (the design's "5x"), not on top.
- **The number**: `good_reading_the_dragon_tongue.word_xp` in `tools/balance.json` (5: picked). The perk is always five
  times it, and both reach existing saves.
- **Existing characters get it**: the script asks whether the story has the moment, so nothing has to be rewritten.
- **The event**: `WAY_ChainAuras` and `WAY_GoodChains` sit on the same alias and could each switch the "statistic changed"
  event off for the other. Neither does so any more while the story has this moment.
- **"Testing: Good chains" page**: "Dragon Tongue: learn a Word of Power". `WhoAreYou.log` names the percentage each time.
- `simulate_creator.py` checks all of the above. Not tested in game yet: `notes/release-1.0-testing.md`, section E.
