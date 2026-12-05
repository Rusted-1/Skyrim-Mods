# Who Are You? – Stage 1 testing checklist (build 0.1.11)

**PASSED 2026-12-05:** 0.1.15 in game (all items), 0.1.16 SSEEdit with no errors. STAGE 1 COMPLETE.

## Recheck from the second test (fixed in 0.1.11) - PASSED 2026-12-05
- [x] No option names in capitals (e.g. "Imperial" in the family tree)
- [x] No selectable headers: the step title shows as a top-left notification instead, and your
      current pick is marked with "*"
- [x] Confirm / Start over are pop-ups with only **Yes** and **No**, and the question fits
- [x] Summary rows fit on screen ("Moment 3: …", "Youth: …")
- [x] The Reborn pedestal now faces you (turned 180°)

## Not built yet (later)
- Family-tree unique modifiers (Genetic Soup, Pure Blood, 50-50, Favored, Outlier, How?). On hold
  by choice; open questions: Genetic Soup needs 10 races but the tree has 8 picks, what counts as
  50-50, and whether overlapping modifiers stack.

## Before you start
- [x] In Vortex, remove the old Who Are You? and install `Outputs\Who Are You 0.1.11.zip`. Tick
      the Alternate Perspective and Reborn options.
- [x] Run SSEEdit *Check for Errors* on `WhoAreYou.esp`. It's been regenerated since the last check.
- [x] Start a **new game**. Older saves may not pick up the creator's new parts.

## Already passed (first test, 0.1.3)
- [x] The pedestal opens the creator
- [x] Picks register, and steps move forward
- [x] The MCM page shows the story

## 1. Pedestal
- [x] Send the start-room coordinates: x 1583.38, y 2507.62, z −287.18, facing 141.78° (Reborn room)
- [x] The pedestal stands where you chose, on the floor, facing the right way (after the 180° turn)

## 2. Option details pop-up (new in 0.1.6)
- [x] Picking an option opens a Skyrim pop-up with its name and full description
- [x] Only two buttons, **Choose this** and **Back**, and nothing else can be highlighted
- [x] Works with mouse **and** controller
- [x] A long one shows all its text, with no odd capitals. *Struck by lightning* is the longest
      (Good moments)
- [x] If you see a plain box with just **OK** and then a small two-button menu, the fallback was
      used. Tell me, because the main pop-up didn't work

## 3. Creator menus
- [x] Back goes to the previous step
- [x] "Pick one at random" fills the step and moves on
- [x] "Randomize everything" fills all steps and goes to the summary
- [x] Summary: selecting a step lets you change it; "Start over" clears everything
- [x] Esc/Tab closes the creator, and reopening carries on where you left off
- [x] Chains: "Foxy passes away" only appears after "Foxy" was picked in an earlier moment
- [x] A defining moment can't be picked twice

## 4. Text (fixed in 0.1.4 / 0.1.7 / 0.1.8)
- [x] Attraction/prejudice options say what they do with that race or group, and a single race
      shows double the numbers of a group
- [x] Prejudice has "No one" (not "None")

## 5. Confirming and test bonuses
- [x] Confirm, then confirm "Yes": you get "Your story is written." and the journal (if any) is removed
- [x] To check the 3 test bonuses, pick **Kynareth** or **Arkay** as your bloodline (it's one pick,
      so try the other after "Reset my story") and put **Nord** somewhere in the family tree:
  - [x] Kynareth: +5 stamina, or Arkay: +5 health (check the stats)
  - [x] Nord: "Nord Blood (test)" under Magic > Active Effects

## 6. MCM (new in 0.1.5 / 0.1.9)
- [x] Questions on the left, answers on the right, no overlapping
- [x] Highlighting a choice: the bottom bar says if its bonuses are active / not built yet
- [x] Selecting a choice: a pop-up with its full description
- [x] "Active bonuses" lists exactly what was applied (or "None yet")
- [x] "Reset my story" removes the bonuses and gives the journal back

## 7. Journal
- [x] Leave the start room without finishing: the "Who Are You?" journal appears in your pack
- [x] Reading it opens the creator where you left off

## Optional
- [ ] Without Reborn: the vanilla AP room pedestal (my estimated spot) looks right
- [ ] Without Alternate Perspective: the journal arrives after the Helgen cart ride
