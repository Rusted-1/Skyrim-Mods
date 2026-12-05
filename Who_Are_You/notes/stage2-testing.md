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
