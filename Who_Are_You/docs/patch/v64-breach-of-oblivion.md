# v0.23.0 – Breach of Oblivion (Stage 4 step 4, build 4f)

Scamps for chores B Mastery is whole now: it gives the **Breach of Oblivion** power, with the second Minor
Oblivion Gate it already gave. This is the last power of Stage 4 step 4.

## Breach of Oblivion
- A small Oblivion gate opens 8 m in front of you, facing you, for 5 in-game hours. Once a day; using it
  again while it's open closes it without using up the day.
- **The gate:** The Cause's Oblivion gate (Creation Club) when that is installed, with its own opening and
  closing animation, made about 5 m tall. The mod only points at The Cause's model; nothing of it is
  shipped, and The Cause isn't required. Without it, a big floating ball of conjuration light (the Minor
  Gate's, 8 times as big) stands in. The Testing page can switch between the two.
- **No collision:** WhoAreYou.dll turns the gate's collision off while the game runs, so you can walk
  through it. No model is edited.
- **The beam:** every second, a stream of fire (a dragon's fire breath) shoots from near the top of the
  gate at the nearest enemy within 25 m, 20 fire damage per second, one enemy at a time.
- **The fire ring:** vanilla Flame Cloak's fire, made big, swirls around the gate; enemies within 4 m burn
  for 15 fire damage per second.
- **The daedra:** every 4 seconds a Dremora, a flame atronach or, rarely, a Dremora Lord steps out of the
  gate with the summoning flash, up to 30 at once. Dremora and atronachs are mid level, as the Minor
  Gate's; the Lord is vanilla Conjure Dremora Lord's. They never flee, get your daedra summon boosts, and
  come only while you're within 60 m. When the gate closes, they all go back together.
- **MCM:** Good moments page, Settings: "Breach of Oblivion: most daedra" (30, 25, 20, 15, 10 or 5), for
  slower PCs.

## How it runs
- `WAY_Breach`, a script on the gate, runs on its own timer, like the Minor Gate. WAY_ChainAuras places
  and closes it, and gives or takes the power with Scamps B Mastery.
- Two new read-only DLL calls: **NearestHostile** (the beam's enemy) and **SetNoCollision** (marks the gate
  as having no collision and moves its loaded model's collision to the non-colliding layer, through the
  game's own functions on the main thread). **No new hook.**
- Counting the daedra out uses the armies' one-call status check (ArmyStatus), so 30 daedra don't slow the
  gate's timer down.

## Picked numbers (for Rusted-1 to confirm)
- 1 in 10 is a Dremora Lord ("rarely"); of the rest, Dremora 55 and flame atronachs 35 (out of 100).
- The beam reaches 25 m and does 20 fire damage per second (vanilla Flames: 8).
- The fire ring burns within 4 m of the gate for 15 per second (vanilla Flame Cloak: 8).
- The gate opens 8 m in front of you; daedra come only while you're within 60 m.
- Without The Cause: the ball is 8 times the Minor Gate's and floats 3.5 m up.
