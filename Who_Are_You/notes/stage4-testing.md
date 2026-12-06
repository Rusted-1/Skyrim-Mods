# Who Are You? – Stage 4 testing

**Step 1 (the Good moments' starting bonuses): PASSED 2026-12-06 with 0.10.0** (Rusted-1: "Other then that it works." Animals fighting is not a worry for him).

## Step 2: goals and the choice (build 0.11.1)

The 24 Good moments with a chain now count toward their goals. Reaching the first goal of a one-goal
moment says "Perk earned"; the others let you choose the first or second perk, then count toward that
perk's Mastery. **The perks themselves don't do anything yet** (step 3): this step is only the
counting, the messages and the choice.

New MCM page **Good moments** (always there): the "Choice pop-up" setting and one row per moment in
your story with its count ("37 / 100"). New Testing page **Testing: Good chains**: the same rows plus
"Add 10 to the count" and "Jump to ...".

### Before you start
- [ ] Install `Outputs\Who Are You 0.11.1.zip`, **new game** (or Reset my story), write any story.
- [ ] Testing: Good moments now has 35 rows (Born to smith is there too: its smithing bonus is still to
      come, but its goals count).
- [ ] Add a few moments there, then open **Good moments**: each shows its count, e.g. "0 / 20".

### Counting (do a few of each kind)
- [ ] **Kills** (Arrow through the window, Watching the fighters, Throwing hands, Struck by lightning,
      One with the snow, Fire and flame, The lonely Khajiit ghost, Rage against the dead, A vampire
      friend, The dragon dreams): only your killing hit counts. Bows include crossbows; Watching the
      fighters' first goal counts any melee kill.
- [ ] **Spells cast** (The ice cream prank: Illusion, Bending the world: Alteration) and **summons**
      (Scamps for chores: daedra; Kinship with the dead: undead, in or out of combat, so you can
      summon ahead of a fight). A dual cast counts once.
- [ ] **Heart and soul healing**: healing spells add the Health they say they heal; Healing Hands adds
      its number every second you hold it.
- [ ] **The ingredient hunter**: harvesting, picking up, and taking from containers and bodies count.
      Buying doesn't, and neither does taking back ingredients you put in a chest yourself.
- [ ] **Skyrim's own statistics** (count from when you wrote your story): The freezing Argonian
      (potions and poisons made), Born to smith (weapons and armor made), The useful lockpick (locks
      picked). They update when you close the menu (alchemy, forge, lock).
- [ ] **Everything you ever did**: Reading the dragon tongue (Words of Power learned), The shooting star
      (base Magicka), Pockets and pouches (base Stamina), Born to sneak (Sneak level). They may already
      be partly done.
- [ ] **A werewolf best friend**: days since your story began (wait or sleep 24 hours: +1).

### Goals and the choice
- [ ] A one-goal moment (Dragon dreams, Werewolf, Heart and soul, Khajiit ghost): "Perk earned: ..."
      and its row says "Perk earned".
- [ ] Any other: "You can choose a perk: ...". Out of combat and out of menus, a pop-up shows both perk
      texts with **First perk / Second perk / Later**.
- [ ] In combat the pop-up waits until the fight is over.
- [ ] **Later**: no more pop-ups for that one; Good moments shows "Choose a perk" and two rows "Take the
      first perk" / "Take the second perk" (highlight to read each; selecting asks once more).
- [ ] After choosing, the row says "First perk, 120 / 250" (counting toward Mastery), and the pick can't
      be changed. At the Mastery goal: "Mastery earned: ...".
- [ ] Turn **Choice pop-up** Off: the next reached goal only says "You can choose a perk in the MCM
      (Good moments)" and no pop-up comes. Turn it back On: a waiting choice pops up.
- [ ] Testing: Good chains, "Add 10" and "Jump to" move the count right away (jump twice for Mastery).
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
- [ ] Install `Outputs\Who Are You 0.10.0.zip`, **new game** (or Reset my story), write any story.
- [ ] MCM shows the new page "Testing: Good moments" with 34 rows.
- [ ] Adding a moment shows "Added for testing: ..." and its row says "Added". Magic > Active
      Effects lists its effects (the moment's own effect describes everything that isn't a plain
      resistance, Health/Stamina/Magicka or carry weight effect).

### Numbers you can read in Active Effects or the Magic menu
- [ ] **The runaway atronach** 5% fire resistance; **The atronach returns** +5% more.
- [ ] **The lonely Khajiit ghost** 10% frost resistance; **One with the snow** 25%.
- [ ] **Struck by lightning** 25% shock resistance; **Fire and flame** 20% fire resistance.
- [ ] **A werewolf best friend** +20 Stamina; **Foxy's spirit** +5 Magicka; **Pockets and pouches** +50 carry weight.
- [ ] Spell costs in the Magic menu: **Heart and soul healing** healing spells 5% cheaper,
      **The shooting star** all spells 15% cheaper, **The ice cream prank** Illusion 10% cheaper,
      **Bending the world** Alteration 5% cheaper, **Scamps for chores** daedra summons 15% cheaper.

### Spells you start with
- [ ] **Joining the Vigilants**: you learn the vanilla **Banish Daedra** (Adept Conjuration).
- [ ] **Bending the world**: you learn **Magelight**.
- [ ] If you already knew the spell, Reset my story does **not** take it away.

### In play
- [ ] **Lost in a Dwemer factory**: in a Dwemer ruin, spiders, spheres and centurions don't attack
      you, and they fight the Falmer and bandits beside you. After Reset they attack you again.
- [ ] **Foxy**: foxes, rabbits, chickens and goats no longer run from you (unless you attack them).
      *This one needs your eyes: calm stops them fighting, and I'm not sure it stops them running.*
- [ ] **A werewolf best friend** / **Watching the fighters**: melee swings faster (10% each; both
      together about 20%). `WhoAreYou.log` isn't needed: the console `getav weaponspeedmult` shows
      1.1 with one, 1.2 with both (with a melee weapon in your right hand; bows and spells: 0).
      With the injury The snapped bowstring as well: about 0.95 / 1.05.
- [ ] **Watching the fighters**: you move 5% faster while in combat.
- [ ] **East Empire sailor**: swim 10% faster; buy 10% cheaper, sell 5% higher.
- [ ] **Born to sneak**: 10% faster while sneaking; harder to detect.
- [ ] **Arrow through the window**: bows hit harder; now and then (8%) an arrow knocks the enemy
      down (they fall over, paralyzed, for 4 seconds).
- [ ] **Rage against the dead**: weapon hits on the undead now and then (10%) set them burning:
      5 fire damage per second for 10 seconds.
- [ ] **The dragon dreams**: dragons go down noticeably faster and hurt you a bit less (breath too).
- [ ] **Kinship with the dead**: raise a zombie or summon a skeleton: it has 10 more Health and hits
      for 10 more. Flame atronachs don't get it.
- [ ] **One with the snow**: a summoned frost atronach hits 15% harder and takes 10% less damage;
      frost spells 20% stronger.
- [ ] **Scamps for chores**: with a flame atronach (Apprentice) out you can summon a second one;
      with a Dremora Lord (Expert) you still only get one.
- [ ] **A vampire friend**: vampires you kill have an extra pile of vampire dust.
- [ ] **The useful lockpick**: lockpicks found in chests and on bodies come with about 50% more.
- [ ] **The ingredient hunter**: half of the plants you harvest give double ("Harvest doubled" in
      `WhoAreYou.log`); ingredients from chests and bodies about 50% more; potions 25% stronger.
- [ ] **The ice cream prank**: Illusion spells charge 5% faster (`WhoAreYou.log`: "charge" lines).
      **The shooting star**: every spell 10% faster.
- [ ] **Reading the dragon tongue**: shouts recharge 25% faster.
- [ ] **Around the world**: persuasion checks easier (8%), intimidation 5%.
- [ ] **Mechanical defenders**: wear Dwemer helmet, cuirass, gauntlets and boots: armor rating
      +15 (plus 5% for heavy armor). Take one piece off: the 15 goes away.
- [ ] Reset my story: every one of these goes away (Dwemer constructs hostile again, speeds back).

### Not in this step (on purpose)
Goals and choosing perks (step 2), chain perks (step 3), powers and spells such as Bone Ship,
Summon Foxy, Friend-onach, Mechanical Defenders, Vigilants of Stendarr, Shocking Comeback,
Down you go, the Banisher's fireball (step 4), and the research parts: Born to smith, item weights
and over-encumbered running (Pockets and pouches), draw speed, potion duration, holding your breath,
"ingredient not used" (step 5). Also still to come: Foxy's 10% chance that small animals help you
fight, Heart and soul healing's healing pulse, the shock spells' paralysis/drain, fire spells'
15 s burning and "burning enemies heal you", and Speech experience from word walls.
