# v0.13.0 – Good chains: the perks, part 2 (Stage 4 step 3b, build 1: hits and kills)

The chain perks that react to a hit or a kill now work. WAY_GoodChains hears the player's hits through
the watcher (WAY_WatchEffect.OnHit -> `PlayerHit`) and kills through `CountKill` -> `KillReact`, and
casts its own spells on the enemy (Target Actor delivery, so `Spell.Cast` reaches them anywhere).

- Struck by lightning: A 10% paralysis on shock hits; Mastery drains 15 Magicka, 20% paralysis, 15%
  Shock Blast within 5 m, 2% outright kill (not dragons/essential), 5% of those raise a person as a
  zombie (vanilla Dread Zombie's Target Actor raise) or leave a storm atronach.
- One with the snow: A slows 15% on frost hits; A Mastery Deep Freeze (60% slow, Stamina drain);
  B Mastery 20% frost-kill explosion (Frost Blast within 5 m) + frost atronach.
- Ice cream prank B Mastery 15% paralysis from Illusion; Arrow B Mastery 30% disarm (perk hit spell,
  vanilla PerkDisarmEffect); Watching the fighters A 5% send flying, A Mastery power attacks knock down
  everyone within 5 m, B Mastery Whittled (10 one-handed hits in 5 s: Stamina gone, down 7 s, +15%
  Stamina regeneration); Dragon tongue B shouts knock down 5 s; Rage A Mastery heals 50 per undead
  kill; Fire and flame B Mastery Pure Burn (20/s for 10 s, jumps within 3 m) + flame atronach on fire
  deaths; Shooting star B Mastery atronach of the killing spell's element.
- Atronach helpers: copies of the conjured atronachs with WAY_SummonedActor (30 s), at most 3 at once.
- DLL 0.13.0: `WAY_Native.GetHostilesNear(center, radius)` (living actors hostile to the player).
- Every reacting chain gives the watcher; the chain script adds it too if a perk needs it (Reset removes it).
- Checker: spells are Target Actor spells wired to the script, helpers exist, numbers match
  `bonuses.CHAIN_HIT`, every reaction is read by `UpdateReactions`, hits/kills/grants/reset wired.

Testing: `notes/stage4-testing.md`.
