# Who Are You? – Stage 4: the Good moments and their chains (spec)

**Status: answered by Rusted-1 (2026-12-06); 6 waits on research (player-only weights).** See "Decisions" at the end.

The 35 Good moments are the last big part of the design. Right now none of them does anything yet
(they show "Not active yet" in the creator). This stage builds:

1. **The starting bonus** of every Good moment (what its creator text says), like the Stage 2
   bonuses and the Stage 3 penalties.
2. **The chains you grow in play.** Most Good moments start a chain with a goal ("Kill 100 enemies
   with a bow"). Reaching it lets you **choose one of two perks**. A second, bigger goal then gives
   that perk's **Mastery** perk.
3. **The custom powers and spells** the moments and chains give (14 of them).

How each piece is made (same letters as the Stage 3 specs):
- **A** = an ability (Stamina, Magicka, carry weight, speed, resistances, weapon speed)
- **P** = a perk modelled on a vanilla one (damage, spell cost/strength/duration, prices, detection...)
- **S** = a script (things that happen at a moment: kills, hits, crafting, casting, low health)
- **D** = the mod's SKSE plugin, WhoAreYou.dll (things Papyrus can't do)
- **R** = needs research before I can promise it (I'll report what I find before building it)
- **?** = needs your answer first (see "Questions")

## 1. The kinds of chains in the diagram

| Kind | Moments | How it grows |
|---|---|---|
| **Follow-up moments** (already in the creator) | The runaway atronach → The atronach returns; Foxy → (Foxy passes away) → Foxy's spirit; Lost in a Dwemer factory → (The Dwemer trap) → Mechanical defenders; Joining the Vigilants → Banisher of daedra → Feared by the daedra; East Empire sailor → Around the world | Picked in a later Good slot when you write your story. Each one is a Good moment with its own starting bonus; nothing to unlock in play. |
| **One goal, one perk** | The dragon dreams (kill 20 dragons), A werewolf best friend (play 12 in-game days), Heart and soul healing (heal 20,000 health), The lonely Khajiit ghost (kill 100 undead) | Reach the goal, get the perk. |
| **Goal → choose one of two → Mastery** | The other 20 (list in section 4) | First goal: pick perk A or B. Second goal: A's or B's Mastery perk. |

## 2. The starting bonuses (all 35)

| Good moment | Starting bonus (short) | How |
|---|---|---|
| The dragon dreams | 20% more damage to dragons, 15% less from them | P |
| Foxy | small animals don't flee; 10% chance they help you fight | S (like Kynareth's calm cloak) |
| The runaway atronach | 5% fire resistance | A |
| A werewolf best friend | melee swings 10% faster, +20 Stamina | A |
| Heart and soul healing | healing spells 5% cheaper; while you heal, a 5-point healing pulse every 5 s for allies within 15 m | P + S, **?7** |
| Lost in a Dwemer factory | Dwemer constructs are friendly and help you fight | S (faction) |
| Kinship with the dead | your undead summons/raised dead: +10 Health, +10 damage; the Bone Ship power | S (like the summon boost) + power |
| The lonely Khajiit ghost | +10% frost resistance; undead deal 10% less damage | A + P |
| Joining the Vigilants | 10% more damage to daedra, 5% less from them; Banish Daedra spell | P + spell, **?11** |
| East Empire sailor | buy 10% cheaper, sell 5% dearer; swim 10% faster; hold breath 5% longer | P + A |
| Arrow through the window | bows 10% more damage; 8% chance to knock the target down for 4 s | P + S |
| The freezing Argonian | potions and poisons 15% stronger and 10% longer | P, **R** (duration) |
| Watching the fighters | weapons drawn 15% faster; melee swings 10% faster; 5% faster in combat | A, **R** (draw speed) |
| Struck by lightning | shock spells 20% stronger, small paralysis chance, drain the target's Magicka to you; 25% less shock damage; Shocking Comeback | P + A + S |
| The ingredient hunter | 50% chance of double ingredients; 50% chance an ingredient isn't used; potions 25% stronger | P + D, **R** (not used) |
| The shooting star | spells cast 10% faster, cost 15% less | D (cast-speed hook) + P |
| Throwing hands | unarmed 15% more damage; the "Down you go." passive | P + S |
| Rage against the dead | 15% more damage to undead; a chance they burst into cleansing light (5 fire damage/s, 10 s) | P (combat hit spell) |
| One with the snow | frost spells 20% stronger and drain 10% more Stamina; 25% less frost damage; frost summons 15% stronger and take 10% less damage | P + A + S |
| Born to smith | smithing and improving cost half the materials; 25% chance of a refund when improving | D, **?5** |
| Reading the dragon tongue | shouts recharge 25% faster, 15% more damage; Speech experience from word walls | A + P + S |
| A vampire friend | 10% less damage from vampires, 15% more to them; more vampire dust | P + S |
| Pockets and pouches | +50 carry weight; items of 10 lb or less weigh half; no slowdown when over-encumbered | A + D, **?6** |
| Fire and flame | fire spells 50% stronger and burn for 15 s; 20% less fire damage; burning enemies heal you 1/s | P + A + S |
| Born to sneak | 15% harder to detect; 10% faster sneaking | P + A |
| The useful lockpick | locks 10% easier; you find more lockpicks | P + S |
| The ice cream prank | Illusion 10% cheaper, casts 5% faster | P + D |
| Bending the world | Alteration 15% stronger, 5% cheaper; start with Magelight | P + spell |
| Scamps for chores | daedra summons 15% cheaper, last 5% longer; one extra daedra (Apprentice or lower) | P (summon limit entry, as Twin Souls) |
| The atronach returns | +5% fire resistance; the Friend-onach spell | A + spell, **?12** |
| Foxy's spirit | +5 Magicka; the Summon Foxy spell | A + spell |
| Mechanical defenders | +5% Smithing and Heavy Armor; +15 armor in full Dwemer armor; the Mechanical Defenders power | P + A + power |
| Banisher of daedra | 5% less damage from daedra; a daedra you kill or banish explodes (150 fire, 7 m, then 15/s for 10 s; double to daedra; finishes daedra under 25%), once a minute | P + S |
| Feared by the daedra | 25% more damage to daedra, 10% less from them; power: two Vigilants of Stendarr at your level, once a day | P + power |
| Around the world | persuasion 8% easier, intimidation 5% easier | S (the persuasion script) |

## 3. The goals (what the mod counts)

Counting starts when your story is written (**?2**). The Testing page gets buttons to add to each
count, like the fears.

| Goal | Moments | How it's counted |
|---|---|---|
| Kill dragons / undead / vampires | Dragon dreams, Khajiit ghost, Rage against the dead, A vampire friend | the existing kill watcher (Stage 3) + the target's race/keywords |
| Kill with a bow / melee / one-handed / two-handed / unarmed | Arrow, Watching the fighters, Throwing hands | the kill watcher already remembers what you hit them with: the weapon's type (**?3**) |
| Kill with shock / frost / fire spells | Struck by lightning, One with the snow, Fire and flame | the same, by the spell's damage keyword |
| Summon undead / daedra | Kinship with the dead, Scamps for chores | the summon watcher from the Conquered perks (Stage 3 step 2) |
| Cast Illusion / Alteration spells | Ice cream prank, Bending the world | each spell you cast, by school |
| Brew potions / poisons | Freezing Argonian | the DLL's crafting watch (0.9.2) |
| Gather ingredients | Ingredient hunter | the DLL's harvest watch (0.9.2) + ingredients picked up from the world |
| Smith items | Born to smith | the DLL's crafting watch (things made at a forge) |
| Word walls read | Reading the dragon tongue | Skyrim's own statistic (Words of Power learned), **?4** |
| Locks picked | The useful lockpick | Skyrim's own statistic (Locks Picked) |
| Base Magicka / base Stamina / Sneak level | Shooting star, Pockets and pouches, Born to sneak | checked when you level up |
| Heal 20,000 health | Heart and soul healing | **?7** |
| Play 12 in-game days | A werewolf best friend | days passed since the story was written |

## 4. The chains: perks and Mastery perks

"Goal 1 / Goal 2" = the two goals. Each perk lists its parts with how it's made.

**Kinship with the dead** (summon 100 undead / 250; in or out of combat, a dual cast counts once - Rusted-1 2026-12-06)
- A: undead last 150% longer, +30% Health and armor, +10% damage, +20 Magicka — S + A, **?13** ("150% longer")
- A Mastery: the **Summon the Legion** power (designed with you 2026-12-03, `docs/design/undead-powers.md`)
- B: +2 summon limit; double undead from Novice/Apprentice spells; Magicka regenerates 10% faster per allied undead in combat; in combat, 10% chance every 10 s of a weak skeleton for 30 s — P + S + A
- B Mastery: the **Summon the Swarm** power (same document)

**Arrow through the window** (kill 100 with a bow / 250)
- A: bows shoot 25% faster, 10% more damage, two arrows per shot for one — A + P + S/D **R**, **?8**
- A Mastery: 30% faster still; five arrows per shot for one — same
- B: 15% armor penetration, 5% more damage with bows — P
- B Mastery: bows 30% more damage, arrows 10% more; on hit: 20% knock down, 30% disarm, 15% slow for 10 s — P + S

**The freezing Argonian** (brew 110 potions / 220 potions or 220 poisons)
- A: brewed potions 20% stronger and always restore 5 Health, Stamina and Magicka — P + S
- A Mastery: potions (not poisons) 30% stronger, 15% longer, and also affect allies within 10 m — P + S, **R**
- B: poisons 30% more damage, 15% longer; enemies killed by your poison spread it within 5 m — P + S
- B Mastery: poisons 5x stronger on hit; spread 10 m on hit and 20 m on death — S, **?14** (5x)

**Watching the fighters** (kill 100 with melee / 250 two-handed or one-handed)
- A (two-handed): 30% more damage; on hit 15% paralysis for 10 s, 5% send flying — P
- A Mastery: 20% more damage; each hit slows 20%; power attacks knock down everyone within 5 m — P + S
- B (one-handed): 25% more damage; +15% armor with a shield; +15% more damage dual-wielding; with a spell in the other hand it charges 15% faster and you swing 10% faster — P + A + D
- B Mastery: "Whittled": 10 hits within 5 s drain all their Stamina, +15% Stamina regeneration, knock them down for 7 s — S, **?10** (400 or 250)

**Struck by lightning** (kill 100 with shock / 250)
- A: shock spells 10% chance to paralyze for 5 s — P
- A Mastery: drain Magicka on hit; 20% paralyze, 15% explode (50 shock, 5 m), 2% instant kill → 5% chance it rises as undead or a storm atronach comes, for 30 s — P + S
- B: shock 10% cheaper, casts 5% faster; dual-wielding another 10% cheaper — P + D
- B Mastery: shock 20% cheaper, 20% faster, 20% stronger; +15% damage to enemies above half Health — P + D

**The ingredient hunter** (gather 100 / 200)
- A: potions 50% stronger; brew 3x — P + D
- A Mastery: brew 5x; a chance to get half an ingredient back — D, **R**
- B: 2x ingredients, 10% chance of 3x — D
- B Mastery: 2x, plus 50% chance of 3x, 30% of 4x, 10% of 5x — D

**The shooting star** (300 base Magicka / 500)
- A: spells 10% cheaper, +10 Magicka — P + A
- A Mastery: +50 Magicka, regenerates 25% faster, spells 15% cheaper and cast 10% faster; the **Second Heart** power — A + P + D
- B: spells 10% more damage, last 10% longer — P
- B Mastery: spells 25% more damage, 30% longer; a spell kill raises a weak atronach of that element; dual-wielding: a 5 m aura draining 10 Health and Magicka per second (half with one spell); Second Heart — P + S

**Throwing hands** (kill 100 unarmed / 200)
- A: unarmed swings 15% faster, 5% less Stamina — A + P
- A Mastery: unarmed: move 20% faster, swing 30% faster, 10% more damage, 20% less Stamina — A + P
- B: unarmed 15% more damage, swings 5% faster — P + A
- B Mastery: 50% more damage, slow 20%, 10% knock down for 10 s; power attacks +20% damage and ignore 10% armor — P + S

**Rage against the dead** (kill 100 undead / 200)
- A: 10% more damage to undead, attack them 5% faster — P + A
- A Mastery: 40% more damage, ignore 30% of their armor, heal 50 per undead kill, attack and move 10% faster — P + S + A
- B: undead near you move and attack 5% slower, deal 10% less damage — S (aura) + P
- B Mastery: hostile undead within 3 m take 5 sun damage/s, deal 30% less, 15% slower, take 10% more; 5% chance to turn them — S (aura) + P

**One with the snow** (kill 100 with frost / 250)
- A: frost spells slow 15% (movement and attacks) — P (hit spell)
- A Mastery: slow 60%, drain 10 Stamina/s, 30% cheaper, 20% faster — P + D
- B: a friendly frost atronach appears when combat starts; frost 15% cheaper — S + P
- B Mastery: 30% less frost damage; power every 12 hours: 3 weak frost atronachs + 6 weak ice wraiths; 20% chance a kill explodes (50 frost, slow 20%) and leaves a weak frost atronach — A + power + S

**Born to smith** (smith 100 / 200)
- A: armor you smith weighs half; 25% chance to get a material back — D, **?5**
- A Mastery: gear you smith weighs a third, uses a quarter of the materials; improving refunds everything — D, **?5**
- B: gear you smith is 1.5x as strong; improving 10% stronger — D/P, **?5**
- B Mastery: gear you smith is 3x as strong; improving 30% stronger — D/P, **?5**

**Reading the dragon tongue** (read 30 word walls / 50)
- A: shouts recharge 25% faster, 5x Speech experience from word walls, 5% more shout damage — A + S + P
- A Mastery: shouts recharge 50% faster, 10% more damage — A + P
- B: shouts 25% more damage, knock everyone down for 5 s, recharge 5% faster — P + S + A
- B Mastery: shouts 50% more damage and summon a friendly dragon priest for 30 s — P + S

**A vampire friend** (kill 50 vampires / 100)
- A: 15% more damage to vampires, 2x vampire dust — P + S
- A Mastery: 20% more damage, 10% faster moving and attacking while fighting them, 4x dust — P + A + S
- B: 10% less damage from vampires; they move 5% slower — P + S
- B Mastery: vampires of the opposite sex may give up the fight, walk up to you afterwards and give you a gift (no lines); persuasion 10% easier with vampires — S, decision 15 (built 0.24.1)

**Pockets and pouches** (300 base Stamina / 500)
- A: +50 carry weight; run and fast travel while over-encumbered, running costs 5x Stamina — A + D, **R**
- A Mastery: +100 carry weight; running costs only 2x — A + D, **R**
- B: items under 10 lb weigh 1 lb; fast travel while over-encumbered — D, **?6**
- B Mastery: all items weigh half; items under 5 lb weigh nothing — D, **?6**

**Fire and flame** (kill 100 with fire / 250)
- A: fire spells cast 10% faster; dual-wielding fire: move 10% faster, 10% cheaper — D + A + P
- A Mastery: fire 30% faster, 40% cheaper, 15% stronger; dual-wielding without dual-casting: 35% faster again, 10% stronger — D + P
- B: fire 15% cheaper; heal 5 Health for every enemy on fire — P + S
- B Mastery: "Pure burn" (20 fire/s for 10 s, jumps to targets within 3 m); fire 10% faster, 30% stronger, 25% longer; a fire death summons a flame atronach for 30 s — S + P + D

**Born to sneak** (Sneak 50 / 100)
- A: 25% faster sneaking, 5% harder to detect — A + P
- A Mastery: 35% faster, 10% harder to detect; 20% speed for 5 s when you first crouch — A + P + S
- B: 5% faster sneaking, 20% harder to see — A + P
- B Mastery: 30% harder to detect, 5% faster; on crouching, enemies lose you and you're invisible for 5 s (every 15 s) — P + A + S

**The useful lockpick** (pick 50 locks / 100)
- A: locks 20% easier; harder to detect while picking — P
- A Mastery: locks 35% easier; invisible while picking — P + S
- B: a broken lockpick has a 5% chance to open the lock — S/D, **R**
- B Mastery: hit a locked chest with a melee weapon: 10% chance per swing to open it — D, **R**

**The ice cream prank** (cast 100 Illusion / 200)
- A: Illusion 25% longer, 5% faster — P + D
- A Mastery: Illusion 50% longer; on allies a weak courage, on enemies more likely to flee — P + S
- B: Illusion 20% cheaper, 10% more range — P + **R** (range)
- B Mastery: 25% cheaper, 25% more range, 15% chance to paralyze for 5 s — P + R + P

**Bending the world** (cast 100 Alteration / 200)
- A: Alteration 25% longer, 10% cheaper; Magelight 20% longer — P
- A Mastery: Alteration 30% longer, 25% cheaper; Magelight 50% longer and weakens enemies within 10 m (5% less damage dealt, 5% more taken) — P + S
- B: Alteration 20% stronger; while one of your Alteration spells is on you, attackers take 15 damage ("thorns") — P + S
- B Mastery: Alteration 30% stronger; thorns on you and allies; 25% less damage from magic; 80% of the damage
  magic does to you comes back as Magicka — P + S + A (Rusted-1, 2026-12-08: in place of the 20% absorb chance and
  the 15% chance to reflect spells; built in 0.24.9)

**Scamps for chores** (summon 100 daedra / 200)
- A: daedra summons +25% Health and Stamina, +15% damage — S (summon boost, Stage 3)
- A Mastery: +1 daedra summon; summoned daedra +30% damage, +40% Health, last 25% longer — P + S
- B: the Minor Oblivion Gate spell; daedra summons 15% cheaper, cast 10% faster — spell + P + D
- B Mastery: the Breach of Oblivion power; one more Minor Oblivion Gate at a time — power + S

**The single-goal perks**
- The dragon dreams (kill 20 dragons): 15% more damage to dragons, 10% less from their shouts — P
- A werewolf best friend (12 days): Stamina regenerates 15% faster, +20 Stamina — A
- Heart and soul healing (heal 20,000): Restoration 10% cheaper, heals 15% more; while casting, a chance to restore 5 Stamina or Magicka every 2 s — P + S
- The lonely Khajiit ghost (kill 100 undead): 30% less damage from undead; the Return to Rest power — P + power

## 5. Powers and spells

| Name | From | What it does (design) | How |
|---|---|---|---|
| Summon Foxy | Foxy's spirit | Novice Conjuration, 5 Magicka. Foxy: 15 Health, bite 3 damage + 5 frost over 30 s, slows 20%. Doesn't count toward your summon limit | spell + a fox actor (like Spider Call) |
| Friend-onach | The atronach returns | Adept Conjuration, costs 15 Stamina; Health and damage grow with your Stamina; doesn't count toward the limit | spell + script, **?12** |
| Bone Ship | Kinship with the dead | once a day: 5 weak skeletons for 60 s | power (like Raise Bones), **?11** |
| Banish Daedra | Joining the Vigilants | (no definition box) | spell, **?11** |
| Return to Rest | Khajiit ghost perk | once a day: every undead within 15 m dies | power + script, **?9** |
| Mechanical Defenders | Mechanical defenders | once a day, 120 s: Dwemer constructs by your level (8 level bands in the diagram) | power (like Spider Call) |
| Vigilants of Stendarr | Feared by the daedra | once a day: two Vigilants at your level | power |
| Shocking Comeback | Struck by lightning | passive: under 25% Health, a 10 m shock blast, stuns 5 s, 20 shock/s for 10 s; every 30 s at most | S |
| Down you go | Throwing hands | passive: a power attack that lands while you're jumping knocks the enemy down for 15 s | S |
| Second Heart | Shooting star Masteries | at 10% Health or less: 500 magic damage within 10 m, 5 s invulnerable, Magicka regenerates 200% faster for 10 s; once a day | S |
| Minor Oblivion Gate | Scamps B | Expert Conjuration, 120 Magicka: a breach that sends out Dremora and flame atronachs, 5 at a time, one every 5 s, for 2 minutes | spell + activator + script |
| Breach of Oblivion | Scamps B Mastery | once a day, 5 in-game hours: a portal with a fire beam and a fire vortex; a Dremora, flame atronach or (rarely) Dremora Lord every 4 s, up to 30 | power + script, **?16** |
| Summon the Legion / the Swarm | Kinship Masteries | decided 2026-12-03 (`docs/design/undead-powers.md`) | power + script + AI packages |
| Frost atronachs and ice wraiths | One with the snow B Mastery | every 12 hours: 3 weak frost atronachs + 6 weak ice wraiths | power |

## 6. Notes on the "how"

- **Most numbers are perks**, as in Stages 2 and 3: damage to a kind of enemy, damage taken, spell
  cost/strength/duration by school (the spell's keywords: fire, frost, shock, Illusion...), prices,
  detection, lockpicking, potion strength.
- **"Casts X% faster" for one school** uses the DLL's casting-speed hook, which already speeds up
  undead summons only (Stage 3); it can do the same for fire, frost, shock, Illusion and so on.
- **Knock down ("ragdoll")** is Papyrus PushActorAway. The game decides how long someone stays
  down, so "for 10 seconds" becomes knock down + paralysis for the rest (**?3** covers wording).
- **Chances on hit** (paralyze, slow, burn) are perks that cast a spell on hit, like vanilla's
  Paralyzing Strike.
- **The choice pop-up:** when you reach a goal, a message box shows both perks and you pick one
  (**?1**).
- **The Testing page** gets a "Good chains" section: add to any count, jump to a goal, and pick
  either perk, so every perk can be tested without playing for hours.

## Questions

Each has my suggestion; "yes to all suggestions" is a fine answer.

1. **Choosing a perk.** *Suggestion:* when you reach a goal you get a notification; the choice
   pop-up opens the next time you're out of combat (or right away from the MCM's Your story page).
   You can't change your pick later.
2. **When counting starts.** *Suggestion:* kills, summons, spells cast, potions, smithing and locks
   count from when your story is written. Things Skyrim already tracks as levels (base Magicka and
   Stamina, Sneak) and word walls count everything you have, even from before.
3. **What counts as a kill "with" something.** *Suggestion:* the hit that kills them. Bows include
   crossbows; "melee" is any one- or two-handed weapon; "unarmed" is fists (Khajiit claws too).
   Spell kills count by damage type (a Fireball is fire). Kills by your summons or followers don't count.
4. **Word walls.** Skyrim counts *words* learned, not walls (a wall teaches one word; dragon souls
   unlock them separately). *Suggestion:* count words learned from walls: 30 and 50.
5. **Born to smith: "weighs half" and "1.5x/3x as strong".** Every copy of an item in Skyrim
   shares one record, so making *the steel sword you made* lighter would make *every* steel sword
   lighter (also bought or looted ones). *Suggestion:* the gear you smith comes out already improved
   (the 1.5x / 3x as extra improvement levels), and the weight parts become "materials back" instead.
   Or should the weight change apply to every copy of that item?
6. **Pockets and pouches: item weights.** Same reason: "items under 10 lb weigh 1 lb" would change
   those items for everyone, which is harmless (only your carry weight uses it). *Suggestion:* yes,
   change them for the whole game while you have the perk (a Reset puts them back).
7. **Heart and soul healing.** Skyrim doesn't keep a "health healed" total. *Suggestion:* each
   healing spell you cast counts the Health its description says it heals (the number shown in
   your Magic menu). Also: "whenever you use one you send out a blast of healing every 5 seconds":
   *Suggestion:* while you're casting a healing spell (and for 5 s after), a pulse every 5 s
   heals allies within 15 m for 5.
8. **Two and five arrows per shot.** Doable by firing extra arrows from your bow when you shoot (needs
   testing). *Suggestion:* the extra arrows fly with a slight spread, use no ammo, and can't be
   picked up afterwards (so they don't multiply your arrows).
9. **Return to Rest kills every undead within 15 m.** *Suggestion:* except essential/quest undead
   (they'd break quests) and bosses: dragon priests, Potema, Harkon, Miraak... Should bosses count?
10. **Numbers that don't match.** The one-handed Mastery says "Kill 400 enemies with one handed
    weapons" but its box says 250; the poison Mastery repeats "Brew 220 poisons". *Suggestion:*
    250 and 220 (the boxes).
11. **Names and kinds.** Kinship says "the Bone-ship spell", its box says "Bone ship - Power spell
    ... once a day". *Suggestion:* a power called **Bone Ship**. "Banish Daedra" has no box:
    *Suggestion:* an Adept Conjuration spell that sends a summoned or Oblivion daedra up to level 25
    back to Oblivion (vanilla's Expel Daedra is the Expert version).
12. **Friend-onach.** "Health and attack damage scale with Stamina." *Suggestion:* a flame
    atronach whose Health is half your maximum Stamina and whose damage grows 1 per 10 Stamina;
    it lasts 60 s like the vanilla one.
13. **"Summon/raised undead last for 150% longer"**: 150% longer (2.5x as long) or 150% as long
    (1.5x)? *Suggestion:* 1.5x.
14. **Poisons "5X more powerful".** 5x on every hit makes even a weak poison kill most enemies.
    Is that intended? *Suggestion:* as written.
15. **A vampire friend B Mastery: vampires switch sides and flirt.** *Suggestion:* when a fight ends,
    each vampire of the opposite sex still alive (not a boss) has a 25% chance to stop fighting, become
    friendly and say a line. Should they follow you afterwards, or just leave in peace?
16. **Breach of Oblivion: up to 30 Dremora for 5 in-game hours.** That many fighting at once can slow
    the game down a lot, especially with other mods. *Suggestion:* keep 30 but add an MCM setting
    for the maximum (default 30), so players with slower PCs can lower it.

## Spelling and grammar in the chain texts

The starting texts are already fixed in the creator (0.9.2: "Foxy", "Dwemer", "affected",
"Vigilants of Stendarr", and the doubled full stop after "Down you go."). The chain texts aren't
shown anywhere yet; these fixes go in when each one is built:
- "a 5% bonus to smithing , heavy armor" (fixed), "dwemer" → "Dwemer" (Dwemer trap, Mechanical defenders)
- "Kill 100 enemies with a bow. to unlock", "shock spells. to unlock", "frost spells. to unlock",
  "Illusion spells. to unlock", "Alteration spells. to unlock", "break 50 locks. to unlock",
  "Summon 100 Daedra. to unlock" → no full stop before "to unlock"
- "an storm atronach" → "a storm atronach"; "an weak atronach" → "a weak atronach"
- "Deals X2 damage" → "Deals 2x damage"; "Two handed" / "one handed" → "Two-handed" / "one-handed"
- "rag doll" / "rag-doll" / "ragdoll" → one spelling ("knock down" in our texts?)
- "Apply the effect Whittled" → "apply the effect Whittled"; "magic regenerates" → keep "magic"
  (your word for Magicka throughout)
- "daedra summons have" → "Daedra summons have" (start of sentence); "All brewed potions" fine
- "Your Thu'ums Deal 25% more" → "deal"; "Maximize O2." (intended?)
- "you could probably make a smut novel out of their language" (fine, just checking it's intended
  for a public mod page)

## Build steps (after the answers)
1. **(PASSED 2026-12-06, 0.10.0; Born to smith waits for step 5)** **The starting bonuses** of all 35 Good moments (perks and abilities; their script parts where
   they're simple), so every Good moment shows "Active" or "Partly active".
2. **(PASSED 2026-12-06, 0.11.3)** **The goals and the choice:** counting, notifications, the choice pop-up, the Testing page's
   "Good chains" section.
3. **The chain perks.** **3a (PASSED 2026-12-06, 0.12.0):** every part a perk or an ability can do, plus the script bonuses the mod already has (62 perk parts). **3b:** the new script parts, chain by chain (`bonuses.CHAIN_LATER` lists what each part still lacks): **build 1 (PASSED 2026-12-07, 0.13.1):** hits and kills (`bonuses.CHAIN_REACTS`, `SCRIPT_SPELLS`, `CHAIN_HELPERS`, `CHAIN_HIT`; enemies near a spot from the DLL's `WAY_Native.GetHostilesNear`); **build 2a (PASSED 2026-12-07, 0.14.1):** auras (cloaks: `bonuses.AURAS`, `AURA_EFFECTS`) and reactions (`WAY_ChainAuras`: timers, crouching, lockpicking, word walls, thorns); **build 2b (PASSED 2026-12-07, 0.15.2):** your summons (Health/Stamina in `bonuses.SUMMON_BOOST_PCT`, Kinship's regeneration through `WAY_UndeadAlliesGlobal`), potions and poisons (`WAY_ChainAuras`; the DLL's `GetAlliesNear` and `CastPotion`), harvests (the DLL's `SetHarvestMore`); **build 3 (PASSED 2026-12-07, 0.16.0):** swing, draw and casting speed (the DLL: attack speed through the animation's weapon-speed channels, `bonuses.SPEED_WHATS`; casting speed by keyword in the casting hook; Cut Fingers and Quick Hands moved into it).
4. **(PASSED 2026-12-08, 0.23.4)** **The powers and spells**, smaller ones first (Bone Ship, Summon Foxy, Return to Rest, Mechanical
   Defenders, Vigilants), then Minor Oblivion Gate, Breach of Oblivion, the Legion and the Swarm.
   **4a (0.17.0-0.17.2, PASSED 2026-12-07; the summons get your Conjuration perks since 0.17.1/0.17.2):** the Good moments' summoning spells and once-a-day powers (`bonuses.GOOD_POWERS`,
   `GOOD_SUMMONS`, `DEFENDER_BANDS`; WAY_PlayerAlias.UsePower 3-7, once a day kept by the script).
   **4b (0.18.0, PASSED 2026-12-07):** the chain perks' powers (Return to Rest, Call of Winter: the frost atronachs and
   ice wraiths, the dragon priest, Second Heart; `bonuses.CHAIN_POWERS`, powers 8-9 in UsePower, given by
   WAY_ChainAuras.Refresh; Second Heart in WAY_ChainAuras.CheckHeart). **4c (0.19.1, PASSED 2026-12-07):** the passives (Shocking Comeback, Down you go, the Banisher's
   fireball, step 1's leftovers; `bonuses.START_WHATS` through AddBonus -> StartOn, hits and kills in
   WAY_GoodChains, the timed ones in WAY_ChainAuras). **4d (0.20.1, PASSED 2026-12-07):** Minor Oblivion Gate (power 10 in UsePower, a spell with no
   daily limit; `bonuses.GATE`, `GATE_SPAWN`; WAY_ChainAuras.OpenGate places WAY_MinorGate, a floating
   conjuration ball that runs its own timer). **4e:** the Legion and the Swarm, in two builds: **4e-1 (0.21.0, PASSED with 0.21.2)** the army system and Summon the Legion (WAY_Army, a second script on the creator quest with its own timer; fitted armor copies for SkeletonRace; the commander's aura as a perk), **4e-2 (0.22.0, PASSED with 0.22.2)** Summon the Swarm (the same WAY_Army, one army at a time; squads of 4 hunting the weakest, near ones first; 0.22.1 hides the human skin in the armor copies and moves the army's per-soldier checks into the DLL; 0.22.2 has the whole army leave together; the commander's +10% movement speed as a cloak, +10% attack speed in the DLL's attack-speed hook; fallen soldiers may rise once). **4f (0.23.0, PASSED with 0.23.4):** Breach of Oblivion (power 14 in UsePower; WAY_ChainAuras.OpenBreach places WAY_Breach, the gate with its own timer: The Cause's Oblivion gate when that Creation Club plugin is loaded, else the Minor Gate's ball made big; 0.23.1 adds s6o6t Lore's and Oblivion Gates Remade's gates as looks when installed, picked in the MCM's Settings; 0.23.2 adds See Through Portals' see-through gate and the installer's gate choice; 0.23.4 looks the gates up by ID (`WAY_ChainAuras.BreachGate`), since saves keep old property lists; the DLL turns off its collision; a beam along a dragon's fire stream at the nearest enemy, a Flame Cloak fire around it; `bonuses.BREACH`).
5. **The research parts** (R): multiple arrows, item weights and smithing, over-encumbered travel,
   draw speed, lockpicking parts, spell range. I'll report what I find before building each.
   **Research report (2026-12-08):** `docs/design/stage4-step5-research.md`: how each part can be built,
   what needs Rusted-1's choice, a log-only test build, and the build order 5a to 5e.
   **5a (0.24.0, PASSED with 0.24.1):** brewing 3x / 5x (entry point 89), the lucky lockpick break,
   Magelight weakening enemies, holding your breath 5% longer, the research log; 0.24.1 the vampires
   giving up and bringing a gift (decision 15 as changed).

Each step gets its own build and test list, like Stage 3.

## Decisions (Rusted-1, 2026-12-06)
1. **Choosing a perk:** an MCM setting. Default **on**: the choice pop-up opens by itself (next time
   you're out of combat). Off: you choose from the MCM. The pick can't be changed later.
2. **Counting starts when the story is written.** Exceptions: word walls, and base Health, Magicka
   and Stamina, which count everything you have. (Sneak level is a level too, so it counts as it is.)
3. **Kills "with" something:** as suggested (the killing hit; bows include crossbows; fists and
   claws are unarmed; spells by damage type; summons' and followers' kills don't count).
4. **Word walls:** count words learned (30 / 50).
5. **Born to smith** (after the details below): strength = smithed gear comes out already improved
   (Epic for 1.5x, Legendary for 3x); weight = worn armor weighs less (vanilla's Conditioning
   effect), and for everything else materials back; "improve 10% / 30% stronger" = Fortify Smithing.
6. **Pockets and pouches:** Rusted-1 asked for the lower weights to apply **only to items in your
   inventory**. Plan: research a DLL change to how the game adds up the player's inventory weight
   (item records stay as they are). See "6, player-only" below.
7. **Heart and soul healing:** as suggested (each healing spell counts the Health its description
   says; the pulse every 5 s while casting and for 5 s after).
8. **Extra arrows:** as suggested (slight spread, no ammo used, can't be picked up). Built in 0.24.2
    (WhoAreYou.dll; 3 degrees apart; no poison on the extras). Working in 0.24.7. Bows only from 0.24.8:
    Rusted-1, after the test, wants a crossbow to keep firing one bolt (an exception to decision 3).
9. **Return to Rest:** once a day. Non-essential undead within 15 m die. **Bosses don't die: they
   burn instead, 10 sun damage per second for 30 seconds.** Essential/quest undead are left alone.
10. **Numbers:** the boxes win (one-handed Mastery 250, poisons 220).
11. **Bone Ship** is a Conjuration spell you start with (Kinship with the dead). **Banish Daedra**
    is a spell you start with (Joining the Vigilants), Adept, as suggested.
12. **Friend-onach:** Health = half your maximum Stamina; damage grows **1 per 5 Stamina**; 60 s.
13. **Kinship A:** undead last **1.5x** as long.
14. **Poisons:** option (b) at **3x**, spreading as written.
15. **Vampire flirting:** they stop fighting, say a line like "Don't be a stranger," and leave.
    **Changed (Rusted-1, 2026-12-08):** no lines. They walk up to you after the fight, give you something of
    value (a gem or enchanted jewelry) and leave. Built in 0.24.1.
16. **Breach of Oblivion:** an MCM setting for the maximum (default 30).
    **On hold (Rusted-1, 2026-12-07):** it needs a model. The portal is a real Oblivion gate, made
    small: the Creation Club one (Bethesda's) or one from another mod. Mainly looks: no collision
    needed, it just has to sit on the ground and appear correctly. Build it after the rest of step 4.
    Open points: the Creation Club gate only exists for players who own that content (so the mod
    would need it, or fall back to something else without it), a mod's gate needs its author's
    permission. Collision: Rusted-1 removes it from the model (decided 2026-12-07), so the made-small
    gate has none.
    **Decided 2026-12-08 (build 4f, 0.23.0):** The Cause's gate when it's installed (never shipped, not
    required: the mod only points at its model); without it, a vanilla conjuration portal. About 5 m tall
    (70% of its 7.3 m). Collision is turned off by the DLL while the game runs instead of a model edit (an
    edited copy would mean shipping a changed Creation Club mesh). The beam burns one enemy at a time. The
    fire ring: "It can just be a fire cloak spell around the portal" (Rusted-1) - vanilla Flame Cloak's fire,
    made big, around the gate; cloak spells only work on people, so the gate's script burns enemies who come
    within 4 m.
    **Decided 2026-12-08 (0.23.1):** Rusted-1's other gate mods are more looks (Rusted-1: "add both"):
    s6o6t Lore - Oblivion Gates and Oblivion Gates Remade, each used only while its plugin is loaded,
    never shipped, not required. Both are empty frames (ruins after the Oblivion Crisis), so the Minor
    Gate's ball fills the opening; they fade in and out (no animation of their own). The MCM's Settings
    pick the look: Automatic (The Cause, then s6o6t, then Gates Remade, then the ball) or any installed one.
    Picked: s6o6t at 90% (about 4.9 m), Gates Remade at 43% (about 5 m), the ball at 500% in both.
    **Decided 2026-12-08 (0.23.2):** See Through Portals and Oblivion Gates as an optional look when installed
    (its see-through version of The Cause's gate; needs The Cause too), first for Automatic; the gate look is an
    installer (FOMOD) choice too, usable only with its mods active, until the player picks one in the MCM.
    Saving froze once with the gate open (right after the beam first burned an enemy): the beam now stops
    while the pause or wait menu is open, and the Testing page can switch the beam and the fire ring off to
    find the cause for sure.
    **The gate is optional but recommended (Rusted-1, 2026-12-07).** The FOMOD gets a page "Oblivion
    gate" listing the gate mods it supports; it shows the ones the player has installed and lets them
    pick one, or none. None (or no gate mod) still works: the power runs without the gate model. Rusted-1
    has a few gate mods installed to use as references. The mod would only point at the chosen mod's
    model (its file path), never ship it; each choice installs a small file that tells the mod which
    model to use. To do when we build it: list Rusted-1's gate mods (reading Vortex's staging folder
    only), check each one's model and permissions, and decide what shows when no gate is chosen.

## More information for 5, 6 and 14 (2026-12-06)

**How Skyrim stores items.** Every kind of item (Steel Sword, Iron Helmet, Salt Pile) is one
record that holds its weight, damage or armor rating and value. Every steel sword in the world,
in your pack, a shop or an enemy's hand, reads that one record. A single item can only carry a
few extras of its own: its improvement level (Fine ... Legendary), an enchantment and a custom
name. It **can't** have its own weight or its own base damage.

**5. Born to smith.** Options for "gear you smith weighs half / a third":
- (a) **Change the record:** every copy of that item (bought, looted, worn by NPCs) gets lighter too.
  Harmless for NPCs (they don't use weight), but not only "your" gear.
- (b) **Worn armor weighs less**, using vanilla's own perk effect (the Heavy Armor perk
  Conditioning does this). It works for *all* armor you wear, not just armor you made, and not
  for weapons or carried items.
- (c) **Materials back** instead of lighter gear (the chain already has "refund" parts).
- (d) **A new record for each item you smith** (the DLL makes "Steel Sword" copies with their own
  weight and damage). Closest to the text, but the most work and risk: the copies must be saved
  and restored with your save, and a bug could break saves. Research first.

Options for "gear you smith is 1.5x / 3x as strong":
- (a) **Change the record:** every enemy using that item hits harder too. Not recommended.
- (b) **Comes out already improved** to a set level (e.g. Epic for 1.5x, Legendary for 3x). Safe and
  only your items, but it's a fixed bonus, not exactly 1.5x or 3x.
- (d) **New records** as above.

"Improve gear 10% / 30% stronger" is easy either way: the same value Fortify Smithing potions raise.

*My suggestion:* strength (b), weight (b) for armor and (c) for the rest. If you want it exactly
as written, (d) for both, after research.

**6. Pockets and pouches.** Here (a) is the only way: while you have the perk, the DLL lowers the
weight on the records of every item under 10 lb (or halves everything, for the Mastery) when the
game loads, and puts it back if the perk is gone. What that means:
- Every copy is lighter: yours, in shops, in chests, and what your followers carry for you.
- Values and prices don't change; NPCs don't care about weight.
- Mods that use item weight (backpacks, survival mods) see the new weights.
- Running and fast travel while over-encumbered need research (the DLL would have to change the
  game's over-encumbered check).

**14. Poisons 5x.** A strong poison you make at high Alchemy already takes a big chunk of an
enemy's Health; 5x on every hit would kill almost anything, dragons included, in one or two hits,
and it spreads to everyone within 10 m. Options:
- (a) 5x as written.
- (b) 2x or 3x, spreading as written.
- (c) 5x on the first poisoned hit, then once every 30 seconds.
- (d) 5x, but the extra damage is capped (e.g. at most 200 more per hit).
*My suggestion:* (c): it keeps the big "plague" moment without one-shotting every fight.

**Open: Bone Ship as a spell.** Its box says "once a day". As a spell you start with, should it keep
the once-a-day limit? *Suggestion:* yes, Apprentice Conjuration, and the skeletons don't count
toward your summon limit (like Raise Bones).

**6, player-only (Rusted-1's question, 2026-12-06).** Instead of changing item records, the DLL would
change how the game adds up **your** inventory's weight (Skyrim keeps one running total per
inventory). Items keep their normal weight everywhere else: in shops, chests, on the ground and
with your followers; they get the lower weight only while they're in your pack. To check in the
research:
- where the game computes that total, so the change only touches the player's inventory;
- whether the inventory menu's per-item "weight" column can show the lower number too (if not, the
  column shows normal weights while your total and carry weight use the lower ones);
- running and fast travel while over-encumbered (a separate change to the game's check).
This is a new DLL hook, so I'll report what I find before writing it.

**Bone Ship** (not answered): built with the suggestion (once a day, Apprentice Conjuration,
skeletons outside the summon limit) unless Rusted-1 changes it when testing.

**Foxy (Rusted-1, 2026-12-06, after testing 0.10.0):** animals running away from you is fine; what
matters is that, when they do help, they fight beside you in combat. The calm cloak stays as built
(harmless); the 10% "small animals help you fight" part is still to be built (step 4, with Summon Foxy).
