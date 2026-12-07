# Who Are You? – Stage 4 testing

**Step 3b build 2a (the chain perks: auras and reactions): PASSED 2026-12-07 with 0.14.1** (Rusted-1: "It works."; Rage against the dead's damage reduction made all-around near undead in 0.14.1).

**Step 3b build 1 (the chain perks: hits and kills): PASSED 2026-12-07 with 0.13.1** (Rusted-1: "It all works!"; Rage against the dead heals 15 per undead kill, lowered from 50).

**Step 3a (the chain perks: perks and abilities): PASSED 2026-12-06 with 0.12.0** (Rusted-1: "it all works").

**Step 2 (goals and the choice): PASSED 2026-12-06 with 0.11.3** (Rusted-1: "everything works as intended"; raised dead count for Kinship).

**Step 1 (the Good moments' starting bonuses): PASSED 2026-12-06 with 0.10.0** (Rusted-1: "Other then that it works." Animals fighting is not a worry for him).

## Step 3b build 2a: the chain perks - auras and reactions (build 0.14.1) - PASSED 2026-12-07

Auras work around you all the time and only touch enemies who are hostile to you (never allies or your
own summons). Everything from builds 1 and 3a is unchanged.

### A. How to test fast
- [ ] Install `Outputs\Who Are You 0.14.1.zip`, **new game**, write any story.
- [ ] Testing: Good moments: add the moment. Testing: Good chains: **Jump to**, take the perk, **Jump to**
      again for its Mastery.
- [ ] Reset my story: none of these happen any more (auras gone, no thorns, no bursts).

### B. Every part
**Rage against the dead** (undead: a draugr crypt)
- [ ] Second perk: while a hostile undead is within 5 m, you take 10% less damage of every kind
      (weapons and fire, frost and shock spells, from anyone), and undead that close move 5% slower.
- [ ] Second perk Mastery: the same at 30% less. Within 3 m undead take 5 sun damage a second,
      move slower (15%) and take more from you. Now and then (5%) one turns and runs for 30 seconds.
- [ ] Walk away from the undead (over 5 m): the damage reduction stops within a second or two.

**A vampire friend** (Second perk)
- [ ] Hostile vampires within 30 m move a little slower (5%).

**The shooting star** (Second perk Mastery)
- [ ] A spell in each hand: enemies within 5 m lose 10 Health and 10 Magicka a second.
- [ ] A spell in one hand only: 5 each. No spell in hand: nothing.

**Bending the world**
- [ ] Second perk: with Oakflesh (or another armor spell) on, whoever hits you takes 15 damage.
      Without it: nothing.
- [ ] Second perk Mastery: the same when someone hits your follower or summon (your armor spell on);
      sometimes (20%) a spell that hits you is absorbed.

**The ice cream prank** (First perk Mastery)
- [ ] An Illusion spell on a follower gives them Courage (shows on them for 30 s); on an enemy, Dread
      (they run away more easily).

**Fire and flame** (Second perk)
- [ ] In a fight, every 2 seconds you heal 5 Health for each burning enemy within 20 m.

**One with the snow** (Second perk)
- [ ] When a fight starts, a frost atronach appears in front of you and fights for 30 seconds.

**Heart and soul healing** (its perk)
- [ ] While you cast a Restoration spell (Healing, a ward), every 2 seconds you sometimes (50%) get
      5 Stamina or Magicka back, whichever is lower.

**Reading the dragon tongue** (First perk)
- [ ] Learning a Word of Power from a wall gives a quarter of a Speech level.

**Born to sneak**
- [ ] First perk Mastery: crouching gives a 5-second burst of speed (20%).
- [ ] Second perk Mastery: crouching makes you invisible for 5 seconds and nearby enemies stop
      fighting you (once every 15 seconds).

**The useful lockpick**
- [ ] First perk: while you pick a lock and 5 seconds after, you're harder to detect (hard to see
      directly; try picking a lock with someone nearby).
- [ ] First perk Mastery: after you pick a lock you're invisible for 5 seconds.

### C. Not in this build
- Enemies attacking slower (Rage) comes with the speed build. Magelight weakening enemies and
  reflecting spells need research. Build 2b: your summons, potions and poisons, harvests.

## Step 3b build 1: the chain perks - hits and kills (build 0.13.1) - PASSED 2026-12-07

The perks that do something when you **hit** or **kill** an enemy now work. Everything else from 3a is
unchanged. The spells these perks cast show their name on the enemy (Stunned, Slowed, Deep Freeze,
Shock Blast, Frost Blast, Pure Burn). Atronachs a kill leaves stay 30 seconds, at most 3 at once.

### A. How to test fast
- [ ] Install `Outputs\Who Are You 0.13.1.zip`, **new game**, write any story.
- [ ] Testing: Good moments: add the moment. Testing: Good chains: **Jump to**, take the perk, **Jump to**
      again for its Mastery. Then fight (a bandit camp is easiest).
- [ ] Shock, frost and fire spells: any vanilla spell of that element (Sparks, Frostbite, Flames) works.
- [ ] Reset my story: none of these happen any more.

### B. Every reaction
**Struck by lightning**
- [ ] First perk: shock spells sometimes (10%) paralyze the enemy for 5 seconds.
- [ ] Mastery: each shock hit takes 15 Magicka from the enemy; paralysis more often (20%); sometimes
      (15%) a Shock Blast hits every enemy within 5 m; rarely (2%) the enemy just dies (never a dragon or
      an essential person). Rarer still (5% of those kills): a person rises as a zombie for 30 s, anything
      else leaves a storm atronach.

**One with the snow**
- [ ] First perk: frost spells slow the enemy (Slowed) for 10 seconds.
- [ ] First perk Mastery: instead a Deep Freeze: much slower, and their Stamina drains while it lasts.
- [ ] Second perk Mastery: a frost kill sometimes (20%) explodes (Frost Blast on enemies within 5 m) and
      leaves a frost atronach.

**The ice cream prank** (Second perk Mastery)
- [ ] Illusion spells that hit someone (Fury, Fear, Calm) sometimes (15%) paralyze them for 5 seconds.

**Arrow through the window** (Second perk Mastery)
- [ ] Arrows sometimes (30%) knock the enemy's weapon out of their hands.

**Watching the fighters**
- [ ] First perk: two-handed hits sometimes (5%) send the enemy flying.
- [ ] First perk Mastery: a two-handed **power attack** knocks down every enemy within 5 m.
- [ ] Second perk Mastery (Whittled): 10 one-handed hits on the same enemy within 5 seconds: their
      Stamina is gone and they drop for 7 seconds. Your Stamina also regenerates 15% faster.

**Reading the dragon tongue** (Second perk)
- [ ] Shouts knock the enemies they hit down for 5 seconds.

**Rage against the dead** (First perk Mastery)
- [ ] Killing an undead heals you 15 Health (was 50 in 0.13.0).

**Fire and flame** (Second perk Mastery)
- [ ] Fire spells set the enemy alight with Pure Burn (20 damage a second for 10 s), and it jumps to
      enemies within 3 m.
- [ ] An enemy that dies by fire leaves a flame atronach.

**The shooting star** (Second perk Mastery)
- [ ] A kill with a fire, frost or shock spell leaves an atronach of that element.

### C. Not in this build
- Build 2: auras and timers (Fire and flame's healing from burning enemies, the frost atronach when combat
  starts, slowing the undead near you, the sun aura, ...). Build 3: swing and casting speed.
- Staffs don't set these off yet (only spells and scrolls do).

## Step 3a: the chain perks - perks and abilities (build 0.12.0) - PASSED 2026-12-06

When you choose a perk, and when you reach its Mastery, you now get an ability: it shows in
**Magic > Active Effects** with its name and text, and it does what the text says. A Mastery is
added to the perk (you keep both). The parts that need new scripts, powers or research are not in
yet; each perk lists them under "later", and the MCM shows them when you highlight the moment.

### A. How to test fast
- [ ] Install `Outputs\Who Are You 0.12.0.zip`, **new game**, write any story.
- [ ] Testing: Good moments: add a moment. Testing: Good chains: **Jump to** its goal, then **Take
      the first perk** (or second). Magic > Active Effects shows the perk with its text.
- [ ] **Jump to** again: "Mastery earned", and the Mastery perk is in Active Effects too.
- [ ] Good moments page: highlight the moment: "Still to come in a later version: ..." lists the
      missing parts (or nothing, if the perk is complete).
- [ ] Reset my story: every chain perk leaves Active Effects (and spell costs, damage and so on go
      back).
- [ ] Easy numbers to check: spell costs in the Magic menu, carry weight and Magicka/Stamina in the
      Inventory/Stats, shout cooldowns, lockpicking. Damage changes you can feel in a fight.

### B. Every perk

**The Dragon Dreams**
- [ ] Perk, **Dragon Dreams: Dragonbane**: You deal 15% more damage to dragons, and their breath hurts
      you 10% less.

**A Werewolf Best Friend**
- [ ] Perk, **Werewolf: The Pack's Breath**: You have 20 more Stamina, and it regenerates 15% faster.

**Heart and Soul Healing**
- [ ] Perk, **Heart and Soul: The Healer**: Restoration spells cost 10% less, and healing spells heal
      15% more. *Later: restoring Stamina or Magicka while you heal.*

**The Lonely Khajiit Ghost**
- [ ] Perk, **Khajiit Ghost: The Ghost's Ward**: The undead deal 30% less damage to you. *Later: the
      Return to Rest power.*

**Kinship with the Dead**
- [ ] First perk, **Kinship: Build Them Up**: Your summoned and raised undead last 50% longer and deal
      10% more damage. You have 20 more Magicka. *Later: +30% Health and armor for your undead.*
- First perk Mastery: nothing yet. *Later: the Summon the Legion power.*
- [ ] Second perk, **Kinship: More Bodies**: You can have two more summons at once. *Later: double
      undead from Novice and Apprentice spells, Magicka regeneration per undead, the skeleton helpers.*
- Second perk Mastery: nothing yet. *Later: the Summon the Swarm power.*

**Arrow through the Window**
- [ ] First perk, **Arrow: Quick Draw**: Bows deal 10% more damage. *Later: 25% faster shooting, two
      arrows per shot.*
- First perk Mastery: nothing yet. *Later: 30% faster shooting, five arrows per shot.*
- [ ] Second perk, **Arrow: Piercing Shots**: Bows deal 5% more damage, and your arrows ignore 15% of
      the target's armor.
- [ ] Second perk Mastery, **Arrow Mastery: Crippling Shots**: Bows deal 30% more damage and arrows 10%
      more. An arrow that hits has a 20% chance to knock the enemy down for 4 seconds and a 15% chance
      to slow them by 15% for 10 seconds. *Later: the 30% chance to disarm.*

**The Freezing Argonian**
- [ ] First perk, **Argonian: The Healer's Brew**: Potions you make are 20% stronger. *Later: potions
      also restoring 5 Health, Stamina and Magicka.*
- [ ] First perk Mastery, **Argonian Mastery: The Healer's Art**: Potions you make are 30% stronger
      again. *Later: potions lasting 15% longer and shared with allies within 10 m.*
- [ ] Second perk, **Argonian: The Poisoner's Brew**: Poisons you make are 30% stronger. *Later: poisons
      lasting 15% longer and spreading from kills.*
- Second perk Mastery: nothing yet. *Later: stronger poisons that spread on hit.*

**Watching the Fighters**
- [ ] First perk, **Fighters: Two-Handed**: Two-handed weapons deal 30% more damage, and each hit has a
      15% chance to paralyze the enemy for 10 seconds. *Later: the 5% chance to send enemies flying.*
- [ ] First perk Mastery, **Fighters Mastery: Two-Handed**: Two-handed weapons deal 20% more damage
      again, and every hit slows the enemy by 20% for 10 seconds. *Later: power attacks knocking down
      everyone within 5 m.*
- [ ] Second perk, **Fighters: One-Handed**: One-handed weapons deal 25% more damage, and 15% more again
      when you hold one in each hand. With a shield your armor is 15% better. *Later: faster charging
      and swinging with a spell in the other hand.*
- Second perk Mastery: nothing yet. *Later: Whittled.*

**Struck by Lightning**
- First perk: nothing yet. *Later: the 10% chance to paralyze.*
- First perk Mastery: nothing yet. *Later: Magicka drain, paralysis, explosions and the instant kill.*
- [ ] Second perk, **Lightning: Cheap Sparks**: Shock spells cost 10% less. *Later: casting 5% faster,
      cheaper when dual-wielding.*
- [ ] Second perk Mastery, **Lightning Mastery: The Storm**: Shock spells cost 20% less and are 20%
      stronger, and 15% stronger again against enemies above half Health. *Later: casting 20% faster.*

**The Ingredient Hunter**
- [ ] First perk, **Hunter: Strong Brews**: Potions you make are 50% stronger. *Later: brewing three at
      once.*
- First perk Mastery: nothing yet. *Later: brewing five at once, ingredients back.*
- [ ] Second perk, **Hunter: Full Baskets**: Every plant you harvest gives double, and containers and
      bodies hold 50% more ingredients again. *Later: the 10% chance of triple.*
- Second perk Mastery: nothing yet. *Later: triple to quintuple harvests.*

**The Shooting Star**
- [ ] First perk, **Star: Thrifty Magic**: Spells cost 10% less, and you have 10 more Magicka.
- [ ] First perk Mastery, **Star Mastery: The Wellspring**: You have 50 more Magicka, it regenerates 25%
      faster, spells cost 15% less and cast 10% faster. *Later: the Second Heart.*
- [ ] Second perk, **Star: Bright Magic**: Damage spells deal 10% more damage, and spells last 10%
      longer.
- [ ] Second perk Mastery, **Star Mastery: The Comet**: Damage spells deal 25% more damage, and spells
      last 30% longer. *Later: atronachs from spell kills, the dual-wielding aura, the Second Heart.*

**Throwing Hands**
- [ ] First perk, **Hands: Light Feet**: Unarmed power attacks cost 5% less Stamina. *Later: swinging
      15% faster.*
- [ ] First perk Mastery, **Hands Mastery: Whirlwind**: With empty hands you move 20% faster, deal 10%
      more unarmed damage, and power attacks cost 20% less Stamina. *Later: swinging 30% faster.*
- [ ] Second perk, **Hands: Heavy Fists**: Unarmed attacks deal 15% more damage. *Later: swinging 5%
      faster.*
- [ ] Second perk Mastery, **Hands Mastery: Iron Fists**: Unarmed attacks deal 50% more damage and slow
      the enemy by 20% for 10 seconds, with a 10% chance to paralyze them for 10 seconds. Unarmed power
      attacks deal 20% more and ignore 10% of the target's armor.

**Rage against the Dead**
- [ ] First perk, **Rage: Grave Hatred**: You deal 10% more damage to the undead. *Later: attacking the
      undead 5% faster.*
- [ ] First perk Mastery, **Rage Mastery: The Undying Hunter**: You deal 40% more damage to the undead,
      and your attacks ignore 30% of their armor. *Later: healing from undead kills, moving and
      attacking faster.*
- [ ] Second perk, **Rage: Grave Ward**: The undead deal 10% less damage to you. *Later: slowing the
      undead near you.*
- Second perk Mastery: nothing yet. *Later: the sun aura and turning the undead.*

**One with the Snow**
- First perk: nothing yet. *Later: the 15% slow from frost spells.*
- [ ] First perk Mastery, **Snow Mastery: Deep Winter**: Frost spells cost 30% less. *Later: the 60%
      slow, Stamina drain, casting 20% faster.*
- [ ] Second perk, **Snow: Winter Friends**: Frost spells cost 15% less. *Later: the frost atronach when
      combat starts.*
- [ ] Second perk Mastery, **Snow Mastery: The Frozen Heart**: You take 30% less frost damage. *Later:
      the atronach and ice wraith power, exploding kills.*

**Born to Smith**
- First perk: nothing yet. *Later: all of it (research).*
- First perk Mastery: nothing yet. *Later: all of it (research).*
- Second perk: nothing yet. *Later: all of it (research).*
- Second perk Mastery: nothing yet. *Later: all of it (research).*

**Reading the Dragon Tongue**
- [ ] First perk, **Tongue: Quick Voice**: Shouts recharge 25% faster and deal 5% more damage. *Later:
      more Speech experience from word walls.*
- [ ] First perk Mastery, **Tongue Mastery: The Endless Voice**: Shouts recharge 50% faster again and
      deal 10% more damage.
- [ ] Second perk, **Tongue: Thunder Voice**: Shouts deal 25% more damage and recharge 5% faster.
      *Later: shouts knocking everyone down.*
- [ ] Second perk Mastery, **Tongue Mastery: The Storm Voice**: Shouts deal 50% more damage again.
      *Later: the dragon priest.*

**A Vampire Friend**
- [ ] First perk, **Vampire: Ash Collector**: You deal 15% more damage to vampires, and they leave twice
      as much vampire dust.
- [ ] First perk Mastery, **Vampire Mastery: Ash Hoarder**: You deal 20% more damage to vampires again,
      and they leave four times as much vampire dust. *Later: moving and attacking faster against
      vampires.*
- [ ] Second perk, **Vampire: Old Friends**: Vampires deal 10% less damage to you. *Later: vampires
      moving slower.*
- Second perk Mastery: nothing yet. *Later: all of it (vampires switching sides).*

**Pockets and Pouches**
- [ ] First perk, **Pockets: Deep Pockets**: You can carry 50 more. *Later: running and fast travel
      while over-encumbered (research).*
- [ ] First perk Mastery, **Pockets Mastery: Bottomless Bags**: You can carry 100 more again. *Later:
      cheaper running while over-encumbered (research).*
- Second perk: nothing yet. *Later: all of it (item weights, research).*
- Second perk Mastery: nothing yet. *Later: all of it (item weights, research).*

**Fire and Flame**
- First perk: nothing yet. *Later: all of it (casting faster, the dual-wielding parts).*
- [ ] First perk Mastery, **Flame Mastery: Wildfire**: Fire spells cost 40% less and are 15% stronger.
      *Later: casting 30% faster, the dual-wielding parts.*
- [ ] Second perk, **Flame: Kindling**: Fire spells cost 15% less. *Later: healing from burning
      enemies.*
- [ ] Second perk Mastery, **Flame Mastery: Pure Burn**: Fire spells are 30% stronger and last 25%
      longer. *Later: the Pure burn effect, flame atronachs, casting 10% faster.*

**Born to Sneak**
- [ ] First perk, **Sneak: Quick Shadow**: You sneak 25% faster and are 5% harder to detect.
- [ ] First perk Mastery, **Sneak Mastery: The Quick Shadow**: You sneak 35% faster again and are 10%
      harder to detect again. *Later: the burst of speed when you crouch.*
- [ ] Second perk, **Sneak: Unseen**: You sneak 5% faster and are 20% harder to detect.
- [ ] Second perk Mastery, **Sneak Mastery: The Unseen**: You are 30% harder to detect again and sneak
      5% faster again. *Later: vanishing when you crouch.*

**The Useful Lockpick**
- [ ] First perk, **Lockpick: Light Touch**: Locks are 20% easier to pick. *Later: being harder to
      detect while picking.*
- [ ] First perk Mastery, **Lockpick Mastery: Master Touch**: Locks are 35% easier to pick again.
      *Later: being invisible while picking.*
- Second perk: nothing yet. *Later: all of it (research).*
- Second perk Mastery: nothing yet. *Later: all of it (research).*

**The Ice Cream Prank**
- [ ] First perk, **Prank: Lasting Tricks**: Illusion spells last 25% longer and cast 5% faster.
- [ ] First perk Mastery, **Prank Mastery: The Long Joke**: Illusion spells last 50% longer again.
      *Later: courage for allies, fleeing enemies.*
- [ ] Second perk, **Prank: Cheap Tricks**: Illusion spells cost 20% less. *Later: 10% more range
      (research).*
- [ ] Second perk Mastery, **Prank Mastery: Free Tricks**: Illusion spells cost 25% less again. *Later:
      25% more range (research), the 15% chance to paralyze.*

**Bending the World**
- [ ] First perk, **Bending: Lasting Change**: Alteration spells last 25% longer and cost 10% less, and
      Magelight lasts 20% longer.
- [ ] First perk Mastery, **Bending Mastery: Lasting World**: Alteration spells last 30% longer again
      and cost 25% less again, and Magelight lasts 50% longer. *Later: Magelight weakening enemies.*
- [ ] Second perk, **Bending: Strong Change**: Alteration spells are 20% stronger. *Later: thorns.*
- [ ] Second perk Mastery, **Bending Mastery: Strong World**: Alteration spells are 30% stronger again.
      *Later: thorns for allies, spell absorption and reflection.*

**Scamps for Chores**
- [ ] First perk, **Scamps: Strong Helpers**: Your summoned daedra deal 15% more damage. *Later: +25%
      Health and Stamina for your daedra.*
- [ ] First perk Mastery, **Scamps Mastery: The Household**: You can summon one more daedra, daedra
      summons last 25% longer, and your summoned daedra deal 30% more damage. *Later: +40% Health for
      your daedra.*
- [ ] Second perk, **Scamps: Cheap Gates**: Daedra summoning spells cost 15% less. *Later: the Minor
      Oblivion Gate spell, casting 10% faster.*
- Second perk Mastery: nothing yet. *Later: all of it (the Breach of Oblivion power).*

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
