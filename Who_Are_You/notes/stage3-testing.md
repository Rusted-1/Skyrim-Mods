# Who Are You? – Stage 3 testing

**Step 1 (fears and kill tracking): PASSED 2026-12-06 with 0.7.3.** Next: step 2, the Conquered perks.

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
