# Who Are You? – Stage 5: the Conquered perks' "later" parts

Status: **spec agreed** (2026-12-09, Rusted-1: "Yes, use them"). The answers are in **Decisions** at the bottom.

## What Stage 5 covers
In Stage 3 every Conquered perk got its "now" parts: things a perk, an ability or a short script can do
(`docs/design/stage3-fears-spec.md`, "Conquered perks: now / later"). Stage 5 builds the rest: the parts with
allies, summons, fleeing enemies and gifts. Wolves, bears and werewolves have only "later" parts, so
today conquering them gives just the notification.

Two Conquered perks are already whole: **Caves** and **Magic**. The other ten get something here.

Each part below gives the design text (from the diagram), how I'd build it, and what I picked. Numbers
marked *picked* are mine; change any of them.

## The parts

### 1. Bandits: "when killing one, there is a 15% chance one bandit will flee from battle for 15 seconds"
- **How:** when you kill a bandit, roll 15%. On a hit, the nearest other bandit fighting you within
  20 m (*picked*) flees for 15 seconds (a hidden fear effect, like vanilla's Fear spell but for any level).
- Stage 4 already makes enemies flee this way (the Ice cream prank and Rage against the dead), so this
  reuses it.

### 2. The Falmer: "if you attack they have a much harder time tracking you down"
- **How (suggestion):** for 5 seconds (*picked*) after you hit a Falmer, Falmer can't detect you at any
  distance while you sneak, so you can slip away and hide again. It's the same sneak entry point the
  "now" part uses (Falmer can't see you beyond 1.5 m).
- **Question 1** below.

### 3. Spiders: "If you walk into a small spider it instantly kills them as you stepped on it"
- **How:** while you move, any **small** frostbite spider (the normal size, not the large or giant ones,
  and not the albino spiders of Solstheim) within 1 m (*picked*) of you dies at once, and the kill
  counts as yours. Hostile spiders only, so a summoned or friendly spider is safe.

### 4. Spiders: "Harvest up to five bottles of frostbite venom from spiders, when you coat a weapon in frostbite venom the venom is three times more powerful"
- **How (suggestion):** a dead frostbite spider you loot has 1 to 5 bottles of **Frostbite Venom**
  (random, *picked*), a poison this mod adds (frost damage and a slow, like the spider's bite). When
  you coat a weapon with it, its poison is three times as strong: WhoAreYou.dll already changes the
  player's poisons as they land (5c), so it multiplies this one's magnitude by 3.
- **Question 2** below.

### 5. Wolves: "Wolves are no longer hostile to you and will now aid you in combat. When wolves fight alongside you, you move 10% faster and deal 5% more damage during combat."
- **How:** the wild wolves' faction becomes your ally, so wolves don't attack you and join your fights
  when they're near (they don't follow you around). Wolves tied to a quest or a werewolf pack keep
  their own side.
- **The bonus:** while you're in combat and a friendly wolf is fighting within 20 m (*picked*), you
  move 10% faster and deal 5% more damage (an ability switched by the every-second timer).
- **Question 3** below (all wolves, or only wild ones).

### 6. Bears: "Bears are no longer hostile to you and will aid you in combat. When fighting alongside bears you take 10% less damage from all sources. 15% chance for a bear to walk up to you and give you a jar of honey and 10 bear claws."
- **How:** like the wolves: bears become your allies, and while one fights beside you within 20 m you
  take 10% less damage.
- **The gift:** once a day (*picked*), when a friendly bear is near you and you're not fighting, a 15%
  roll; on a hit the bear walks up to you and you get a Jar of Honey (vanilla's honey) and 10 Bear
  Claws, with a notification.
- **Question 4** below (how often the gift can come).

### 7. Daedra: "when a summon kills an enemy it spawns a weak Dremora warrior where the enemy died that will fight for you until it dies. It cannot spawn a Dremora itself."
- **How:** when your summon kills an enemy, a weak Dremora warrior (a new one, about level 10,
  *picked*) appears where the enemy died and fights for you. Its own kills don't spawn more. It never
  counts toward your summon limit (like Kinship's skeletons in Stage 4).
- **Question 5** below (how long it stays and how many at once).

### 8. Vampires: "whenever you attack them gain Burning sun, they take 5 sun damage per second for 10 seconds. 10% chance when you kill one they explode dealing 150 sun damage to all hostile undead around them, spreading Burning sun to other undead."
- **How:** every hit on a vampire (weapon or spell) gives it **Burning sun**: 5 sun damage a second for
  10 seconds (a hit perk, like Stage 4's fire burn). A new hit restarts it instead of stacking.
- **The explosion:** when you kill a vampire, 10%: it explodes with a sunlight flash, dealing 150 sun
  damage to hostile undead within 5 m (*picked*) and giving each of them Burning sun.

### 9. Werewolves: "Werewolves are no longer hostile to you and will now aid you in combat. When werewolves fight alongside you deal 15% more melee/unarmed damage and take 5% less damage. Gain the power Call Pack."
- **How:** like the wolves: werewolves (and Solstheim's werebears) become your allies. Werewolves that
  are quest characters, such as the Companions' Circle or Sinding, keep their own side.
- **The bonus:** while a friendly werewolf fights beside you within 20 m, 15% more melee and unarmed
  damage and 5% less damage taken.
- **Call Pack:** "Call a pack of 6 high level friendly werewolves to aid you in combat for 60 seconds.
  Can only happen once a day, only at night." A power that works between 8 pm and 6 am (*picked*);
  six werewolves at your level (*picked*: "high level") appear around you, fight for 60 seconds and
  leave. They don't count toward your summon limit.

### 10. The Undead: "When a undead you summoned/raised kills a living enemy that enemy is raised back for 30 seconds from the dead if they are able to be. That undead can do the same."
- **How:** when one of your undead summons or raised dead kills a living enemy, the enemy rises for 30
  seconds and fights for you, and its own kills can rise too. "Able to be" follows vanilla's raising
  rules: people and creatures, but not dragons, daedra, automatons, ghosts or essential characters.
- *Picked:* at most 4 of these risen at once, so a big fight can't snowball without end.

### 11. The Forsworn: "have a 10% chance to send one fleeing"
- **How (suggestion):** each hit on a Forsworn has a 10% chance to make **that** Forsworn flee for 15
  seconds (the same fear effect as the bandits).
- **Question 6** below (per hit or per kill).

## What else changes
- The fears' options become **"Active"** in the MCM, no longer "Partly active", once their parts are in.
- The MCM's Testing page gets rows and buttons to try each part quickly (for example "spawn a friendly
  wolf" and "add a vampire to fight").
- Everything uses only `Skyrim.esm` (and the DLCs found at run time, as in Stage 3), stays in the
  ESL range, and works with overhauls the same way Stage 4 did.

## Build order
1. **5a, fleeing and burning:** bandits and the Forsworn fleeing, Burning sun and the exploding
   vampires, stomping spiders. **Built in 0.26.0, PASSED 2026-12-09** (testing: `notes/stage5-testing.md`). Burning Sun is a
   script cast on each hit (weapons and spells both), not a hit perk, so spells count too.
2. **5b, kills that make allies:** the daedra's Dremora and the undead's risen victims. **Built in 0.27.0; PASSED 2026-12-09 with 0.27.1**
   (testing: `notes/stage5-testing.md`). The rise spell gets 8 more raised at once through the Conquered
   perk, so a risen enemy never sends your own summons away.
3. **5c, friendly animals:** wolves, bears and werewolves as allies, their "fighting alongside"
   bonuses, the bears' gift and Call Pack. **Built in 0.28.0 and PASSED** (testing: `notes/stage5-testing.md`).
4. **5d, frostbite venom:** the bottles from spiders and the 3x stronger poison. **Built in 0.29.0 and PASSED** (testing: `notes/stage5-testing.md`): the bottles are vanilla's own Frostbite
   Venom poison (spiders already drop it), not a new item.
5. **5e, the Falmer:** the tracking part (needs a test in the game). **Built in 0.30.0 and PASSED** (testing: `notes/stage5-testing.md`):
   +1000 sneak against Falmer at any distance while you sneak, for 5 s after each hit.

## Questions for Rusted-1
1. **Falmer tracking:** "a much harder time tracking you down" after you attack: is "for 5 seconds after
   you hit one, Falmer can't detect you at any distance while you sneak" what you meant? Or something
   else, such as them losing you more quickly when you hide?
2. **Venom bottles:** is it "each spider you loot has 1 to 5 bottles", or "you can carry at most five"?
   And is a new Frostbite Venom poison right, or did you have an existing item in mind?
3. **Friendly animals:** should *every* wolf, bear and werewolf be friendly (including ones some quests
   set against you), or only the wild ones? My suggestion: only the wild ones, so no quest breaks.
4. **The bears' gift:** how often may it happen? My suggestion: at most once a day, with the 15% roll.
5. **The daedra's Dremora:** "until it dies" means no time limit. Should there be a limit on how many
   at once? My suggestion: at most 3, and each leaves after 2 minutes out of combat so they don't pile
   up.
6. **The Forsworn fleeing:** a 10% chance per hit (the one you hit flees) or per kill (another one
   nearby flees, like the bandits)?

## Decisions (Rusted-1, 2026-12-09: "Yes, use them")
All the suggestions and picked numbers above stand:
1. **Falmer tracking:** for 5 seconds after you hit a Falmer, Falmer can't detect you at any distance while
   you sneak.
2. **Venom bottles:** each frostbite spider you loot has 1 to 5 bottles of a new **Frostbite Venom** poison;
   on your weapon it is three times as strong.
3. **Friendly animals:** only the wild wolves, bears and werewolves; quest characters keep their own side.
4. **The bears' gift:** at most once a day, with the 15% roll.
5. **The daedra's Dremora:** at most 3 at once; each leaves after 2 minutes out of combat.
6. **The Forsworn fleeing:** 10% per hit; the Forsworn you hit flees for 15 seconds.
