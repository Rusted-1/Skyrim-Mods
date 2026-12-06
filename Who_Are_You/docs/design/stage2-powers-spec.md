# Who Are You? – Stage 2 leftovers: summons, powers and a spell

These four bloodline choices are the last ones the MCM still calls "Partly active". Their other
bonuses are already built. This spec covers only the parts marked **L** (later) in
`Stage2_Bonus_Spec.md`. The rest of Stage 5 (the defining-moment powers: Mechanical Defenders,
Foxy, the Undead Legion and Swarm, ...) waits until Stages 3 and 4 have built the moments
(Rusted-1, 2026-12-05).

**Built in 0.6.0 (Spider Call made a lesser power in 0.6.1); 0.6.1 passed in game 2026-12-06; 0.6.2 (decisions 5 and 6) passed 2026-12-06. DONE.** (`Stage2_Testing.md`, "Summons, powers and
Drain Knowledge"). Rusted-1 answered the questions (see **Decisions** at the bottom).

## The four parts

| Choice | Design text (the part still missing) | Already built |
|---|---|---|
| Spider Daedra | "summon two weak frostbite spiders as a power for 30 seconds" | Move 5% faster |
| Lich | "summon a weak skeleton to fight for you for 30 seconds, does not count towards max summons" | Magicka regenerates 5% faster |
| Talos | "Shouts ... have a chance to spawn a friendly Nord ghost warrior wearing full iron to fight for you for 30 seconds" | Shouts 5% stronger |
| Hermaeus Mora | "Start with the spell Drain Knowledge": Alteration, apprentice, 5 Magicka per second, 2 damage per second, "randomly gain a small amount of experience in a random skill every 5 seconds" | Skills improve 5% faster |

## How it works in Skyrim

### Summons that don't count toward the limit (Spider Daedra, Lich, Talos)
The agreed rule is "summons ignore the summon limit". A normal Skyrim summon spell does count: your
second summon sends the first one away, unless you have Twin Souls. So these summons work like
vanilla's werewolf **Howl of the Pack**, whose wolves are placed by a script instead of a summon
effect and don't count either:
- A script places the creatures next to you, with the conjuring flash and sound of a normal summon.
- They're on your side (they attack your enemies and ignore your followers) and follow you.
- After **30 seconds** they vanish with the same banishing effect as a summon, or sooner if killed.
- Your own Conjuration summons are never sent away by them, and theirs never send these away.

### Spider Daedra: "Spider Call" (name picked; change it if you like)
A lesser power, usable any time, **one pair out at a time** (decision 1, changed in 0.6.1). Using it places **two frostbite spiders** for 30 seconds. They're
copies of vanilla's normal frostbite spider (the small one, not the large or giant), so they're
weak, as the design says.

### Lich: "Raise Bones" (name picked)
Places **one skeleton** for 30 seconds: a copy of vanilla's own summoned skeleton (sword and
shield, the one Fort Snowhawk's necromancers raise). Weak, fixed level. A lesser power, usable any time
(decision 2).

### Talos: the ghost warrior
No new power. Each time you **shout** (any shout, when it fires), there's a **10% chance** (decision 3)
that a Nord ghost warrior appears beside you for 30 seconds:
- The ghost look of Ysgramor's Tomb's Companion ghosts (vanilla's blue, see-through ghost effect).
- A Nord man in the **Ancient Nord set** (helmet, armor, gauntlets, boots) with an **Ancient Nord
  sword** and a **Banded Iron Shield** (decision 5; it was a full iron set until 0.6.2).
- His level follows yours (like vanilla's ghosts) so he stays useful. "Weak" isn't in Talos's text.
- **One ghost at a time:** shouting again while he's out doesn't add another.
- SKSE tells the mod when a shout fires, so this is a short script. No new SKSE plugin code.

### Hermaeus Mora: Drain Knowledge
A new spell, given when the story is written (and taken back by Reset my story):
- **Alteration, Apprentice.** It works like Flames: you hold it and a beam drains the target.
  Casting it trains Alteration.
- **5 Magicka per second** while you hold it. **7 damage per second** to the target's Health
  (decision 6; the design said 2, which was too weak in game).
- **Every 5 seconds** that the beam stays on a **living** target, one random skill gets a small
  amount of experience: **5% of a level** (decision 4). It shows as the usual skill bar progress. Any of
  the 18 skills can be picked, so it's a slow way to train skills you don't use.
- Because the XP comes from the target, it doesn't work on undead, Dwemer machines or other things
  that aren't alive (decision 4).

## What else changes
- All four choices become "Active: all" in the MCM, and the powers and spell show in "Active
  bonuses".
- With the "hide bonuses" install option, powers and the spell are still listed in the Magic menu:
  you have to be able to use them.
- Everything is built with the existing tools (no Creation Kit), uses only `Skyrim.esm` forms as
  templates, and stays inside the ESL's FormID range.

## Decisions (Rusted-1, 2026-12-05)
1. **Spider Daedra's "Spider Call":** first a greater power, once a day. **Changed (Rusted-1,
   2026-12-05, 0.6.1): a lesser power**, because two frostbite spiders aren't strong enough to
   deserve a once-a-day slot. Like Raise Bones, using it again while the pair is out does nothing.
2. **Lich's "Raise Bones":** a **lesser power, usable any time**, no cost, **one skeleton out at a
   time** (using it again while one is out does nothing).
3. **Talos:** **10%** chance per shout, one ghost at a time.
4. **Drain Knowledge:** **5% of a level** to a random skill every 5 seconds the beam stays on a
   target, **living targets only**.
5. **Talos' ghost (Rusted-1, 2026-12-06, 0.6.2):** Ancient Nord armor and sword instead of iron, "to
   make it more fitting". Vanilla has no Ancient Nord shield (draugr carry iron or ebony ones), so
   Rusted-1 picked the **Banded Iron Shield**.
6. **Drain Knowledge (Rusted-1, 2026-12-06, 0.6.2):** **7 damage per second** instead of 2 ("simply too
   weak").
