# Leftover tests (build 0.38.4)

Sorted 2026-12-10 from the 33 boxes left open in Stages 1 to 7. 21 were closed without a game test: 9 because
the code guarantees them (the reason is written next to each box), 3 because Rusted-1 had already said the
Dremora talk, and 9 research-log boxes (Stage 4, Step 5 F) because everything that research was for has since
been built and passed. These are what's left. Install `Outputs\Who Are You 0.38.4.zip` through Vortex; one
session covers all of it (about 15 minutes).

## A. Old save and the balance (0.38.0 and 0.38.1)
- [ ] Load a save from 0.37.0 or older that has fears. Testing page: the fear counts now show the new goals
      (bandits 50 / 100, werewolves 5 / 20, and so on).
- [ ] A fear whose count was already past its new goal (e.g. 8 werewolves against the new 5): the next kill of
      that kind overcomes it.
- [ ] Good moments page: A werewolf best friend's goal shows 15, The freezing Argonian's 100.

## B. Followers and bystanders (0.38.2 fix; Stage 5, 5a F)
Needs Conquered vampires (Testing page: add the vampire fear, select its "Jump to ..." row twice).
Testing: Good chains page, "Speed and powers": **Spawn a vampire follower** (0.38.3) puts a friendly fledgling
vampire on your side when you close the menu (it fights beside you but doesn't follow you; your own followers are
left alone). **Spawn a weak vampire** gives a hostile one.
- [ ] Hit a hostile vampire: it still burns.
- [ ] Hit the vampire follower (or Serana) once: it doesn't burn. WhoAreYou.log says
      "Testing: a vampire follower appeared (teammate True, hostile False)". A bystander you hit once
      doesn't burn or flee either.

## C. Namira's feed key (0.33.0; Stage 6, all 6 boxes there)
Needs Namira's pact. Since 0.38.4 the setting is on the **Your Story** page, in its own **Namira's pact** section
under the fears (shown while you have the pact). The Good moments page no longer has it.
- [ ] "Feed with" to Feed key: activating a dead bandit only searches; G feeds.
- [ ] Pick another key under "Feed key": that key feeds, G doesn't. A key already in use asks first.
- [ ] The same body can't be fed on twice ("You have already fed on this body.").
- [ ] Back to Activate button: the Feed choice is back, and the key does nothing.
- [ ] Save, load: the setting and the key stay.

## D. Family bonus notifications (0.35.0; Stage 7, all 3 boxes there)
- [ ] "Family test: rewrite my tree" with each shape: the notification names the bonus and the race(s);
      Outlier says "from your father" or "from your mother".
- [ ] A tree with no shape: "Family test: no family bonus."
- [ ] Write a story by hand with a shape: the notification comes after "Your past has been written."

## Set aside until release testing (Stage 1, Optional)
Each needs a Vortex profile without that mod, so they wait for the final install test.
- Without Alternate Perspective Reborn: the vanilla AP room's pedestal spot looks right.
- Without Alternate Perspective: the journal arrives after the Helgen cart ride.
