# v0.18.0 – Stage 4 step 4b: the chain perks' powers

Rusted-1 (2026-12-07): "Ok start the next part." Build 4b of step 4.

## New
| Part | What it does | How |
|---|---|---|
| The lonely Khajiit ghost A | **Return to Rest** (power, once a day): every hostile undead within 15 m dies unless essential; bosses (a dungeon's Boss, unique undead, dragon priests) burn instead: "Sunlight", 10 damage/s for 30 s | power 8; `WAY_PlayerAlias.ReturnToRest` with the DLL's `GetHostilesNear` |
| One with the snow B Mastery | **Call of Winter** (power, every 12 hours): 3 frost atronachs + 6 ice wraiths for 60 s | power 9; allied copies, like 4a's summons, with the mod's summon boosts |
| Reading the dragon tongue B Mastery | a shout brings a friendly dragon priest for 30 s, one at a time | the shout watch (actor action 4); a copy of vanilla's SummonEncDragonPriest |
| The shooting star A / B Mastery | **Second Heart** (once a day): at 10% Health or less, 500 damage to enemies within 10 m, 5 s untouchable, Magicka regenerates 200% faster for 10 s | `WAY_ChainAuras.CheckHeart` on every hit and every second; `WAY_SecondHeartEffect` makes you a ghost while its 5 s effect lasts |

- The two powers come and go with their parts (`WAY_ChainAuras.Refresh` → `SetChainPowers`), so Reset
  takes them.
- `DailyReady` now has room for 16 powers (a 0.17 save's timers are kept) and a wait per power
  (`GoodPowerHours`: Call of Winter 12, the rest 24).
- Sunlight and the Second Heart's blast use fire's look with its keywords and resistance removed, so
  they aren't fire spells (no fire perks, not a "fire kill", not resisted as fire).
- `named_effect` can now set an effect's resistance, and the chain-hit effects can carry a script.

## Picked numbers and names (for Rusted-1 to confirm)
- **Call of Winter** (the power's name), its summons last **60 s**.
- Return to Rest only touches **hostile** undead; vampires count (Skyrim makes them undead); a boss is a
  dungeon's Boss marker, a unique undead or a dragon priest.
- The dragon priest comes on **every** shout while none is out (no cooldown).
- Second Heart's "invulnerable" is the game's ghost state (attacks and projectiles pass through).

## Testing page
- Testing: Good chains, Speed and powers: "Second Heart: drop to 9% Health". The once-a-day switch now
  also covers Return to Rest, Call of Winter and Second Heart.

## Checker
- Both powers are lesser powers running WAY_PowerEffect with their numbers and go through DailyReady;
  the power names and waits match; Refresh gives them; Return to Rest kills / burns as designed;
  Call of Winter boosts all nine; the dragon priest answers shouts once at a time; Second Heart checks
  its threshold, the daily limit, the ghost effect and the blast; the effects have no keywords and no
  resistance; the four parts left CHAIN_LATER.

DLL 0.18.0 (version only). Testing: `notes/stage4-testing.md`.
