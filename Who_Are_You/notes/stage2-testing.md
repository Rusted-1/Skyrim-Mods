# Who Are You? – Stage 2 step 1 testing (build 0.2.0: abilities)

**PASSED 2026-12-05:** 0.2.0 in game (all items), 0.2.2 SSEEdit with no errors.

## Before you start
- [ ] In Vortex, remove the old Who Are You? and install `Outputs\Who Are You 0.2.0.zip`.
      Choose **Show** for Active Effects (so you can see the bonuses).
- [ ] Run SSEEdit *Check for Errors* on `WhoAreYou.esp` and `WhoAreYou - Hidden Bonuses.esp`.
- [ ] Start a **new game**. 0.2.0 adds a player alias to the creator quest, which old saves won't pick up.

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
- [ ] Bloodline: Werebear: Swiftness 5%
- [ ] Heritage: Nord: **9%** frost (2 + ancestors 1 + great-grandparents 2 + parents 4)
- [ ] Heritage: Breton: **8%** magic (2 + 1 + 2 + 3)
- [ ] Heritage: Argonian: **6%** disease (2 + parents 4)
- [ ] **Argonian Lungs** (water breathing): the female parent is Argonian. Try swimming under water.
- [ ] Born: A Loving Home: +5 Health, +5 Stamina, +5 Magicka
- [ ] Raised in Skyrim: Resist Frost 3%
- [ ] Youth: Market Guard: Swiftness 5%
- [ ] No Imperial ability (gold finding is a script, step 3)

Totals (0.2.2) (they stack): frost 9 + 3 = 12%, magic 8%, move speed +10%.
- [ ] You visibly walk/run a little faster than before confirming

## 2. Save and load (family-tree numbers)
- [ ] Save, quit to the main menu, load: Heritage: Nord still shows **9%** (not 2%)
- [ ] Quit the game completely, start it again, load: still **9%**

## 3. MCM
- [ ] "Active bonuses" lists each ability, and the family ones with their total, e.g.
      "Heritage: Nord +9%"
- [ ] Highlight Werebear: "Partly active…" (its 5% less damage from any source is a perk, step 2)
- [ ] Highlight A loving home: "Active: all of this choice's bonuses…"
- [ ] Highlight Imperial or an attraction choice: "Not active yet…"
- [ ] Prejudice "No one": "This choice has no bonuses."
- [ ] "Reset my story" removes every ability, and move speed drops back

## 4. Hide option
- [ ] Reinstall and choose **Hide** for Active Effects: the abilities no longer show under Active
      Effects, but the stats still change and the MCM still lists them

## Not built yet (later steps)
- Step 2: perks (damage bonuses, prices, persuasion, armor, skill-rate and sneaking speed)
- Step 3: scripts (fall damage, gold/ingredients/scrolls, Azura, Boethiah, Molag Bal, Kynareth, drinks)
- Casting speed: our own SKSE plugin (needs a C++ toolchain; I'll ask before installing anything)
- Summons and powers: Stage 5

---

# Stage 2 step 2 testing (build 0.3.0: perks)

**PASSED 2026-12-05:** 0.3.1 in game (all runs) and SSEEdit with no errors.

## Before you start
- [ ] Install `Outputs\Who Are You 0.3.0.zip` (Show for Active Effects) and run SSEEdit *Check for
      Errors* on `WhoAreYou.esp` and `WhoAreYou - Hidden Bonuses.esp`.
- [ ] New game, or MCM > **Reset my story** and confirm again: a story confirmed in 0.2.x doesn't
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

- [ ] Active Effects: Blessing of Zenithar, Heritage: Orsimer ("...**10**% more protection..."),
      Born: A Bad Home, Raised in Elsweyr, Youth: Street Thief, Attraction: Nords, Prejudice: Khajiit,
      each with its text
- [ ] Ulfberth's price is lower than before (Zenithar 5% and Nords 5% stack)
- [ ] Heavy armor rating is a little higher (Orsimer 10%)
- [ ] Sneaking: you move a bit faster while crouched (Elsweyr 3%), normal speed standing
- [ ] Pickpocket chance is 10% higher than before
- [ ] Save, quit the game completely, load: Heritage: Orsimer still says 10%, and armor stays higher

## Run B (Reset my story first)
- Bloodline: **Vampire Lord**: hit an enemy with a melee weapon or fists, and you get a little
  health, stamina and magicka back
- [ ] The drain happens on melee hits and not with a bow

## Run C (optional): Jyggalag and bounties
- Bloodline: **Jyggalag**. Take a bounty from a Jarl's steward or an innkeeper ("Bounty: ..."),
  then travel to the target
- [ ] Console check when you find the target: click it and type `getfactionrank FEXXX90D`. Replace
      XXX with WhoAreYou.esp's light-plugin slot (Vortex's Plugins tab shows it, e.g. FE:012 = 012).
      **0** = marked as a bounty target (Jyggalag's 5% applies), **-1** = not marked

## MCM
- [ ] Zenithar, Orsimer, A bad home, Elsweyr: "Active: all of this choice's bonuses..."
- [ ] Street thief, Nords, Khajiit: "Partly active..." (gold finding and persuasion are scripts, step 3)

## Hide option
- [ ] With **Hide**, none of the new effects show under Active Effects, but prices still change
