# Who Are You? – Stage 2 bonus spec (draft for review)

This turns every Stage 2 option's description into what the game will actually do. Please check
the **How it works** column and answer the **questions at the bottom**. Nothing here is built yet.

**Scope:** bloodline, family tree (races), birth, homeland, youth, attraction/prejudice.
Defining moments and their chains are Stage 3/4.

**Rules already agreed:**
- Every bonus stacks, and percentages are **added**: +5% and +3% fire resist = +8%.
- Every bonus is visible under Active Effects (unless hidden by the install option) and always in
  the MCM.
- Summons ignore the summon limit.

## How each bonus is built
| Code | Meaning |
|---|---|
| **A** | **Ability** using one of the mod's own effects: a stat, resistance, regeneration or speed. Simplest. |
| **P** | **Perk**, copied from a vanilla perk that already does the same kind of thing (named in the table), with our numbers and conditions. |
| **S** | **Script** (Papyrus) needed, e.g. something that happens when you kill or loot. |
| **L** | **Later stage**: summons, powers and special effects (Stage 5). Shown as "not built yet" in the MCM until then. |
| **?** | Needs your decision (see the questions). |

"Magic" in your text = Skyrim's **Magicka**.

---

## Bloodline: a curious creature
| Option | How it works | Built as |
|---|---|---|
| Dragon | Fire spells/effects you cast deal +5% damage; +5% fire resistance | P (like Augmented Flames), A |
| Frost Dragon | Frost spells/effects you cast deal +5% damage; +5% frost resistance | P (like Augmented Frost), A |
| Dragon Priest | Shouts deal +5% damage; shout cooldown 5% shorter | P, A (shout recovery) |
| Daedroth | +5% fire resistance; unarmed attacks +5% damage | A, P (like Fists of Steel) |
| Xivilai | +5% fire resistance; melee weapons +5% damage | A, P (like Armsman/Barbarian) |
| Spider Daedra | Move 5% faster; **power:** summon two weak frostbite spiders for 30 s | A, **L** |
| Winged Twilight | Bows +5% damage (like Overdraw); 5% less fall damage | P, S (fall-damage script) |
| Golden Saint (Aureal) | Intimidation 5% easier (like Intimidation); +5% damage to the opposite sex | P, P (sex condition, like Allure) |
| Dark Seducer (Mazken) | Persuasion 5% easier (like Persuasion); +5% damage to the same sex | P, P |
| Werewolf | Unarmed +5% damage; +5 Stamina | P, A |
| Vampire Lord | Melee hits drain 2 Health, 2 Stamina and 2 Magicka from the target to you | P (hit spell) |
| Werebear | 5% less damage taken from any source (weapons, magic, everything); move 5% faster | P (incoming damage + spell magnitude), A |
| Lich | **Power:** summon a weak skeleton for 30 s; Magicka regenerates 5% faster | **L**, A |
| Giant | Power attacks +5% damage; move 5% faster | P, A |
| Hagraven | Spells cast 5% faster; +5 Magicka | **SKSE plugin** (casting speed), A |
| Troll | Health regenerates 5% faster; melee attacks +5% damage | A, P |

## Bloodline: a pact with a Divine
| Option | How it works | Built as |
|---|---|---|
| Akatosh | 5% less damage from dragons; Magicka regenerates 5% faster | P (attacker is a dragon), A |
| Arkay | +5 Health; Health regenerates 5% faster | A, A |
| Dibella | Speech skill levels 5% faster; persuasion 5% easier | A (skill rate), P |
| Julianos | 5% magic resistance; Magicka regenerates 5% faster | A, A |
| Kynareth | Wild animals ignore you unless you attack them first; +5 Stamina | S/faction, A |
| Mara | Restoration spells 5% stronger and 5% cheaper; persuasion 5% easier with the opposite sex | P (like Restoration perks), P (like Allure) |
| Stendarr | Shields block 5% more (like Shield Wall); +5% damage to daedra | P, P |
| Talos | Shouts +5% damage; shouts have a chance to summon a friendly Nord ghost warrior in iron armor for 30 s | P, **L** |
| Zenithar | Buy 5% cheaper, sell 5% higher (like Haggling) | P |

## Bloodline: a pact with a Daedric Prince
| Option | How it works | Built as |
|---|---|---|
| Azura | Killing an animal (not a person) recharges your equipped enchanted weapon by 5%; +10% damage during twilight (5–7 am and 6–8 pm) | S, P (time condition) |
| Boethiah | Persuasion and intimidation 5% easier; each NPC you kill gives a little XP to the weapon or magic skill you killed them with | P, S |
| Clavicus Vile | Speech levels 5% faster; buy 5% cheaper | A, P |
| Hermaeus Mora | All skills level 5% faster; start with the spell **Drain Knowledge** | A, **L** (the spell) |
| Hircine | +5% damage to animals; 5% less damage from animals | P, P |
| Jyggalag | +5% damage to bandits, Forsworn, and any NPC with a bounty | P (target conditions) |
| Malacath | Power attacks +5% damage and cost 5% less Stamina | P, P |
| Mehrunes Dagon | Destruction spells +5% stronger; two-handed power attacks +5% damage | P, P |
| Mephala | Poisons +5% damage and last 5% longer (like Poisoner / Concentrated Poison) | P |
| Meridia | +5% damage to the undead; 5% less damage from them | P, P |
| Molag Bal | Enemies you kill are soul trapped if you carry a fitting empty soul gem, and it gives Conjuration XP like casting Soul Trap; intimidation 5% easier | S or P (hit spell), P |
| Namira | New "Feed" option when activating a corpse: +10 Health, Stamina and Magicka for 30 s | **L** (activation choice + script) |
| Nocturnal | Move 5% faster while sneaking; pickpocket and lockpicking 5% easier (like Light Fingers / lock perks) | A (sneaking condition), P |
| Peryite | 5% poison resistance; 5% disease resistance | A |
| Sanguine | Persuasion 5% easier with the opposite sex; all drinks are twice as strong | P, S/P |
| Sheogorath | Random teleport to a stranger's house for 5 s and back; random flame/frost bursts hurting everyone near you, you included | **L** |
| Vaermina | Killing a sleeping enemy raises a friendly ghost that fights until destroyed | **L** |

## Family tree (races)
Each race's base bonus is **2%** (lowered from 3% for balance, 2026-12-05). A race in the tree gives its 2% **once**, plus the generation bonus of **every** pick of that race (Q1 = a).

| Race | How it works | Built as |
|---|---|---|
| Nord | +2% frost resistance | A |
| Imperial | +2% more gold found in containers (same method as vanilla Imperial Luck, which is a script) | S |
| Breton | +2% magic resistance | A |
| Redguard | +2% poison resistance | A |
| Orsimer | Heavy armor rating +2%; smithing improvements +2% | P (like Juggernaut / smithing perks) |
| Dunmer | +2% fire resistance | A |
| Bosmer | +2% poison and disease resistance | A |
| Altmer | +2 Magicka | A |
| Khajiit | Unarmed +2% damage | P |
| Argonian | +2% disease resistance; **water breathing if either parent pick is Argonian** | A, A |

Generation bonus (agreed earlier): ancestors **+1**, great-grandparents **+2**, grandparents **+3**,
parents **+4**, added to that race's percentage.

## Birth
| Option | How it works | Built as |
|---|---|---|
| A loving home | +5 Health, +5 Stamina, +5 Magicka | A |
| A bad home | Sneak, light armor and blocking each 2% better | P |
| Born mid-battle | +2 Health; heavy armor and melee damage each 2% better | A, P |
| You fell right out | Move 2% faster; +2 Stamina | A |
| Born in a library | +2 Magicka; Magicka regenerates 2% faster; Speech 2% better | A, P |

## Homeland
| Option | How it works | Built as |
|---|---|---|
| Skyrim | +3% frost resistance | A |
| Cyrodiil | Buy 2% cheaper, sell 2% higher | P |
| High Rock | Light armor rating +3% | P (like Agile Defender) |
| Hammerfell | Two-handed weapons +3% damage | P (like Barbarian) |
| Morrowind | +3% fire resistance | A |
| Summerset Isle | Magicka regenerates 3% faster | A |
| Valenwood | +3% damage to animals | P |
| Elsweyr | Move 3% faster while sneaking | A |
| Black Marsh | +3% poison and disease resistance | A |

## Youth
| Option | How it works | Built as |
|---|---|---|
| Market guard in training | Move 5% faster; armor slows you 8% less (like Conditioning / Unhindered) | A, P |
| Minor clerk | Skill books give more experience; find more scrolls in chests | S, S |
| Street thief | Pickpocket 10% easier; find a little more gold in containers | P, S |
| Budding alchemist | Potions you brew 10% stronger (like Alchemist); find more ingredients in containers | P, S |
| Inspired by a wizard | All spells 3% cheaper; spells cast 2% faster | P, **SKSE plugin** (casting speed) |
| A lord's helper | Persuasion and intimidation 5% easier | P |
| Saved by a healer | Healing spells heal 12% more (like Regeneration) and cost 6% less | P |
| Student of the Dwemer | Improve weapons and armor 7% better; soul gems recharge enchanted weapons 3% more (like Soul Squeezer) | P, P |

## Attraction and prejudice (already decided, 0.1.8)
Single race = double the group numbers. Built as **P** perks with "target's race" conditions.
- **Attraction** (group): persuasion 10% easier, prices 5% better with them.
- **Prejudice** (group): +5% damage dealt to them, 2% less damage taken from them, intimidation
  5% easier; buying, selling and persuasion with them 5% harder.
- **"No one":** persuasion 5% easier, shields block 5% more, armor rating +5%, healing spells
  5% cheaper. Built as P.

---

## Decisions (2026-12-05)
| # | Decision |
|---|---|
| 1 | Family tree: **(a)** the race's 2% counts once, plus the generation bonus of every pick of that race (the original idea). |
| 2 | Water breathing if **either** parent pick is Argonian. |
| 3 | Fall damage: a **basic script** that reduces fall damage (Winged Twilight). |
| 4 | Casting speed matters a lot to this mod, so we'll make **our own SKSE plugin** for it. |
| 5 | Kynareth: wild animals ignore you unless you attack them first. |
| 6 | Azura's twilight: 5–7 am and 6–8 pm. |
| 7 | Boethiah: each NPC kill gives a little XP to the weapon or magic skill used. |
| 8 | Birth bonuses on skills are **percentages** (that much better). Health/Stamina/Magicka numbers stay points. |
| 9 | Elsweyr: move 3% faster while sneaking. |
| 10 | Jyggalag: bandits, Forsworn, and NPCs with a bounty. |
| 11 | Molag Bal: automatic soul trap on kill with a fitting empty gem; it also gives Conjuration XP. |
| 12 | Werebear: 5% less damage from **any source** (changed back from "weapons + 5% magic resistance" on 2026-12-05). |
| 13 | Sanguine: **all** drinks are twice as strong. |
| — | Race base bonus lowered from **3% to 2%**. |

## Q1 explained: how family-tree picks add up
The tree has **8 picks**: a male and a female line for each of 4 generations. Each generation has
a bonus: ancestors **+1**, great-grandparents **+2**, grandparents **+3**, parents **+4**. Each race
gives **2%** of its bonus (e.g. Nord = frost resistance).

**Example family:**
- male line: Nord, Nord, Imperial, Nord
- female line: Breton, Breton, Breton, Breton

| Way of adding it up | Nord (frost resist) | Breton (magic resist) | Imperial (gold) | Everything Nord (max) |
|---|---|---|---|---|
| **(a) Race 2% once, plus each generation it appears in** | 2 + 1 + 2 + 4 = **9%** | 2 + 1 + 2 + 3 + 4 = **12%** | 2 + 3 = **5%** | 2 + 2×(1+2+3+4) = **22%** |
| **(b) Every pick gives 2% plus its generation** | (2+1) + (2+2) + (2+4) = **13%** | 3 + 4 + 5 + 6 = **18%** | 2 + 3 = **5%** | 8×2 + 20 = **36%** |
| **(c) Only the generation numbers** (the 2% is just a label) | 1 + 2 + 4 = **7%** | 1 + 2 + 3 + 4 = **10%** | **3%** | 2×(1+2+3+4) = **20%** |

The unique modifiers (Pure Blood +8, Favored +6, …) are on hold, but they would add on top of this.

**Decided: (a)**, the original idea. A mixed family still gets small bonuses from every race,
and a pure family tops out at 22%.

**Small text fixes** I'll make in the diagram text when we build: Jyggalag "those those who",
Street thief "you Find".

## Step 2 (perks, 0.3.0): how the design maps to Skyrim
Built as 73 perks modelled on vanilla perks. Each perk rides on an effect inside the choice's
ability, so it is listed under Active Effects (and the Hide option covers it).

Where Skyrim can't do exactly what the text says:
1. **Persuasion can't be a perk.** Vanilla's Persuasion perk changes the global speech-check
   difficulty, so it can't single out a race or sex. All persuasion parts (Dark Seducer,
   Dibella, Mara, Boethiah, Sanguine, A lord's helper, attraction, prejudice) move to step 3 as a
   script that helps while you talk to a matching person. Those choices say "Partly active".
2. **"Less damage from X"** covers weapon damage only: Skyrim can't tell who cast a spell at you.
   Exception: Akatosh also covers dragon breath (the 4 dragon breath effects are known).
3. **"More damage to X"** covers weapons, fists and fire/frost/shock spells.
4. **Jyggalag:** bandits, the Forsworn, and **bounty targets**. NPCs don't carry a bounty in Skyrim, but
   the Jarls' bounty quests (BQ01-BQ04: bandit leader, giant, dragon, Forsworn) keep their target in
   an alias. A script puts each running bounty's target into our own faction, which the perk checks
   (Rusted-1, 2026-12-05).
5. **Skyrim multiplies perk bonuses:** two +5% perks give +10.25%, not +10%.
6. Birth "2% better": sneak = 2% harder to detect (like Stealth); light/heavy armor = armor
   rating; blocking = blocks 2% more (like Shield Wall); speech (library) = 2% better prices.
7. Market guard "armor slows you 8% less" = armor weighs 8% less (Skyrim's armor slowdown comes
   from its weight).
8. Unarmed bonuses apply when both hands are empty.
9. Werebear: 5% less weapon damage and 5% less from damaging (fire/frost/shock) spells. Fall
   damage isn't included.


## Step 3 (scripts, 0.4.0): how the design maps to Skyrim
The bonuses a perk can't do run in `WAY_PlayerAlias` (numbers in `Tools/bonuses.py`, `SCRIPTS`).
Choices whose bonuses are all scripts (Kynareth's calm, Sanguine, Minor clerk, Imperial) also get an
Active Effects line, like the perk ones.

| Bonus | How it works |
|---|---|
| Persuasion (Dark Seducer, Dibella, Mara, Boethiah, Sanguine, A lord's helper, "No one", attraction, prejudice) | While you talk to someone, the four speech-check difficulties (the globals vanilla's Persuasion perk lowers by 30%) are lowered by the total % that applies to that person, and put back when the conversation ends. The %s add up; prejudice counts as negative. |
| Gold, ingredients, scrolls (Imperial, Street thief, Budding alchemist, Minor clerk) | Taking them from a container or a dead body gives that % more (a fraction becomes a chance). Not while trading, not from living people, and not from a container you put that kind of item into yourself (no put-back-and-take-again). |
| Skill books (Minor clerk) | Reading a skill book for the first time also gives 25% of a level in its skill. |
| Kills (Azura, Boethiah, Molag Bal) | A hidden "watcher" cloak on you puts a small effect on everyone within 200 feet, which sees what you hit them with and when you kill them. Boethiah: each person killed gives 3% of a level to the skill you used. Azura: each animal killed recharges your equipped enchanted weapons by 5% of a full charge. Molag Bal: the dead are soul trapped (vanilla's own TrapSoul) if you carry a fitting empty gem, plus Conjuration XP like casting Soul Trap. |
| Kynareth | A hidden cloak (100 feet) calms wild animals with Kyne's Peace's calm effect. An animal you hit is marked and fights normally from then on; your own animal companions are never calmed. |
| Sanguine | Every drink (a food that uses the drinking sound: ale, mead, wine...) is drunk twice: the mod adds and drinks one more copy. |
| Winged Twilight | 5% less fall damage is a **perk** after all (vanilla's Cushioned works the same way), not a script. |
| Imperial | Vanilla's own Imperial Luck is a leveled list of 2-10 extra gold on some bodies, which can't scale with the family tree, so ours is the container script: 2% + generation bonuses. |

Numbers the design didn't give (picked, approved by Rusted-1 2026-12-05): Street thief **5%** gold, Budding alchemist
**10%** ingredients, Minor clerk **25%** scrolls and **25% of a level** per book, Boethiah **3% of a
level** per kill.

Limits:
1. Persuasion uses the person you're talking to when the conversation opens.
2. Drinks with lasting effects (some mods' drinks) can't stack in Skyrim, so drinking twice
   only helps their instant part (vanilla drinks are all instant).
3. Kills only count while the target is in watcher range (200 feet), which covers bows and spells.
4. "No one" (prejudice) now has its bonuses: persuasion 5% (script), block 5%, armor 5% and healing
   spells 5% cheaper (perks). Until 0.4.0 it was wrongly treated as a choice with no bonuses.

## Faster spellcasting (SKSE plugin, 0.5.0)
Hagraven (5%) and Inspired by a wizard (2%) are a `cast_speed` script bonus that `WAY_PlayerAlias`
passes to the mod's own SKSE plugin, `WhoAreYou.dll` (decision 4; source in `Plugin/`, plan and
research in `Casting_Speed_Plugin_Plan.md`).

| | |
|---|---|
| What's faster | Spells cast from your hands: the time until the spell is ready is divided by (1 + bonus). A 2 s charge takes 1.905 s with 5%, 1.869 s with 7%. |
| Not affected | NPCs, shouts, powers, scrolls, staffs. The hand animation itself isn't sped up. |
| Adds up | Like the other bonuses: both choices = 7%. |
| Without the DLL | Nothing breaks. The MCM says those two choices are "Partly active" because the plugin isn't loaded. |
| Active Effects | Hagraven gets a "Hagraven's Quickness" line; Inspired by a wizard's existing "Wizard's Example" text now mentions it. |

The plugin is GPL-3.0-or-later because it's built with CommonLibSSE-NG. The rest of the mod isn't
affected, and the package includes the license and a pointer to the source.
