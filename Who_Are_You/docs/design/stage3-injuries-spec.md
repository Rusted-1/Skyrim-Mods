# Who Are You? – Stage 3 step 3: Injuries and Losses (spec)

**Status: answered by Rusted-1 (2026-12-06); build step 1 PASSED with 0.9.1 (2026-12-06), step 2 PASSED with 0.9.2 (2026-12-06). Done.** See "Decisions" at the end.

The last Bad moments: 13 **Injuries** and 2 **Losses**. Like every other choice, each one is an
ability you get when your story is written, listed under Active Effects with its own text, and
covered by the Hidden Bonuses option. Injuries are **permanent**: no healing and no upsides
(decided in Stage 1).

How each piece is made:
- **A** = an ability (like the fear penalties: Stamina, Magicka, speed, regeneration, carry weight)
- **P** = a perk modelled on a vanilla one (damage, spell cost, skill learning, potion strength)
- **S** = a script (things that happen at a moment: eating, crafting, shouting, casting)
- **D** = the mod's SKSE plugin, WhoAreYou.dll (things Papyrus can't do)
- **?** = needs your answer first (see "Questions")

## Injuries

| Injury | What the design says | How |
|---|---|---|
| Trying to breathe water | -25 Stamina, Stamina regenerates 20% slower, 10% slower | A |
| Ate the alchemist's shop | every minute, a random effect that an ingredient gives, for 5 seconds | S, **?1** |
| The belly flop | -20 carry weight, Stamina regenerates 15% slower | A |
| Melted the forge | Smithing levels 25% slower; making something: 25% chance it becomes an iron dagger, 10% chance you catch fire (1 fire damage per second for 10 s) | P + S, **?2** |
| Allergic to the sun | in direct sunlight: 1 fire damage per second, 15% slower, Stamina regenerates 20% slower | A + S, **?3** |
| Can't swim | in water or rain: 15% slower; you sink if you stop moving in water | A, sinking **?4** |
| A weak stomach | eating raw meat: 3 poison damage per second for 8 s, 5% slower, no Stamina regeneration for those 8 s | S, **?6** |
| The Fus mishap | shouting: a random chance to spawn 5 hostile mudcrabs and/or spiders | S, **?5** |
| Down the stairs | 15% slower, jumping costs 10 Stamina | A + S |
| The snapped bowstring | bows draw and melee weapons swing 15% slower, and deal 5% less damage | A + P |
| Magic makes you sick | -50 Magicka, spells cost 50% more and take twice as long to charge; 10% chance per spell to catch fire (3 damage per second for 5 s) | A + P + D + S |
| Alchemy disaster | potions 25% weaker; sometimes no ingredient when harvesting; sometimes paralyzed with 2 shock damage per second for 5 s when making a potion | P + S, **?7** |
| Headbutting rocks | skills level 1.5 times as slowly; speech always 25% worse; 5% more damage to the head | P, **?8** |

## Losses (only after their good moment)

| Loss | Comes after | What the design says | How |
|---|---|---|---|
| Foxy passes away | Foxy | 5% less damage to small animals | P, **?9** |
| The Dwemer trap | Lost in a Dwemer factory | in a Dwemer ruin with a companion: -10 Stamina, Stamina regenerates 12% slower | A + S, **?10** |

## Notes on the "how"
- **Slower Stamina regeneration** is a negative Fortify Stamina Regen, hidden like the fear
  penalties; the injury's own text describes it.
- **Jumping costs Stamina:** the script hears the player's jump animation and takes 10 Stamina.
  You can still jump with less than 10.
- **Slower bows and swings:** melee uses Skyrim's weapon speed; bow draw speed has a different
  mechanism in Skyrim, so it needs an in-game test (I'll find another way if the first doesn't work).
- **Twice as long to charge spells:** the DLL already makes spells charge faster (Hagraven, Inspired
  by a Wizard); it can make them slower the same way.
- **Catching fire** (Melted the forge, Magic makes you sick) is a small fire spell cast on you, so
  fire resistance lowers it like any fire damage.
- **Rain** = outdoors while the weather is rainy (Skyrim's own weather type), the same check
  vanilla uses.
- **A Dwemer ruin** = indoors in a location Skyrim marks as a Dwemer ruin (the same kind of check
  as the caves fear). **A companion** = someone following you (Skyrim's own follower count).
- **The testing tools:** the Testing page gets an "Injuries" section like the fears: give yourself any
  or all injuries and losses, plus buttons to set off the moment ones (a minute of the alchemist's
  shop, a Fus mishap, raw meat to eat).

## Questions
Each has my suggestion; "yes to all suggestions" is a fine answer.

1. **Ate the alchemist's shop.** Skyrim's ingredients have 55 different effects, including harmful
   ones (Paralysis, Frenzy, Damage Health, Weakness to Fire) and Invisibility.
   *Suggestion:* all 55, at the weakest strength an ingredient gives that effect, for 5 seconds,
   once a minute (never while a menu is open). Should Paralysis and Frenzy be left out?
2. **Melted the forge: what is "making something"?**
   *Suggestion:* anything made at a forge (weapons, armor, jewelry) or a tanning rack. Not smelting
   ore, not improving at a grindstone or workbench. Both chances are rolled for each item made.
3. **Allergic to the sun: what is "direct sunlight"?**
   *Suggestion:* outdoors, in daytime, when the weather is clear or cloudy (not rain, snow or fog).
   Inside, at night or in a storm you're fine.
4. **Can't swim: sinking.** Skyrim always keeps a swimming player at the surface, so there's no
   simple way to sink. Options:
   a. Research a way in the DLL to pull you under while you stop moving (most work, may not be
      possible).
   b. When you stop moving in water you start drowning, as if under water (your breath runs out
      and you lose Health), until you move again.
   c. Leave sinking for later; build only the 15% slower now ("Partly active").
   *Suggestion:* b.
5. **The Fus mishap.**
   *Suggestion:* 10% chance per shout (the same as Talos' ghost), any shout, 5 creatures: a random
   mix of mudcrabs and small frostbite spiders, levelled to you. Did you mean every shout, or only
   Unrelenting Force ("Fus")?
6. **A weak stomach: what is raw meat?** Skyrim's "raw food" tag is unreliable (it marks some
   cooked food too), so I'd list the items myself.
   *Suggestion:* raw beef, chicken breast, dog meat, horker meat, horse meat, leg of goat, mammoth
   snout, pheasant breast, raw rabbit leg and venison. Should salmon meat and clam meat (fish and
   shellfish) count too?
7. **Alchemy disaster: the chances.**
   *Suggestion:* 25% chance a plant gives you nothing when you harvest it; 10% chance per potion
   you make to be paralyzed and shocked. The game is paused while you make potions, so it would
   happen when you leave the alchemy table. "Potions 25% weaker" = potions you make (like the
   Alchemist perk in reverse), not potions you buy or find.
8. **Headbutting rocks.**
   a. "Speech always reduced by 25%": your Speech skill is 25% lower, or persuasion is 25% harder
      and prices 25% worse? *Suggestion:* persuasion and prices, the way other choices already
      change them.
   b. "5% more damage to the head": Skyrim doesn't know where a hit lands (there are no head hits).
      Drop it, or replace it? *Suggestion:* 5% more damage from sneak attacks and power attacks.
9. **Foxy passes away: which animals are "small"?**
   *Suggestion:* foxes, skeevers, rabbits, mudcrabs, chickens, dogs and goats (not wolves, deer,
   bears or other big animals).
10. **The Dwemer trap: is a dog a companion?** *Suggestion:* yes, any follower: people and animal
    companions (not horses).

## Build steps (after the answers)
1. The ability and perk parts of every injury and loss, and the Testing page's Injuries section.
2. The script and DLL parts (the alchemist's shop, the forge, the sun damage, swimming, raw meat,
   the Fus mishap, jumping, catching fire, the alchemy disaster, the Dwemer trap).

## Decisions (Rusted-1, 2026-12-06)
1. **Ate the alchemist's shop:** all ingredient effects **except Frenzy** (Paralysis stays), at the
   weakest strength, 5 seconds, once a minute.
2. **Melted the forge:** only things made **at a forge**. Not tanning racks, smelters, grindstones
   or workbenches.
3. **Allergic to the sun:** direct sunlight as suggested (outdoors, daytime, clear or cloudy).
4. **Can't swim:** no sinking. Instead you are **greatly slowed while swimming** (picked: 50%
   slower), plus the 15% in rain.
5. **The Fus mishap:** **every shout**, 10% chance, 5 mixed mudcrabs and small spiders at your level.
6. **A weak stomach:** the raw meats listed, **plus salmon meat and clam meat** (anything uncooked).
7. **Alchemy disaster:** as suggested: 25% chance of no ingredient when harvesting, 10% chance per
   potion of paralysis + shock (when you leave the table), only potions you make are 25% weaker.
8. **Headbutting rocks:** as suggested ("what I had originally intended"): persuasion 25% harder and
   prices 25% worse; the head damage becomes 5% more damage from sneak attacks and power attacks.
9. **Foxy passes away:** the small animals as suggested.
10. **The Dwemer trap:** any follower counts (people and animal companions, not horses).

Also: the Falmer's Conquered perk changes from 3 m to **1.5 m** ("3 meters was a little larger
than what I had intended").

## Build step 2 (0.9.2): how the moment parts work
- **Ate the alchemist's shop:** 54 spells (every ingredient effect in Skyrim.esm but Frenzy), each at
  the weakest magnitude an ingredient gives it, 5 seconds (instant ones stay instant). The player
  script casts a random one every 60 seconds of real play (not in menus).
- **A weak stomach:** eating one of 13 raw foods casts 3 poison damage per second, 5% slower and no
  Stamina regeneration for 8 seconds (vanilla ingredient effects).
- **The Fus mishap:** every shout, 10%: 5 from vanilla's leveled mudcrab and small frostbite spider
  lists, in front of you, attacking. The previous batch is removed once dead or left behind.
- **Down the stairs:** the player's "JumpUp" animation event takes 10 Stamina.
- **Allergic to the sun:** a hidden 1-per-second Health drain in the ability, with the sunlight
  conditions, resisted by Fire Resistance.
- **Melted the forge / Alchemy disaster:** WhoAreYou.dll hears Skyrim's "item crafted" event; things
  made while using a forge (or the Skyforge), and potions/poisons, go to the player script, which rolls
  the chances. The fire and the paralysis come when the crafting menu closes.
- **Alchemy disaster, harvesting:** the DLL hears Skyrim's "item harvested" event and takes the plant's
  ingredient back (two with Green Thumb).
- **Magic makes you sick:** the existing casting-speed hook now also multiplies the charge time by 2.
  Catching fire: 10% per spell cast from a hand (not scrolls, staffs or powers).
- **Testing page:** "Injury moments": chances always happen, an alchemist's shop effect now, a Fus
  mishap now, raw beef, catch fire now.
