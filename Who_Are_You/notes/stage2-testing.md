# Who Are You? – Stage 2 step 1 testing (build 0.2.0: abilities)

**PASSED 2026-12-05:** 0.2.0 in game (all items), 0.2.2 SSEEdit with no errors.

## Before you start
- [x] In Vortex, remove the old Who Are You? and install `Outputs\Who Are You 0.2.0.zip`.
      Choose **Show** for Active Effects (so you can see the bonuses).
- [x] Run SSEEdit *Check for Errors* on `WhoAreYou.esp` and `WhoAreYou - Hidden Bonuses.esp`.
- [x] Start a **new game**. 0.2.0 adds a player alias to the creator quest, which old saves won't pick up.

## What's new
Every choice whose design includes a stat, resistance, regeneration, move speed, shout cooldown or
water breathing now gives a real ability under **Magic > Active Effects**. Its name is the part of
your story it comes from, e.g. "Bloodline: Dragon", "Blessing of Arkay", "Heritage: Nord",
"Raised in Skyrim". The old test bonuses ("Nord Blood (test)", "Kynareth's Gift (test)", "Arkay's
Gift (test)") are gone.

## 1. A test story (one run covers most of it)
Pick these, then confirm:
- Bloodline: **Werebear** (move 5% faster)
- Family tree, male line (ancestors → parents): **Nord, Nord, Imperial, Nord**
- Family tree, female line: **Breton, Breton, Breton, Argonian**
- Birth: **A loving home** (+5 Health, Stamina, Magicka)
- Raised in: **Skyrim** (frost resistance 3%)
- Youth: **Market guard in training** (move 5% faster)

Expected under Active Effects:
- [x] Bloodline: Werebear: Swiftness 5%
- [x] Heritage: Nord: **9%** frost (2 + ancestors 1 + great-grandparents 2 + parents 4)
- [x] Heritage: Breton: **8%** magic (2 + 1 + 2 + 3)
- [x] Heritage: Argonian: **6%** disease (2 + parents 4)
- [x] **Argonian Lungs** (water breathing): the female parent is Argonian. Try swimming under water.
- [x] Born: A Loving Home: +5 Health, +5 Stamina, +5 Magicka
- [x] Raised in Skyrim: Resist Frost 3%
- [x] Youth: Market Guard: Swiftness 5%
- [x] No Imperial ability (gold finding is a script, step 3)

Totals (0.2.2) (they stack): frost 9 + 3 = 12%, magic 8%, move speed +10%.
- [x] You visibly walk/run a little faster than before confirming

## 2. Save and load (family-tree numbers)
- [x] Save, quit to the main menu, load: Heritage: Nord still shows **9%** (not 2%)
- [x] Quit the game completely, start it again, load: still **9%**

## 3. MCM
- [x] "Active bonuses" lists each ability, and the family ones with their total, e.g.
      "Heritage: Nord +9%"
- [x] Highlight Werebear: "Partly active…" (its 5% less damage from any source is a perk, step 2)
- [x] Highlight A loving home: "Active: all of this choice's bonuses…"
- [x] Highlight Imperial or an attraction choice: "Not active yet…"
- [x] Prejudice "No one": "This choice has no bonuses."
- [x] "Reset my story" removes every ability, and move speed drops back

## 4. Hide option
- [x] Reinstall and choose **Hide** for Active Effects: the abilities no longer show under Active
      Effects, but the stats still change and the MCM still lists them

## Not built yet (later steps)
- [x] Step 2: perks (damage bonuses, prices, persuasion, armor, skill-rate and sneaking speed). Done in 0.3.1
- [x] Step 3: scripts (fall damage, gold/ingredients/scrolls, Azura, Boethiah, Molag Bal, Kynareth, drinks). Done in 0.4.1
- [x] Casting speed: our own SKSE plugin. Done in 0.5.0 (passed in game)
- Summons and powers: Stage 5

---

# Stage 2 step 2 testing (build 0.3.0: perks)

**PASSED 2026-12-05:** 0.3.1 in game (all runs) and SSEEdit with no errors.

## Before you start
- [x] Install `Outputs\Who Are You 0.3.0.zip` (Show for Active Effects) and run SSEEdit *Check for
      Errors* on `WhoAreYou.esp` and `WhoAreYou - Hidden Bonuses.esp`.
- [x] New game, or MCM > **Reset my story** and confirm again: a story confirmed in 0.2.x doesn't
      pick up the new perks on its own.

## What's new
73 perks. Each one rides on an effect inside the choice's ability, so it shows under Active
Effects with a line of text, e.g. "Bloodline: Werebear" now also says "You take 5% less damage
from weapons and damaging spells."

## Run A (prices, armor, sneaking)
Before confirming, note: the price of one item at a **Nord** merchant (Ulfberth at Warmaiden's,
Whiterun) and your **armor rating** in heavy armor. Then pick and confirm:
- Bloodline: **Zenithar** (buy 5% cheaper, sell 5% higher)
- Family tree: **Orsimer** for both parents, anything else elsewhere (Heritage: Orsimer 2 + 4 + 4 = **10%**)
- Birth: **A bad home**, Raised in: **Elsweyr**, Youth: **Street thief**
- Attraction: **Nords** (5% better prices with Nords); Prejudice: **Khajiit** (single race: doubled)

- [x] Active Effects: Blessing of Zenithar, Heritage: Orsimer ("...**10**% more protection..."),
      Born: A Bad Home, Raised in Elsweyr, Youth: Street Thief, Attraction: Nords, Prejudice: Khajiit,
      each with its text
- [x] Ulfberth's price is lower than before (Zenithar 5% and Nords 5% stack)
- [x] Heavy armor rating is a little higher (Orsimer 10%)
- [x] Sneaking: you move a bit faster while crouched (Elsweyr 3%), normal speed standing
- [x] Pickpocket chance is 10% higher than before
- [x] Save, quit the game completely, load: Heritage: Orsimer still says 10%, and armor stays higher

## Run B (Reset my story first)
- Bloodline: **Vampire Lord**: hit an enemy with a melee weapon or fists, and you get a little
  health, stamina and magicka back
- [x] The drain happens on melee hits and not with a bow

## Run C (optional): Jyggalag and bounties
- Bloodline: **Jyggalag**. Take a bounty from a Jarl's steward or an innkeeper ("Bounty: ..."),
  then travel to the target
- [x] Console check when you find the target: click it and type `getfactionrank FEXXX90D`. Replace
      XXX with WhoAreYou.esp's light-plugin slot (Vortex's Plugins tab shows it, e.g. FE:012 = 012).
      **0** = marked as a bounty target (Jyggalag's 5% applies), **-1** = not marked

## MCM
- [x] Zenithar, Orsimer, A bad home, Elsweyr: "Active: all of this choice's bonuses..."
- [x] Street thief, Nords, Khajiit: "Partly active..." (gold finding and persuasion are scripts, step 3)

## Hide option
- [x] With **Hide**, none of the new effects show under Active Effects, but prices still change

# Stage 2 step 3 testing (build 0.4.1: scripts)

**PASSED 2026-12-05:** 0.4.1 in game (all runs) and SSEEdit with no errors.

## Before you start
- [x] Install `Outputs\Who Are You 0.4.1.zip` (Show for Active Effects) and run SSEEdit *Check for
      Errors* on `WhoAreYou.esp` and `WhoAreYou - Hidden Bonuses.esp`.
- [x] **New game** (0.4.0 adds a script and properties to the player alias).

## What's new
Persuasion, gold/ingredient/scroll finds, skill books, kill rewards (Azura, Boethiah, Molag Bal),
Kynareth's animals, Sanguine's drinks and Winged Twilight's fall damage now work. Almost every
choice now says "Active: all..." in the MCM.

**Persuasion check:** you can open the console while talking. Type `GetGlobalValue SpeechAverage`.
It is normally **50** (35 with vanilla's Persuasion perk). 5% easier = 47.5, 25% easier = 37.5.

## Run A: Molag Bal, Imperial luck, attraction
- Bloodline: **Molag Bal**. Family tree: **Imperial** for both parents (2 + 4 + 4 = **10%** gold)
- Youth: **Street thief** (+5% gold, so 15% in all). Attraction: **Nords**. Prejudice: **No one**
- [x] Active Effects: Heritage: Imperial says "You find **10**% more gold in containers."; Prejudice:
      No One has its text
- [x] Open chests and loot bodies with gold: an extra "Gold added" message, about 15% more
- [x] Buy from a merchant: no extra gold or items. Put gold into a chest and take it back: no extra
- [x] Talk to a **Nord**: SpeechAverage = **37.5** (Nords 20% + No one 5%). A Breton: **47.5**
- [x] After the conversation: SpeechAverage is back to 50
- [x] Carry an empty soul gem, kill a wolf or bandit without Soul Trap: the soul is captured (sound,
      gem filled), and Conjuration XP goes up a little

## Run B (Reset my story): Boethiah, Minor clerk, Khajiit prejudice
- Bloodline: **Boethiah**. Youth: **Minor clerk**. Prejudice: **Khajiit** (single race: 10% harder)
- [x] Talk to anyone: SpeechAverage = **47.5**. A Khajiit: **52.5** (5% easier, 10% harder)
- [x] Kill a bandit with a one-handed weapon: the One-Handed bar in Skills moves a bit more than a hit does
- [x] Kill one with a destruction spell: the Destruction bar moves
- [x] Read a skill book you haven't read: the skill goes up one level as usual, and its bar is then
      about a quarter full
- [x] Scrolls in chests: sometimes one more ("added" message)

## Run C (Reset): Kynareth, Budding alchemist
- Bloodline: **Kynareth**. Youth: **Budding alchemist**
- [x] Wolves, bears and sabre cats walk past you without attacking
- [x] Hit one: it fights back (and keeps fighting)
- [x] A dog companion (e.g. Meeko) still fights for you
- [x] Ingredients from chests and bodies: sometimes more ("added" message)

## Quick checks (Reset between them)
- [x] **Sanguine**: drink a mead or ale with low stamina: it restores twice as much, and only one
      bottle leaves your pack. Talk to someone of the opposite sex: SpeechAverage = 47.5
- [x] **Azura**: use an enchanted weapon until its charge drops, kill an animal: the charge goes up
      5%. Killing a person doesn't recharge it
- [x] **Winged Twilight**: jump from a height: a little less damage than without it
- [x] (optional) **Akatosh**: a dragon's fire or frost breath does a little less damage (fixed in 0.4.1)

## MCM
- [x] "Active bonuses" lists no "Who Are You? watcher" or "Kynareth's Calm" helper lines
- [x] Only Spider Daedra, Lich, Hagraven, Talos, Hermaeus Mora and Inspired by a wizard still say
      "Partly active" (summons, powers, the spell and faster casting come later)

# Faster spellcasting testing (build 0.5.0: the SKSE plugin)

**PASSED 2026-12-05:** 0.5.0 in game. The log shows the plugin loading and hooking, 7% with both choices (Ice Spike 0.500 s -> 0.467 s, both hands), 0% after Reset, and 5% with Hagraven alone (0.500 s -> 0.476 s).

## Before you start
- [x] Remove the old Who Are You? in Vortex and install `Outputs\Who Are You 0.5.0.zip`.
      **New requirement:** Address Library for SKSE Plugins (you already have it).
- [x] An existing 0.4.x save is fine (no new properties), but a **new game** is the cleanest test.

## What's new
**Hagraven** (5%) and **Inspired by a wizard** (2%) now make spells cast from your hands charge
faster. Only you: NPCs, shouts, powers, scrolls and staffs are unchanged. They add up (both = 7%).
The game writes the plugin's log to `Documents\My Games\Skyrim Special Edition\SKSE\WhoAreYou.log`.
It has one line per spell you cast with a bonus, e.g. `Firebolt (right hand): charge 0.500 s -> 0.476 s`.
5% is too small to time by hand, so the log is the check. (Send it to me if you want me to read it.)

## Run D: both bonuses
- Bloodline: **Hagraven**. Youth: **Inspired by a wizard**
- [x] The log starts with `Hooked ActorMagicCaster::SetCastingTimerForCharge` and `Loaded`, then
      `Casting speed bonus set to 5%`, then `7%` once the story is written (`0%` lines before
      that are normal: the alias sends the bonus on every start and load)
- [x] Active Effects: **Hagraven's Quickness** says "You cast spells 5% faster."; **Wizard's
      Example** says "All spells cost 3% less, and you cast them 2% faster."
- [x] Cast a few spells from each hand (a fire-and-forget one, a concentration one like Flames, and
      a slow one like a ritual or master spell if you have it): each gets a log line with the
      second number about **7% smaller** (2.000 -> 1.869)
- [x] Use a shout, a power, a scroll and a staff: **no** log lines for them
- [x] Watch a mage NPC fight: they cast as usual (no log lines either)
- [x] Save, quit to the main menu, load: the log says `Casting speed bonus set to 7%` again and
      spells still get log lines

## Run E (Reset my story): no bonus, then Hagraven only
- [x] Right after **Reset my story**: `Casting speed bonus set to 0%`, and casting gives no log lines
- [x] Pick **Hagraven** and anything but Inspired by a wizard: `5%`, and a 2.000 s charge becomes 1.905 s
- [x] Load a save from **before** you picked Hagraven: casting gives no log lines (nothing carried over)

## MCM
- [x] Hagraven and Inspired by a wizard now say "Active: all of this choice's bonuses..."
- [x] Only Spider Daedra, Lich, Talos and Hermaeus Mora still say "Partly active"
- [x] (optional) Without the plugin: disable `WhoAreYou.dll` by hiding it in Vortex (or install the
      0.5.0 package minus the DLL). Hagraven then says "Partly active: faster spellcasting needs the
      mod's SKSE plugin (WhoAreYou.dll), which isn't loaded..." and nothing else breaks

# Summons, powers and Drain Knowledge testing (build 0.6.1)

**PASSED 2026-12-06:** 0.6.1 in game (Rusted-1: "they all work"). Two changes asked for after the test, built in 0.6.2: Talos' ghost wears Ancient Nord armor, shield and sword, and Drain Knowledge does 7 damage per second (was 2). See the 0.6.2 section below.

## Before you start
- [x] Remove the old Who Are You? in Vortex and install `Outputs\Who Are You 0.6.1.zip`.
- [x] Start a **new game** (an existing save should also work, but the player script gained new
      properties, so a new game is the cleanest test).

## What's new
The last four "Partly active" choices are now complete (`Docs/Stage2_Powers_Spec.md`):
- **Spider Daedra:** lesser power **Spider Call**, any time: two frostbite spiders for 30 seconds,
  one pair at a time.
- **Lich:** lesser power **Raise Bones**, any time: one skeleton for 30 seconds, one at a time.
- **Talos:** every shout has a 10% chance to call a Nord ghost warrior in iron for 30 seconds, one at a time.
- **Hermaeus Mora:** the spell **Drain Knowledge** (Alteration, Apprentice): a beam that costs 5 Magicka
  and does 2 damage per second; every 5 seconds on a living target, a random skill gets 5% of a level.
None of these summons count toward the summon limit, so they never send your own Conjuration summons away.

Bloodline is one step, so each of these is its own story: **Reset my story** between runs.

## Run F: Spider Daedra
- [x] Magic > Powers: **Spider Call**, with its description
- [x] Use it: a summoning flash in front of you, then **two frostbite spiders**. They follow you,
      attack your enemies, and ignore you and your followers. After **30 seconds** they leave with
      the same flash
- [x] Using it again while the spiders are out does **nothing**; once both are gone (or killed) it
      works again
- [x] A spider that dies early vanishes with the flash
- [x] With a Conjuration summon out (e.g. Conjure Familiar), use Spider Call: **your familiar stays**

## Run G (Reset): Lich
- [x] Magic > Powers: **Raise Bones**
- [x] Use it: one skeleton (sword and shield) for 30 seconds
- [x] Using it again while the skeleton is out does **nothing**; once it's gone (or killed) it works again
- [x] With a Conjuration summon out, use Raise Bones: **your summon stays**

## Run H (Reset): Hermaeus Mora
- [x] Magic > Alteration: **Drain Knowledge**, an Apprentice spell
- [x] Hold it on a living enemy (a bandit, a wolf): the beam drains their Health, costs about
      5 Magicka per second, and trains Alteration
- [x] Keep it on them for 5+ seconds: some skill's bar moves (check the Skills menu; tell me if it's
      too hard to see and I'll add a notification)
- [x] On a **skeleton or draugr**, or a **Dwemer spider**: it still does damage, but no skill gets XP

## Run I (Reset): Talos
- [x] Active Effects: **Talos' Voice** says "Your shouts are 5% stronger, and each shout has a 10%
      chance to call a Nord ghost warrior in iron armor to fight beside you for 30 seconds."
- [x] Shout a lot (Unrelenting Force; `player.setav shoutrecoverymult 0` in the console makes this
      quick). About 1 shout in 10: a summoning flash and a **blue, see-through Nord** named "Nord
      Ghost Warrior", in a full iron set (helmet, cuirass, gauntlets, boots, shield) with an iron sword
- [x] He fights for you, and leaves after 30 seconds (or vanishes when killed)
- [x] While he's out, more shouts never bring a second ghost
- [x] His level follows yours (`player.setlevel 30`, then the next ghost is tougher)

## MCM (any of the four runs)
- [x] The choice says "Active: all of this choice's bonuses...", and the active bonuses list the
      power or spell

## Reset and save/load
- [x] **Reset my story:** the powers and Drain Knowledge are gone from the Magic menu, and shouting
      never brings a ghost
- [x] Save while a summon is out, load: it still leaves when its 30 seconds are up
- [x] MCM: no choice says "Partly active" any more

# Ancient Nord ghost and stronger Drain Knowledge (build 0.6.2)

**PASSED 2026-12-06:** 0.6.2 in game (Rusted-1: "It works"). Stage 2 is complete.

## Before you start
- [x] Remove the old Who Are You? in Vortex and install `Outputs\Who Are You 0.6.2.zip`.
      An existing 0.6.1 save is fine (no new script properties).

## What's new
- Talos' ghost wears the **Ancient Nord** helmet, armor, gauntlets and boots, with an **Ancient Nord
  sword** and a **Banded Iron Shield** (vanilla has no Ancient Nord shield).
- **Drain Knowledge** does **7 damage per second** (was 2). It still costs 5 Magicka per second.

## Run J: Talos
- [x] Active Effects: **Talos' Voice** says "...a 10% chance to call a Nord ghost warrior in Ancient
      Nord armor to fight beside you for 30 seconds."
- [x] Shout until the ghost comes: Ancient Nord helmet, armor, gauntlets and boots, an Ancient Nord
      sword, a Banded Iron Shield, and still the blue, see-through look
- [x] He fights with the sword and blocks with the shield

## Run K (Reset): Hermaeus Mora
- [x] Magic > Alteration: Drain Knowledge's description says "drains 7 points of Health per second"
- [x] On a living enemy, Health drops clearly faster than before (about 7 per second), and skill
      XP still comes every 5 seconds
