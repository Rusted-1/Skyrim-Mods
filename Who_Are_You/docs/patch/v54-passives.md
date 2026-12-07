# v0.19.0 – Stage 4 step 4c: the passives

Rusted-1 (2026-12-07): "Start build 4c". Build 4c of step 4.

## New
| Good moment | What it does now | How |
|---|---|---|
| Foxy | in a fight, each fox, hare, chicken or goat within 20 m has a 10% chance (once per fight) to fight beside you; it goes back to normal when the fight ends | `WAY_ChainAuras.FoxyRoll` / `FoxyJoin` / `FoxyRelease`, with the DLL's new read-only `GetActorsNear` |
| Heart and soul healing | while you cast a healing spell and 5 s after, followers and summons within 15 m heal 5 Health every 5 s | `WAY_ChainAuras.HealPulse` |
| Struck by lightning | shock spells drain 5 Magicka to you and have a 5% chance to paralyze for 5 s; **Shocking Comeback**: under 25% Health, enemies within 10 m are stunned 5 s and take 20 shock damage/s for 10 s (at most every 30 s) | `WAY_GoodChains.ShockTouch`; `WAY_ChainAuras.CheckComeback` on every hit and every second |
| Throwing hands | **Down you go**: an unarmed power attack while jumping (or within 1.5 s of a jump) knocks the enemy down for 15 s | `WAY_GoodChains.PlayerHit`, the "JumpUp" animation event |
| Fire and flame | fire spells leave the enemy burning 15 s (2 fire damage/s); in a fight each burning enemy within 20 m heals you 1 Health/s | `WAY_SpGoodBurn`; `WAY_ChainAuras.BurningNear` |
| Banisher of daedra | a daedra you kill or banish explodes: enemies within 7 m take 150 damage then 15/s for 10 s, daedra double; daedra left under 25% Health are destroyed; at most once a minute | `WAY_GoodChains.Banisher` |

- Each is a starting bonus (`bonuses.START_WHATS`) that `WAY_PlayerAlias.AddBonus` stores; the chain
  scripts read it with `StartOn`. Reset my story clears them.
- The Burning effect keeps fire's keywords (your fire perks reach it, and it counts as burning). The
  Banisher's fire and the Comeback's shock have no keywords and no resistance: exact numbers, not
  changed by perks or by fire/shock resistance (so a flame atronach still takes the full blast).
- DLL: `GetActorsNear(center, radius)` lists living actors nearby. It only reads, no hook.

## Picked numbers (for Rusted-1 to confirm)
- Foxy: animals within **20 m**, new arrivals roll every **10 s** of a fight, helpers return to normal
  when it ends.
- Struck by lightning: **5 Magicka** drained per shock hit; paralysis chance **5%** for **5 s**.
- Fire and flame: the burn deals **2 fire damage a second**.
- Down you go: **fists only**, in the air or within **1.5 s** of the jump.
- The Banisher's once-a-minute wait is in real time; banishing is recognized through vanilla's banish
  effects (Banish Daedra, Expel Daedra, banishing enchantments), so a mod's own banish spell won't count.
- The Banisher's and the Comeback's damage ignore resistances and perks (see above).

## Fixed before release
- The checker caught that the new starting bonuses had replaced the chain starts of Heart and soul
  healing, Struck by lightning, Throwing hands and Fire and flame; they now add to them.

## Testing page
- Testing: Good chains, Speed and powers: "Shocking Comeback: drop to 20% Health", "Spawn 3 weak
  daedra", "Spawn 3 foxes".

## Checker
- Every starting bonus is given by a Good moment, reaches AddBonus and is read by StartOn; Reset clears
  them; the hit and kill watches include them; the new spells are the scripts' own (no chain reactions);
  Banisher, ShockTouch, Down you go, Foxy, the pulse, the burn heal and the Comeback do what's listed;
  the banish effects, explosion, races and factions point at the right records; GetActorsNear is declared
  and registered; the three Testing buttons exist.

DLL 0.19.0. Testing: `Docs/Stage4_Testing.md`.
