# Who Are You? – Stage 3 testing

**Step 1 (fears and kill tracking): PASSED 2026-12-06 with 0.7.3.**
**Step 2 (the Conquered perks' "now" parts): PASSED 2026-12-06 with 0.8.1.**
**Step 3, part 1 (Injuries and Losses: abilities and perks): PASSED 2026-12-06 with 0.9.1** (0.9.0's always-on speed didn't apply; Rusted-1: "It all worked").
**Step 3, part 2 (the moment parts): PASSED 2026-12-06 with 0.9.2** (Rusted-1: "It works.").
**Stage 3 is complete.**

## Injuries and Losses, part 2 (build 0.9.2)

The moment parts. All 15 injuries and losses are now fully built ("Active" in Your story).
Fastest way: MCM > Testing > **Add all injuries and losses**, then turn on **Chances always happen**
(Injury moments section) so every chance happens every time. Turn it off to check the normal chances.

### Before you start
- [x] Install `Outputs\Who Are You 0.9.2.zip`, **new game**, write any story, add all injuries.
- [x] Active Effects now also lists Alchemical Hiccups, Weak Stomach and Fus Mishap, and the texts of
      Forge Burns, Sun Allergy, Bad Legs, Magic Sickness and Botched Alchemy mention the new parts.

### What to check
- [x] **Alchemical Hiccups** (Ate the alchemist's shop): about once a minute a random ingredient effect
      for 5 seconds (Active Effects; some are instant, like Restore Health). Never Frenzy; Paralysis
      can happen. "Alchemist's shop: an effect now" gives one right away.
- [x] **Weak Stomach**: "Get raw beef to eat", eat it: 3 poison damage per second for 8 seconds,
      slightly slower, Stamina doesn't refill. Cooked meat does nothing.
- [x] **Fus Mishap**: shout (any shout). With "Chances always happen" on, 5 mudcrabs and/or small
      frostbite spiders appear in front of you and attack. "Fus mishap now" does it right away.
- [x] **Bad Legs** (Down the stairs): each jump takes 10 Stamina.
- [x] **Sun Allergy**: outdoors on a clear or cloudy day you lose 1 Health per second (less with fire
      resistance); indoors, at night or in rain/snow it stops.
- [x] **Forge Burns** (Melted the forge): make something at a forge. With chances on, it turns into
      an iron dagger, and when you leave the forge you burn (1 damage per second for 10 seconds).
      Tanning racks, smelters, grindstones and workbenches do nothing.
- [x] **Magic Sickness**: spells take about twice as long to charge (`WhoAreYou.log`: "charge 0.500 s
      -> 1.000 s"-style lines). With chances on, every spell cast sets you on fire (3 per second for
      5 seconds). "Magic sickness: catch fire now" does it right away. Scrolls and staffs don't.
- [x] **Botched Alchemy**: with chances on, picking a plant gives nothing ("It crumbled in your hands.
      You got nothing."); making a potion and leaving the alchemy lab paralyzes you for 5 seconds
      while you take 2 shock damage per second.
- [x] Turn "Chances always happen" off: the chances are back to normal (forge 25% / 10%, shouts 10%,
      spells 10%, plants 25%, potions 10%).
- [x] "Reset my story" removes everything (no more jump cost, hiccups or crafting effects).

## 0.9.1 – retest of the injuries (after "they don't seem to work")

Found and fixed: a speed change that is always on (Damaged Lungs, Bad Legs, the daedra summon
boost) never applied, because Skyrim only refreshes speed when carry weight changes too. Only the
speed changes that depend on a place (Sun Allergy, Can't Swim, caves) had that refresh before.
New: each injury the Testing page adds writes a line to
`Documents\My Games\Skyrim Special Edition\SKSE\WhoAreYou.log` with your Stamina, Magicka, carry
weight, speed, Stamina regeneration and weapon speed **before and after**, so we can see which
part doesn't change.

- [x] Install `Outputs\Who Are You 0.9.1.zip`, **new game**, write any story.
- [x] MCM > Testing > add the injuries **one at a time**, then send me `WhoAreYou.log` (or tell me
      which ones did nothing and what you looked at: Active Effects, the stats screen, walking speed).
- [x] The rest of the 0.9.0 list below.
- [x] Descriptions in the creator now match what is built (e.g. Can't swim, Headbutting rocks), and
      every fear says how many kills overcome and conquer it.

## Injuries and Losses, part 1 (build 0.9.0, Stage 3 step 3)

Spec and Rusted-1's answers: docs/design/stage3-injuries-spec.md. This build has the parts that are always on
(or on in a place: sunlight, rain, water, a Dwemer ruin). The parts that happen at a moment (eating,
crafting, shouting, casting, harvesting, jumping, catching fire, sun damage) come in part 2, so
"Ate the alchemist's shop", "A weak stomach" and "The Fus mishap" aren't in yet.

### Before you start
- [x] Install `Outputs\Who Are You 0.9.1.zip` (Testing tools, Show), SSEEdit *Check for Errors*,
      **new game**.
- [x] Write any story, then MCM > Testing > **Add all injuries and losses** (12 rows, all say
      "Added" afterwards). Magic > Active Effects lists each one with its text.

### What to check
- [x] **Damaged Lungs** (Trying to breathe water): 25 less Stamina; it refills slower; you walk and
      run slower.
- [x] **Broken Ribs** (The belly flop): carry weight 20 lower (Inventory).
- [x] **Forge Burns** (Melted the forge): Smithing levels up slower than before (rough check).
- [x] **Sun Allergy**: outdoors on a clear or cloudy day you're slower; indoors, at night, or in rain
      or snow you're back to normal. (`set gamehour to 12` / `fw 81a` for clear weather, `fw 10a241`
      for rain.)
- [x] **Can't Swim**: swimming is about half speed; out of the water in the rain you're 15% slower.
- [x] **Bad Legs** (Down the stairs): slower (the jump cost is part 2).
- [x] **Cut Fingers** (The snapped bowstring): swings and bow draws are slower.
      `player.getav weaponspeedmult` says **0.85**. If you have Quick Shot, it should say 1.15.
- [x] **Magic Sickness**: 50 less Magicka; spells cost 50% more (the slower charging and catching
      fire are part 2).
- [x] **Botched Alchemy**: a potion you make is weaker than the same potion before (rough check).
- [x] **Brain Damage** (Headbutting rocks): prices in shops are worse; persuasion is harder.
- [x] **Foxy's Memory**: you still kill skeevers, just slightly slower (hard to see; check nothing
      seems off).
- [x] **Dwemer Dread**: in a Dwemer ruin (`coc Mzinchaleft01`) with a follower (or a dog): 10 less
      Stamina; without a follower, or outside the ruin: normal.
- [x] **Falmer conquered**: now 1.5 m instead of 3 m (Testing > Add the Falmer fear, Jump to 60, then
      sneak near spawned Falmer).
- [x] "Reset my story" removes the injuries you added.
- [x] With an injury chosen in the creator itself, it shows "Active" or "Partly active" in Your story,
      and its ability is there.


## The Conquered perks (build 0.8.1, Stage 3 step 2)

0.8.1 = 0.8.0 with the testing tools on their own MCM page, where you can give yourself any or all of
the fears (Rusted-1, 2026-12-06: "That will make it go faster").

**0.8.1 PASSED in game 2026-12-06** (Rusted-1: "it all works"). **STAGE 3 STEP 2 COMPLETE.**

### Before you start
- [x] In Vortex, remove the old Who Are You? and install `Outputs\Who Are You 0.8.1.zip`. Pick
      **Testing tools** on the last page, and **Show** for Active Effects.
- [x] Run SSEEdit *Check for Errors* on `WhoAreYou.esp`.
- [x] Start a **new game** (the player alias has new properties).

### What's new
When a fear's count reaches its **Conquered** number (the total: 75 bandits, not 75 more after
overcoming), you get "Fear conquered: bandits." and the fear's Conquered perk. Only the "now" parts
are in; the rest come in Stage 5. Wolves, bears and werewolves only give the notification for now.

| Fear | Conquered at | What you get now |
|---|---|---|
| Bandits | 75 | while fighting bandits: 10% faster, 10% more damage to them; a bandit-camp chest you open for the first time has 50% more gold and gems |
| The Falmer | 60 | they can't detect you sneaking more than 3 m away; 10% more damage to them; their poisons 10% weaker |
| Caves | 30 cleared | in caves and dungeons: 10% faster, +20 Stamina, +20 Magicka |
| Spiders | 90 | frostbite spider venom does nothing to you; 10% less damage from spiders |
| Daedra | 30 | one more daedra summon; 20% more damage to daedra; daedra summoning spells 15% cheaper; your summons take 10% less damage and move 5% faster |
| Vampires | 24 | 10% more damage to vampires |
| Magic users | 45 | +20 Magicka; spells 5% stronger and 20% cheaper |
| The undead | 120 | one more undead summon or raised corpse; undead summoning 15% cheaper and twice as fast to cast; your summons deal 10% more damage and take 10% less |
| The Forsworn | 75 | while fighting them: 15% faster; 10% more damage to them, 10% less from them; their armor 15% weaker |
| Wolves, bears, werewolves | 60 / 30 / 24 | the notification only (their perks come in Stage 5) |

### 0. The Testing page (new in 0.8.1)
- [x] The MCM has a second page, **Testing**. "Your Story" no longer shows the testing buttons
      (Reset my story is still there).
- [x] Every fear has a row, in your story or not. Selecting a fear that says "Add it" gives it to
      you: its row shows "0 / 25", its penalty is on (Active Effects) and it appears under Your
      fears on the Your Story page.
- [x] **Add all fears** gives you every fear at once.
- [x] A fear you have gets a second row: "Add 5 to the count" and **"Jump to N"** (sets the count to
      the next number: first the overcome one, then the Conquered one).
- [x] Kills of a fear you added count, even if your story had no fear (the kill watcher is added
      with it).
- [x] Gear: "Learn Soul Trap, get 5 soul gems" and "Learn Conjure Flame Atronach" are always there.
- [x] "Reset my story" removes the added fears, their penalties and Conquered perks.
- [x] Reinstall with **No testing tools**: the Testing page is gone.

### 1. Conquering (try two or three fears)
- [x] MCM > Testing: "Jump to 25" overcomes bandits, then the button says "Jump to 75". At 75:
      "Fear conquered: bandits." (both messages show if one jump passes both numbers).
- [x] MCM > Your fears: the row says **Conquered**; highlighting it says you have the perk.
- [x] Active bonuses: "Fear: Bandits (conquered)" (only for a fear from your story: fears added on the Testing page aren't listed there).
- [x] Magic > Active Effects: "Bandits Conquered" with its text (Hidden Bonuses: not shown).
- [x] Wolves, bears or werewolves: only the notification, and the row says Conquered.
- [x] Killing more after conquering changes nothing.
- [x] Save, load: still conquered, the perk is still there.
- [x] "Reset my story" removes the Conquered perk and clears the counts.
- [x] In "Your story", highlight Trapped in a cave or The melted magician: now **Active**. The others
      still say "Partly active" (their Conquered perks have later parts).

### 2. The perks
- [x] **Bandits:** fighting bandits you run faster (it stops a few seconds after the fight).
  - [x] In a bandit camp you haven't been to (Swindler's Den, if you didn't open its chests yet in
        this save): the first opening of a chest shows more gold (and gems) than usual. Opening it
        again adds nothing. `WhoAreYou.log`: "Bandit camp container ...: added N gold/gem item(s)".
- [x] **The Falmer:** sneak near Falmer (spawn 3): more than about 3 steps away they don't notice
      you, even in the open; closer, they can. *(Passed.)*
- [x] **Caves:** in a cave you're faster with +20 Stamina and Magicka; outside, back to normal.
- [x] **Spiders:** a frostbite spider's bite or spit doesn't poison you.
- [x] **Daedra:** with Conjure Flame Atronach (testing tools) you can have **two** atronachs out at
      once. Its cost is lower than before (the Magicka cost shown in the spell menu).
  - [x] Your atronach moves a little faster (hard to see) and the log is quiet; just check nothing
        seems off.
- [x] **The undead:** with Raise Zombie (`player.addspell 7e8e1`) you can raise **two** corpses; the
      spell charges about twice as fast. `WhoAreYou.log`: "Raise Zombie (... hand): charge ... s".
  - [x] Optional, Twin Souls (`player.addperk d5f1c`): with it, three summons of a kind at once.
- [x] **Magic:** +20 Magicka in the stats; spells cost less than before.
- [x] **Forsworn:** faster while fighting them; nothing seems off with their damage.

### 3. Nothing else broke
- [x] The fear penalties and overcoming still work as in 0.7.3.
- [x] Stage 2 bonuses still work (powers, gold finding, kill XP).

## Fears and kill tracking (build 0.7.3, Stage 3 step 1)

**Status (2026-12-06):** 0.7.1 PASSED in game: all 12 fears, counting, overcoming, the MCM and soul
trapping work (sections 1-4 ticked). Rusted-1: losing bandit loot as you pick it up is "super
annoying", and testing should be quicker. 0.7.2 cuts the bandit loot before you see it and adds
testing tools; 0.7.3 makes the tools an install option.

**0.7.3 PASSED in game 2026-12-06** (Rusted-1: "it all works"): the testing tools, the bandit loot cut
on bodies and in camp chests, and the rest. **STAGE 3 STEP 1 COMPLETE.** Reaching a Conquered number
does nothing yet: the Conquered perks are step 2.

0.7.1 replaces 0.7.0 (not tested): Kidnapped by necromancers now blocks **filling** soul gems,
while filled gems you find, buy or are given still work (Rusted-1, 2026-12-06). How:
docs/design/soul-trap-block-plan.md.

### Before you start
- [x] In Vortex, remove the old Who Are You? and install `Outputs\Who Are You 0.7.3.zip`.
      On the installer's last page, **Testing tools**, pick **Testing tools**.
      Choose **Show** for Active Effects.
- [x] Run SSEEdit *Check for Errors* on `WhoAreYou.esp`.
- [x] Start a **new game**. 0.7.2 gives the player alias new properties (the testing tools), which
      an old save may not pick up.

### What's new
Each of the 12 fears now has its penalty, counts your kills, and is overcome when you reach the
number. Overcoming removes the whole penalty. Only **your own** kills count (not a follower's).
The count starts when you confirm your story. The Conquered perks are not in yet (step 2), so the
fears still say "Partly active" in the MCM.

| Fear | Overcome at | Penalty |
|---|---|---|
| The bandit raid | 25 bandits | 10% more damage from bandits; half the gold, gems, potions, ingredients and arrows from bandit bodies and bandit-camp containers |
| Captured by the Falmer | 20 Falmer | Falmer poisons 10% stronger; -20 Stamina and Magicka while fighting Falmer |
| Trapped in a cave | 10 caves or dungeons **cleared** | indoors in caves, dungeons, mines and crypts: 5% slower, -20 Stamina, -10 Magicka |
| The spider in your stomach | 30 frostbite spiders | 10% more damage from spiders, their venom 15% stronger |
| Wolves took your sister | 20 wolves | 10% less damage to wolves; -15 Stamina while fighting them |
| The bear attack | 10 bears | 15% more damage from bears; you can't take their pelts or claws |
| The haunted house | 10 daedra | 10% less damage to daedra; you can't summon atronachs or Dremora |
| The vampire in the nursery | 8 vampires | 10% less damage to vampires, 5% more from them |
| The werewolf rampage | 8 werewolves | 10% less damage to werewolves, 15% more from them |
| The melted magician | 15 people who fight with magic | -10 Magicka, spells cost 15% more |
| Kidnapped by necromancers | 40 undead (necromancers count 2) | 10% less damage to the undead; you can't fill soul gems (filled ones you get still work) |
| The Forsworn ambush | 25 Forsworn | 15% more damage from the Forsworn, 5% less to them |

**Testing tips.** `tgm` (god mode) makes the long fights quick. The MCM's testing tools (section 0)
spawn each fear's enemies for you. Kill them **yourself**: `kill` and `killall` give no killer, so they don't count. "Reset my story"
in the MCM clears the fears, so you can write a new story to try other fears in the same save.

### 0. Testing tools (new in 0.7.2, an install option since 0.7.3)
- [x] MCM > Testing: one row per fear in your story is there (no switch to turn on).
- [x] "Spawn 3 bandits" (or the fear's enemies): close the menu, they appear a few steps in front of you.
- [x] "Add 5 to the count": the fear's count in Your fears goes up by 5 at once. Enough of them
      overcomes the fear (the notification shows when you close the menu).
- [x] Trapped in a cave: its button is "Go to Swindler's Den"; you arrive inside the cave.
- [x] With Kidnapped by necromancers: "Learn Soul Trap, get 5 soul gems" gives both.
- [x] With The haunted house: "Learn Conjure Flame Atronach" teaches it (then try to equip it).
- [x] Reinstall with **No testing tools**: the rows are gone, Reset my story is still there.

### 1. The MCM
- [x] With a fear in your story, a new **Your fears** section lists it, e.g. "Bandits killed 0 / 25".
- [x] Highlight the row: it says what counts and the number that overcomes it.
- [x] Highlight the fear in "Your story": "Partly active…".
- [x] Without any fear in your story, the section isn't there.

### 2. Counting and overcoming (try one or two fears all the way)
- [x] Each kill of "them" raises the count in the MCM (close and reopen the MCM to refresh).
- [x] A follower's kill doesn't count.
- [x] At the number: the notification "You have overcome your fear of bandits." (or the fear's name).
- [x] The fear's ability disappears from Active Effects and its penalty is gone.
- [x] MCM: the row now says "Overcome, 25 / 75", and Active bonuses says "Fear: Bandits (overcome)".
- [x] Save, load: still overcome, the penalty doesn't come back.
- [x] Necromancers count 2 for Kidnapped by necromancers.

### 3. The penalties
- [x] **Bandits (changed in 0.7.2):** nothing disappears while you loot any more.
  - [x] A dead bandit's body already has only about half its gold, potions, arrows... when you open
        it, and you can take everything you see (killed by you or by a follower).
  - [x] In Swindler's Den (a bandit camp): the first time you open a chest it already shows only
        about half. Take something, close it and open it again: no further cut.
  - [x] Entering a bandit camp shows "The raid comes back to you. You can't bring yourself to take it
        all." once per camp.
  - [x] Chests outside bandit camps, and weapons, armor, notes and keys anywhere, are never cut.
  - [x] Save in the camp, load: the chests you opened aren't cut again.
  - [x] `WhoAreYou.log`: "Bandit camp container ...: took N item(s)" for each chest you opened.
- [x] **Falmer:** Stamina and Magicka drop by 20 when a Falmer starts fighting you, and come back a
      few seconds after the fight (or after you kill them).
- [x] **Caves:** inside a cave or dungeon you walk slower and lose 20 Stamina and 10 Magicka; outside
      it's back to normal. Clear a dungeon (the "cleared" message) and the count goes up.
- [x] **Wolves:** Stamina drops by 15 while wolves fight you.
- [x] **Bears:** taking a pelt or claws from a dead bear puts it back, with "You can't bring yourself
      to touch it."
- [x] **Daedra:** equipping Conjure Flame Atronach (or any atronach/Dremora spell) unequips it, with
      "You can't bring yourself to summon a daedra." Familiar and Raise Zombie still work.
- [x] **Undead, soul trapping** (0.7.1; you have GIST, so this tests both ways a gem gets filled):
  - [x] Soul trap a creature and kill it with empty gems in your inventory: no gem gets filled,
        and you see "You can't bring yourself to keep the soul." once.
  - [x] With Azura's Star (empty) and a Grand-soul creature: the star stays empty too.
  - [x] Filled soul gems you loot, buy or add with the console (`player.additem 2e4e3 1`, a filled
        Petty gem) **stay filled**, and you can use them to enchant or recharge a weapon.
  - [x] Molag Bal's soul trap (if in the story) doesn't fill gems either.
  - [x] After overcoming the fear: soul trapping fills gems again.
  - [x] `Documents\My Games\Skyrim Special Edition\SKSE\WhoAreYou.log` says "Hooked the jump to
        Actor::TrapSoul", "Soul-trap block on", and "Soul trap blocked" when Azura's Star was tried.
- [x] **Magic:** -10 Magicka, and a spell's cost is 15% higher than without the fear.
- [x] The damage fears (spiders, vampires, werewolves, Forsworn): the numbers are hard to see in
      game; just check nothing seems far off.

### 4. Nothing else broke
- [x] Stage 2 bonuses still work (gold/ingredient finding, kill XP, the powers).
- [x] "Reset my story" removes the fear abilities and clears the counts.
