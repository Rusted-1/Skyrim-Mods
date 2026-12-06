# Who Are You? – Stage 3: fears and kill tracking

Status: **spec agreed, nothing built yet** (2026-12-06). Rusted-1's answers are in **Decisions** at the bottom.

## What Stage 3 covers
- The **12 Fear** choices among the Bad defining moments. Today they're "Not active yet": their
  penalties aren't built.
- A **kill tracker**: the mod counts what you kill after your story is written. Stage 4's good
  chains ("kill 100 enemies with a bow", ...) will reuse it.
- **Overcoming** a fear: at the design's count ("kill 25 bandits") the fear's penalty goes away.
- **Conquering** a fear: at a higher count ("kill 75 bandits") you get the fear's "Conquered" perk.

After the fears, Stage 3 also builds the 13 **Injuries** and 2 **Losses** (decision 4), so every Bad
moment works by the end of it.

## How it works

### The path of a fear
1. **Story written:** the penalty starts, and counting starts at 0. Kills from before don't count.
2. **Overcome** (e.g. 25 bandits): a notification "You have overcome your fear of bandits." The
   penalty is gone for good.
3. **Conquered** (e.g. 75 bandits **in total**, not 75 more): a notification "Fear conquered:
   bandits." You get the Conquered perk, and it's listed in Active Effects like every other bonus.
4. **Reset my story** clears the counts, the penalty and the perk.

### Kill tracking
- The existing kill watcher (the hidden cloak the Boethiah and Molag Bal bonuses use) sees each
  death near you and who caused it.
- Which kills count is question 1.
- One kill can count for more than one fear: a vampire is also undead, and a necromancer is also a
  magic user.
- Counts are saved with your game, and only counted for fears in your story.
- **MCM:** the story page shows each fear's progress, e.g. "Bandits killed: 12 (overcome at 25,
  conquered at 75)".

### Who counts as what
| Fear | Counts | How the mod tells |
|---|---|---|
| The bandit raid | bandits | `BanditFaction` |
| Captured by the Falmer | Falmer | `FalmerRace` / `FalmerFaction` |
| Trapped in a cave | dungeons and caves cleared | Skyrim's own "Dungeons Cleared" stat (the "cleared" message when you finish one) |
| The spider in your stomach | spiders | frostbite spider races (normal, large, giant) and Dragonborn's albino spiders. Not Dwemer spiders |
| Wolves took your sister | wolves | `WolfRace` (plus the DLC wolves) |
| The bear attack | bears | the brown, black and snow bear races |
| The haunted house | daedra | `ActorTypeDaedra`: atronachs, dremora, Daedric Princes' servants (spriggans aren't daedra) |
| The vampire in the nursery | vampires | the `Vampire` keyword or `VampireFaction` (Vampire Lords included) |
| The werewolf rampage | werewolves | `WerewolfBeastRace` (and Dragonborn's werebears) |
| The melted magician | magic users | question 3 |
| Kidnapped by necromancers | undead, necromancers count double | `ActorTypeUndead`; necromancers = `NecromancerFaction` |
| The Forsworn ambush | Forsworn | `ForswornFaction` |

## The 12 fears
**Penalty** is the design text; **How** is how I'd build it. "When fighting them" means while
you're in combat and an enemy of that kind is fighting you nearby. **Now / later** splits each
Conquered perk the same way as Stage 2: the parts Skyrim can do with a perk, ability or short
script come now; the big features (allies, summons, fleeing enemies, gifts) come later (question 2).

| Fear | Penalty | How | Overcome | Conquered |
|---|---|---|---|---|
| The bandit raid | 10% more damage from bandits; 50% less loot in their chests and dungeons | perk; script removes half of what you take from bandit bodies and containers in bandit camps | 25 | 75 |
| Captured by the Falmer | 10% more damage from their poisons; -20 Stamina and Magicka when fighting them | perk (Falmer poisons by ID, like Akatosh's dragon breath); ability while fighting Falmer | 20 | 60 |
| Trapped in a cave | in caves or underground: 5% slower, -20 Stamina, -10 Magicka | ability while indoors in a dungeon, cave or mine | 10 cleared | 30 cleared |
| The spider in your stomach | 10% more damage from spiders; their venom 15% stronger on you | perk | 30 | 90 |
| Wolves took your sister | when fighting wolves: 10% less damage dealt, -15 Stamina | perk; ability while fighting wolves | 20 | 60 |
| The bear attack | 15% more damage from bears; can't harvest bear pelts or claws | perk; script takes pelts and claws back when you loot a bear | 10 | 30 |
| The haunted house | 10% less damage to daedra; can't summon daedra | perk; script unequips Conjure Atronach / Dremora spells with a message | 10 | 30 |
| The vampire in the nursery | 10% less damage to vampires, 5% more taken | perk | 8 | 24 |
| The werewolf rampage | 10% less damage to werewolves, 15% more taken | perk | 8 | 24 (not in the design: x3 like the rest) |
| The melted magician | -10 Magicka; spells cost 15% more | ability; perk | 15 | 45 |
| Kidnapped by necromancers | 10% less damage to undead; can't fill soul gems | perk; script turns a gem you just filled back into an empty one | 40 | 120 |
| The Forsworn ambush | 15% more damage from the Forsworn, 5% less dealt | perk | 25 | 75 |

### Conquered perks: now / later
| Fear | Now | Later |
|---|---|---|
| Bandits | when fighting bandits: 10% faster, 10% more damage; more valuables in their chests | 15% chance per kill that a bandit flees for 15 s |
| Falmer | 10% more damage to them, 10% less poison damage; Falmer can't detect you sneaking more than 3 m away | "a much harder time tracking you down" after you attack |
| Caves | in caves and dungeons: 10% faster, +20 Stamina, +20 Magicka (the same places as the penalty) | - |
| Spiders | immune to frostbite venom, 10% less damage from them; frostbite venom on your weapons 3x stronger | stomping small spiders; harvesting up to five bottles of venom |
| Wolves | - | wolves become friendly and help you; 10% faster and 5% more damage with wolves at your side |
| Bears | - | bears become friendly and help you; 10% less damage with bears at your side; the honey and claws gift |
| Daedra | 20% more damage to daedra; one extra summon (vanilla Twin Souls' way); summons 10% tougher, 5% faster; summoning spells 15% cheaper | a summon's kill spawns a weak Dremora |
| Vampires | 10% more damage to them | Burning sun; the exploding vampires |
| Werewolves | - | werewolves friendly and helping; their bonuses; the power "Call Pack" (not described in the design yet) |
| Magic users | +20 Magicka; spells 5% stronger and 20% cheaper | - |
| Undead | one extra undead summon; summons 10% stronger and tougher; undead summons 15% cheaper and cast 2x as fast | raising your summons' victims for 30 s |
| Forsworn | when fighting the Forsworn: 15% faster, 10% more damage, 10% less taken, their armor 15% lower | 10% chance to send one fleeing |

## What else changes
- The 12 fears become "Active" in the MCM ("Partly active" for the Conquered perks with later
  parts, the same as in Stage 2).
- Everything is built with the existing tools, uses only `Skyrim.esm` forms, and stays in the ESL range.
- The DLC creatures (albino spiders, Vampire Lords, werebears, DLC wolves) are found by the script
  when Dawnguard or Dragonborn is loaded. They're always loaded in Skyrim SE, but the plugin doesn't
  need them as masters.

## Open questions
1. **Whose kills count?** Only yours, or also your followers' and summons'?
2. **Conquered perks:** build the "now" parts in Stage 3 and the "later" parts afterwards (as in
   Stage 2), or wait and build each Conquered perk whole?
3. **Who is a "magic user"** (the melted magician)? My suggestion: any person (not a creature) who
   fights with Destruction, Conjuration or necromancy spells: mages, warlocks, necromancers, Thalmor
   wizards, Forsworn briarhearts, Hagravens.
4. **Injuries and Losses:** build them right after the fears (still Stage 3), or later?
5. (I picked these unless you say otherwise.) Werewolves are conquered at 24, x3 like the others.
   Overcoming removes the whole penalty.

## Decisions (Rusted-1, 2026-12-06)
1. **Only your own kills count.** Followers' and summons' kills don't.
2. **Conquered perks: the "now" parts in Stage 3**, the "later" parts afterwards. The MCM says
   "Partly active" until then, as in Stage 2.
3. **Magic users = people who fight with magic:** any person (not a creature) who casts
   Destruction, Conjuration or necromancy: mages, warlocks, necromancers, Thalmor wizards, Forsworn
   briarhearts, Hagravens.
4. **Injuries and Losses are built right after the fears**, still in Stage 3. Injuries stay
   permanent (no healing or upsides), as decided in Stage 1.
5. Not objected to: werewolves conquered at 24; overcoming removes the whole penalty.
6. **Trapped in a cave does have a Conquered perk** (Rusted-1; I had missed its box): after 30
   caves/dungeons cleared, in caves and dungeons you move 10% faster and get +20 Stamina and Magicka.

## Build steps
1. Kill tracking, the 12 fear penalties, overcoming (notifications, MCM progress). **PASSED with 0.7.3**
   (2026-12-06), testing in notes/stage3-testing.md.
2. The Conquered perks' "now" parts. **PASSED with 0.8.1** (2026-12-06), testing in notes/stage3-testing.md.
   How: each Conquered perk is an ability the script adds at the Conquered number (never the
   creator), with a carrier for its Active Effects text (tools/bonuses.py `CONQUERED`). Extra
   summons use Twin Souls' entry point ("add 1", after Twin Souls' "set 2"); your summons get their
   bonuses from an ability the watcher cloak puts on them (WhoAreYou.dll says whose summon it is);
   the bandit-chest gold and gems and the faster undead summoning are WhoAreYou.dll.
   **Confirmed by Rusted-1 (2026-12-06, "originally intended"):** bandit-camp chests hold 50% more gold and gems (the fear cut
   50%); "summoning spells 15% cheaper" (daedra) means daedra summoning spells; the spiders' "venom
   three times more powerful" moves to Stage 5 with the venom bottles it needs; the Falmer's
   detection uses vanilla's sneak-detection entry point (+100, like Stealth's +25) and needs testing.
3. The Injuries and Losses (their own spec first, since several need decisions).
