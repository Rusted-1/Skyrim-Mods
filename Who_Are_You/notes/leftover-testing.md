# Leftover tests (build 0.38.5)

Sorted 2026-12-10 from the 33 boxes left open in Stages 1 to 7. 21 were closed without a game test: 9 because
the code guarantees them (the reason is written next to each box), 3 because Rusted-1 had already said the
Dremora talk, and 9 research-log boxes (Stage 4, Step 5 F) because everything that research was for has since
been built and passed. These are what's left. Install `Outputs\Who Are You 0.38.5.zip` through Vortex; one
session covers all of it (about 15 minutes).

## A. Old save and the balance (0.38.0 and 0.38.1)
- [x] Load a save from 0.37.0 or older that has fears. Testing page: the fear counts now show the new goals
      (bandits 50 / 100, werewolves 5 / 20, and so on).
- [x] A fear whose count was already past its new goal (e.g. 8 werewolves against the new 5): the next kill of
      that kind overcomes it.
- [x] Good moments page: A werewolf best friend's goal shows 15, The freezing Argonian's 100.

## B. Followers and bystanders (0.38.2 fix; Stage 5, 5a F)
Needs Conquered vampires (Testing page: add the vampire fear, select its "Jump to ..." row twice).
Testing: Good chains page, "Speed and powers": **Spawn a vampire follower** (0.38.3) puts a friendly fledgling
vampire on your side when you close the menu (it fights beside you but doesn't follow you; your own followers are
left alone). **Spawn a weak vampire** gives a hostile one.
- [x] Hit a hostile vampire: it still burns.
- [x] Hit the vampire follower (or Serana) once: it doesn't burn. WhoAreYou.log says
      "Testing: a vampire follower appeared (teammate True, hostile False)". A bystander you hit once
      doesn't burn or flee either.

## C. Namira's feed key (0.33.0; Stage 6, all 6 boxes there)
Needs Namira's pact. Since 0.38.4 the setting is on the **Your Story** page, in its own **Namira's pact** section
under the fears (shown while you have the pact). The Good moments page no longer has it.
- [x] "Feed with" to Feed key: activating a dead bandit only searches; G feeds.
- [x] Pick another key under "Feed key": that key feeds, G doesn't. A key already in use asks first.
- [x] The same body can't be fed on twice ("You have already fed on this body.").
- [x] Back to Activate button: the Feed choice is back, and the key does nothing.
- [x] Save, load: the setting and the key stay.

*A, B and C passed (Rusted-1, 2026-12-10: "A. B. and C. All work").*

## D. Family bonus notifications (0.35.0; Stage 7, all 3 boxes there)
*0.38.4 test (Rusted-1, 2026-12-10): the notification appeared but said +0, and no bonus was applied. Cause: Skyrim
keeps a script's count of global functions in 9 bits (at most 511); WAY_Balance had 554, so the game saw only the
first 42 and every other call gave 0 - the family modifiers and 14 other numbers (list in
`docs/patch/v107-balance-script-limit.md`). Fixed in 0.38.5 (WAY_Balance has only the 60 numbers the scripts use).*
- [x] "Family test: rewrite my tree" with each shape: the notification names the bonus, the race(s) and the right
      number (Pure Blood +8, Favored +6, 50-50 +3, Intertwined +2, Outlier/How?/Genetic Soup +1), and the Your Story
      bonus list shows it, e.g. "(Pure Blood +8)";
      Outlier says "from your father" or "from your mother".
- [x] A tree with no shape: "Family test: no family bonus."
- [x] Write a story by hand with a shape: the notification comes after "Your past has been written."

*D passed with 0.38.5 (Rusted-1, 2026-12-10: "They work now!").*

## E. The other numbers that were 0 (0.38.0 to 0.38.4; fixed in 0.38.5)
*Closed without a game test (Rusted-1, 2026-12-10: "E is fine since the code works now and it already sorta worked before").*
Only if you have these; otherwise skip. With the research log on, the log on load shows the right numbers.
- [-] Born to smith (refund chance) or The Freezing Argonian (potions last longer): the log line on load is no longer 0%.
- [-] Conquered bandits or Forsworn: now and then one flees again.

## Set aside until release testing (Stage 1, Optional)
Each needs a Vortex profile without that mod, so they wait for the final install test.
- Without Alternate Perspective Reborn: the vanilla AP room's pedestal spot looks right.
- Without Alternate Perspective: the journal arrives after the Helgen cart ride.
