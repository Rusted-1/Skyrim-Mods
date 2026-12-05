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
| Winged Twilight | Bows +5% damage (like Overdraw); 5% less fall damage | P, **? Q3** |
| Golden Saint (Aureal) | Intimidation 5% easier (like Intimidation); +5% damage to the opposite sex | P, P (sex condition, like Allure) |
| Dark Seducer (Mazken) | Persuasion 5% easier (like Persuasion); +5% damage to the same sex | P, P |
| Werewolf | Unarmed +5% damage; +5 Stamina | P, A |
| Vampire Lord | Melee hits drain 2 Health, 2 Stamina and 2 Magicka from the target to you | P (hit spell) |
| Werebear | 5% less damage taken; move 5% faster | P (like Agile Defender), A — **Q12** |
| Lich | **Power:** summon a weak skeleton for 30 s; Magicka regenerates 5% faster | **L**, A |
| Giant | Power attacks +5% damage; move 5% faster | P, A |
| Hagraven | Spells cast 5% faster; +5 Magicka | **? Q4**, A |
| Troll | Health regenerates 5% faster; melee attacks +5% damage | A, P |

## Bloodline: a pact with a Divine
| Option | How it works | Built as |
|---|---|---|
| Akatosh | 5% less damage from dragons; Magicka regenerates 5% faster | P (attacker is a dragon), A |
| Arkay | +5 Health; Health regenerates 5% faster | A, A |
| Dibella | Speech skill levels 5% faster; persuasion 5% easier | A (skill rate), P |
| Julianos | 5% magic resistance; Magicka regenerates 5% faster | A, A |
| Kynareth | Animals don't attack you; +5 Stamina | **? Q5**, A |
| Mara | Restoration spells 5% stronger and 5% cheaper; persuasion 5% easier with the opposite sex | P (like Restoration perks), P (like Allure) |
| Stendarr | Shields block 5% more (like Shield Wall); +5% damage to daedra | P, P |
| Talos | Shouts +5% damage; shouts have a chance to summon a friendly Nord ghost warrior in iron armor for 30 s | P, **L** |
| Zenithar | Buy 5% cheaper, sell 5% higher (like Haggling) | P |

## Bloodline: a pact with a Daedric Prince
| Option | How it works | Built as |
|---|---|---|
| Azura | Killing an animal (not a person) recharges your equipped enchanted weapon by 5%; +10% damage during twilight | S, P (time condition) — **? Q6** |
| Boethiah | Persuasion and intimidation 5% easier; "2% more experience when you kill an NPC" | P, **? Q7** |
| Clavicus Vile | Speech levels 5% faster; buy 5% cheaper | A, P |
| Hermaeus Mora | All skills level 5% faster; start with the spell **Drain Knowledge** | A, **L** (the spell) |
| Hircine | +5% damage to animals; 5% less damage from animals | P, P |
| Jyggalag | +5% damage to lawbreakers: bandits, Forsworn, and other outlaw factions | P (target faction list) — **? Q10** |
| Malacath | Power attacks +5% damage and cost 5% less Stamina | P, P |
| Mehrunes Dagon | Destruction spells +5% stronger; two-handed power attacks +5% damage | P, P |
| Mephala | Poisons +5% damage and last 5% longer (like Poisoner / Concentrated Poison) | P |
| Meridia | +5% damage to the undead; 5% less damage from them | P, P |
| Molag Bal | Enemies you kill are soul trapped if you carry a fitting empty soul gem; intimidation 5% easier | S or P (hit spell), P — **? Q11** |
| Namira | New "Feed" option when activating a corpse: +10 Health, Stamina and Magicka for 30 s | **L** (activation choice + script) |
| Nocturnal | Move 5% faster while sneaking; pickpocket and lockpicking 5% easier (like Light Fingers / lock perks) | A (sneaking condition), P |
| Peryite | 5% poison resistance; 5% disease resistance | A |
| Sanguine | Persuasion 5% easier with the opposite sex; alcoholic drinks are twice as strong | P, S/P — **? Q13** |
| Sheogorath | Random teleport to a stranger's house for 5 s and back; random flame/frost bursts hurting everyone near you, you included | **L** |
| Vaermina | Killing a sleeping enemy raises a friendly ghost that fights until destroyed | **L** |

## Family tree (races)
Each pick adds that race's bonus. **How picks add up is Q1.**

| Race | How it works | Built as |
|---|---|---|
| Nord | +3% frost resistance | A |
| Imperial | +3% more gold found in containers (same method as vanilla Imperial Luck, which is a script) | S |
| Breton | +3% magic resistance | A |
| Redguard | +3% poison resistance | A |
| Orsimer | Heavy armor rating +3%; smithing improvements +3% | P (like Juggernaut / smithing perks) |
| Dunmer | +3% fire resistance | A |
| Bosmer | +3% poison and disease resistance | A |
| Altmer | +3 Magicka | A |
| Khajiit | Unarmed +3% damage | P |
| Argonian | +3% disease resistance; **water breathing if one of your parents is Argonian** | A, A — **Q2** |

Generation bonus (agreed earlier): ancestors **+1**, great-grandparents **+2**, grandparents **+3**,
parents **+4**, added to that race's percentage.

## Birth
| Option | How it works | Built as |
|---|---|---|
| A loving home | +5 Health, +5 Stamina, +5 Magicka | A |
| A bad home | Sneak, light armor and blocking each 2% better | P — **? Q8** |
| Born mid-battle | +2 Health, heavy armor and melee damage each a bit better | A, P — **? Q8** |
| You fell right out | Move 2% faster; Stamina +2 | A — **? Q8** |
| Born in a library | +2 Magicka, Magicka regenerates 2% faster, Speech +2 | A — **? Q8** |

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
| Elsweyr | "Sneak 3% faster" | A — **? Q9** |
| Black Marsh | +3% poison and disease resistance | A |

## Youth
| Option | How it works | Built as |
|---|---|---|
| Market guard in training | Move 5% faster; armor slows you 8% less (like Conditioning / Unhindered) | A, P |
| Minor clerk | Skill books give more experience; find more scrolls in chests | S, S |
| Street thief | Pickpocket 10% easier; find a little more gold in containers | P, S |
| Budding alchemist | Potions you brew 10% stronger (like Alchemist); find more ingredients in containers | P, S |
| Inspired by a wizard | All spells 3% cheaper; spells cast 2% faster | P, **? Q4** |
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

## Questions for you
1. **Family tree math.** Say you have Nord ancestors (+1) and a Nord parent (+4). Which?
   - **(a) Race bonus once, plus every generation bonus:** 3% + 1 + 4 = **8%** frost resist.
     *(my suggestion)*
   - **(b) Every pick adds the full race bonus plus its generation:** (3+1) + (3+4) = **11%**.
2. **Argonian water breathing:** "if a parent" means **either** parent pick (male or female line)
   is Argonian? *(my suggestion: yes)*
3. **Fall damage (Winged Twilight):** Skyrim has no built-in way to reduce fall damage. Options:
   **(a)** a script that gives back 5% of fall damage right after you land; **(b)** swap it for
   something similar, e.g. "jump 5% higher". *(my suggestion: b)*
4. **Spell casting speed (Hagraven, Inspired by a wizard):** Skyrim can't make spells cast faster
   without an extra SKSE plugin. Replace with **"spells cost X% less"**, or **"Magicka regenerates
   X% faster"**? *(my suggestion: cost less)*
5. **Kynareth, "animals no longer attack you":** **(a)** wild animals ignore you unless you attack
   them first *(my suggestion)*, or **(b)** they're fully friendly and never fight you.
6. **Azura, "twilight":** which hours? *(my suggestion: 5–7 am and 6–8 pm)*
7. **Boethiah, "2% more experience when you kill an NPC":** Skyrim gives no XP for kills. Options:
   **(a)** each NPC you kill gives a little XP to the weapon or magic skill you killed them with
   *(my suggestion)*; **(b)** all skills level 2% faster.
8. **Birth numbers: points or percent?** For example, "+2 to heavy armor": +2 **skill levels**, or
   heavy armor **2% better**? My suggestion: where you wrote **%**, it means "that much better";
   where you wrote a plain number for Health/Stamina/Magicka, it's **points**; plain numbers on
   skills ("+2 speech", "+2 heavy armor") are **skill levels**.
9. **Elsweyr, "sneak 3% faster":** **move 3% faster while sneaking** *(my suggestion)*, or the Sneak
   skill levels 3% faster?
10. **Lawbreakers (Jyggalag):** who counts? *(my suggestion: **bandits and Forsworn**, plus any
    NPC who attacks you while they have a bounty. Necromancers, vampires, warlocks and Thalmor
    are left out unless you want them in.)*
11. **Molag Bal soul trap:** every enemy you kill is soul trapped automatically when you carry a
    fitting empty soul gem, like casting Soul Trap on them. OK?
12. **Werebear, "resist 5% of all damage":** weapons only, or weapons **and** 5% magic resistance?
    *(my suggestion: both)*
13. **Sanguine, "effects from drinks are doubled":** alcoholic drinks only (ale, mead, wine…)?
    *(my suggestion: yes)*

**Small text fixes** I'll make in the diagram text when we build: Jyggalag "those those who",
Street thief "you Find".
