# Who Are You? – Stage 4 testing

**Step 2 (goals and the choice): PASSED 2026-12-06 with 0.11.3** (Rusted-1: "everything works as intended"; raised dead count for Kinship).

**Step 1 (the Good moments' starting bonuses): PASSED 2026-12-06 with 0.10.0** (Rusted-1: "Other then that it works." Animals fighting is not a worry for him).

## Step 2: goals and the choice (build 0.11.3) - PASSED 2026-12-06

**Rusted-1, 2026-12-06:** "most of it is working". Kinship with the dead didn't count **raised**
undead (raising someone from the dead). 0.11.2 counted by what appears: still missed (also without
Practical Necromancy). 0.11.3: a second after every cast, the DLL lists the actors you command (see B). Recognizing other mods' summons and undead is planned for
after the main mod (`Docs/Ideas_For_Later.md`).

The 24 Good moments with a chain now count toward their goals. Reaching the first goal of a one-goal
moment says "Perk earned"; the others let you choose the first or second perk, then count toward that
perk's Mastery. **The perks themselves don't do anything yet** (step 3): this step is only the
counting, the messages and the choice.

MCM pages: **Your Story**, **Good moments** (new, always there: the "Choice pop-up" setting and one row
per moment in your story with its count, e.g. "37 / 100"), and with the "Testing tools" install option
**Testing**, **Testing: Good moments** and **Testing: Good chains** (new: the same rows plus "Add 10 to
the count" and "Jump to ...").

### A. Before you start
- [ ] Install `Outputs\Who Are You 0.11.2.zip` (not an earlier 0.11), **new game** (or Reset my story), write any story.
- [ ] The MCM has the new **Good moments** page; Testing: Good moments has **35** rows (Born to smith is
      there now).
- [ ] Add a few moments on Testing: Good moments, then open **Good moments**: each shows its count,
      e.g. "0 / 20". Adding **Born to smith** lists "Born to Smith" in Your Story > Active bonuses.

### B. Counting (a few of each kind is enough)
- [ ] **Kills**: only your killing hit counts.
  - [ ] Bow and crossbow kills (Arrow through the window).
  - [ ] Melee kills (Watching the fighters; after the choice: two-handed or one-handed only).
  - [ ] Unarmed kills, Khajiit claws too (Throwing hands).
  - [ ] Shock, frost, fire spell kills (Struck by lightning, One with the snow, Fire and flame).
  - [ ] Undead kills (The lonely Khajiit ghost, Rage against the dead); vampire kills (A vampire
        friend); dragon kills (The dragon dreams).
  - [ ] A kill by a follower or summon does **not** count.
- [ ] **Spells cast**: Illusion (The ice cream prank), Alteration (Bending the world): +1 each cast.
- [ ] **Kinship with the dead** (0.11.3): every undead you summon or **raise** adds 1, about a second
      after you cast. Each one also writes a line to `WhoAreYou.log` (Documents\My Games\Skyrim
      Special Edition\SKSE): "Summon seen: Bandit (undead)". If the count doesn't move, send me those
      lines (or say there are none).
  - [ ] **Raising a corpse counts** (Raise Zombie, Reanimate Corpse, Revenant, Dead Thrall).
  - [ ] Summoned undead count (Dawnguard's Conjure Boneman, Mistman, Wrathman).
  - [ ] **Out of combat counts too** (summon ahead of a fight).
  - [ ] **A dual cast adds 1**, not 2.
  - [ ] The same summon counts once: walking away and back, or through a door, doesn't add more.
  - [ ] Powers (the undead fear's Summon Skeleton) don't count. Scrolls and staffs now **do** count
        (what appears is counted, whatever made it).
- [ ] **Scamps for chores**: each daedra you summon (atronachs, Dremora) adds 1, the same way: in or
      out of combat, a dual cast adds 1, the same daedra once.
- [ ] **Heart and soul healing**: a healing spell adds the Health it says it heals; Healing Hands adds
      its number every second you hold it.
- [ ] **The ingredient hunter**: harvesting, picking up, and taking from chests and bodies count.
      Buying doesn't, and neither does taking back ingredients you put in a chest yourself.
- [ ] **Skyrim's own statistics**, counted from when you wrote your story, updated when you close the
      menu: The freezing Argonian (potions and poisons made), Born to smith (weapons and armor made),
      The useful lockpick (locks picked).
- [ ] **Everything you ever did** (may already be partly done): Reading the dragon tongue (Words of
      Power learned), The shooting star (base Magicka), Pockets and pouches (base Stamina), Born to
      sneak (Sneak level).
- [ ] **A werewolf best friend**: days since your story began (wait or sleep 24 hours: +1).

### C. Goals and the choice (Testing: Good chains > "Jump to" gets you there fast)
- [ ] A one-goal moment (Dragon dreams, Werewolf, Heart and soul, Khajiit ghost): "Perk earned: ..."
      and its row says "Perk earned".
- [ ] Any other: "You can choose a perk: ...". Once you're out of combat and out of menus, a pop-up
      shows both perk texts with **First perk / Second perk / Later**.
- [ ] Reach a goal in combat: the pop-up waits until the fight is over.
- [ ] **Later**: no more pop-ups for that one; Good moments shows "Choose a perk" and two rows "Take the
      first perk" / "Take the second perk" (highlight to read each; selecting asks once more).
- [ ] After choosing, the row says e.g. "First perk, 120 / 250" (counting toward Mastery) and the pick
      can't be changed. At the Mastery goal: "Mastery earned: ...".
- [ ] Turn **Choice pop-up** Off: the next reached goal only says "You can choose a perk in the MCM
      (Good moments)" and no pop-up comes. Turn it back On: a waiting choice pops up.
- [ ] Testing: Good chains, "Add 10" and "Jump to" move the count right away (jump twice for Mastery).
- [ ] Save, quit, load: counts and choices are still there.
- [ ] Reset my story: the Good moments page says "None in your story".

## Step 1: the Good moments' starting bonuses (build 0.10.0)

34 of the 35 Good moments now give their starting bonus. In Your story, four show **Active** (nothing
left to build: The runaway atronach, Lost in a Dwemer factory, Joining the Vigilants, Around the
world); the rest show **Partly active** (their goals, chain perks, powers or research parts come in
steps 2-5). **Born to smith** still shows nothing: its half materials and refunds need the DLL
research of step 5.

Fastest way: MCM > **Testing: Good moments** (a new page; needs the "Testing tools" install option)
lists every built moment. Select one to get its whole starting bonus as if it were in your story.
**Reset my story** removes them all again. You can add many at once, but test the speed and damage
ones a few at a time so you can tell which does what.

### Before you start
- [x] Install `Outputs\Who Are You 0.10.0.zip`, **new game** (or Reset my story), write any story.
- [x] MCM shows the new page "Testing: Good moments" with 34 rows.
- [x] Adding a moment shows "Added for testing: ..." and its row says "Added". Magic > Active
      Effects lists its effects (the moment's own effect describes everything that isn't a plain
      resistance, Health/Stamina/Magicka or carry weight effect).

### Numbers you can read in Active Effects or the Magic menu
- [x] **The runaway atronach** 5% fire resistance; **The atronach returns** +5% more.
- [x] **The lonely Khajiit ghost** 10% frost resistance; **One with the snow** 25%.
- [x] **Struck by lightning** 25% shock resistance; **Fire and flame** 20% fire resistance.
- [x] **A werewolf best friend** +20 Stamina; **Foxy's spirit** +5 Magicka; **Pockets and pouches** +50 carry weight.
- [x] Spell costs in the Magic menu: **Heart and soul healing** healing spells 5% cheaper,
      **The shooting star** all spells 15% cheaper, **The ice cream prank** Illusion 10% cheaper,
      **Bending the world** Alteration 5% cheaper, **Scamps for chores** daedra summons 15% cheaper.

### Spells you start with
- [x] **Joining the Vigilants**: you learn the vanilla **Banish Daedra** (Adept Conjuration).
- [x] **Bending the world**: you learn **Magelight**.
- [x] If you already knew the spell, Reset my story does **not** take it away.

### In play
- [x] **Lost in a Dwemer factory**: in a Dwemer ruin, spiders, spheres and centurions don't attack
      you, and they fight the Falmer and bandits beside you. After Reset they attack you again.
- [x] **Foxy**: foxes, rabbits, chickens and goats no longer run from you (unless you attack them).
      *This one needs your eyes: calm stops them fighting, and I'm not sure it stops them running.*
- [x] **A werewolf best friend** / **Watching the fighters**: melee swings faster (10% each; both
      together about 20%). `WhoAreYou.log` isn't needed: the console `getav weaponspeedmult` shows
      1.1 with one, 1.2 with both (with a melee weapon in your right hand; bows and spells: 0).
      With the injury The snapped bowstring as well: about 0.95 / 1.05.
- [x] **Watching the fighters**: you move 5% faster while in combat.
- [x] **East Empire sailor**: swim 10% faster; buy 10% cheaper, sell 5% higher.
- [x] **Born to sneak**: 10% faster while sneaking; harder to detect.
- [x] **Arrow through the window**: bows hit harder; now and then (8%) an arrow knocks the enemy
      down (they fall over, paralyzed, for 4 seconds).
- [x] **Rage against the dead**: weapon hits on the undead now and then (10%) set them burning:
      5 fire damage per second for 10 seconds.
- [x] **The dragon dreams**: dragons go down noticeably faster and hurt you a bit less (breath too).
- [x] **Kinship with the dead**: raise a zombie or summon a skeleton: it has 10 more Health and hits
      for 10 more. Flame atronachs don't get it.
- [x] **One with the snow**: a summoned frost atronach hits 15% harder and takes 10% less damage;
      frost spells 20% stronger.
- [x] **Scamps for chores**: with a flame atronach (Apprentice) out you can summon a second one;
      with a Dremora Lord (Expert) you still only get one.
- [x] **A vampire friend**: vampires you kill have an extra pile of vampire dust.
- [x] **The useful lockpick**: lockpicks found in chests and on bodies come with about 50% more.
- [x] **The ingredient hunter**: half of the plants you harvest give double ("Harvest doubled" in
      `WhoAreYou.log`); ingredients from chests and bodies about 50% more; potions 25% stronger.
- [x] **The ice cream prank**: Illusion spells charge 5% faster (`WhoAreYou.log`: "charge" lines).
      **The shooting star**: every spell 10% faster.
- [x] **Reading the dragon tongue**: shouts recharge 25% faster.
- [x] **Around the world**: persuasion checks easier (8%), intimidation 5%.
- [x] **Mechanical defenders**: wear Dwemer helmet, cuirass, gauntlets and boots: armor rating
      +15 (plus 5% for heavy armor). Take one piece off: the 15 goes away.
- [x] Reset my story: every one of these goes away (Dwemer constructs hostile again, speeds back).

### Not in this step (on purpose)
Goals and choosing perks (step 2), chain perks (step 3), powers and spells such as Bone Ship,
Summon Foxy, Friend-onach, Mechanical Defenders, Vigilants of Stendarr, Shocking Comeback,
Down you go, the Banisher's fireball (step 4), and the research parts: Born to smith, item weights
and over-encumbered running (Pockets and pouches), draw speed, potion duration, holding your breath,
"ingredient not used" (step 5). Also still to come: Foxy's 10% chance that small animals help you
fight, Heart and soul healing's healing pulse, the shock spells' paralysis/drain, fire spells'
15 s burning and "burning enemies heal you", and Speech experience from word walls.
