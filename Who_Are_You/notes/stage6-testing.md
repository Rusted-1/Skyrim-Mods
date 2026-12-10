# Stage 6 testing: the last three Daedric pacts

**Builds 6a to 6c PASSED with 0.32.0** (Rusted-1, 2026-12-09: "It works."). Stage 6 is complete; 0.33.0 adds the
feed key setting (below).

Spec: `docs/design/stage6-daedric-pacts-spec.md`.

## Build 6a: Namira (built in 0.31.0; test it with 0.32.0)

- With Namira's pact, looking at a dead person shows a **Feed** button (like the Ring of Namira). Feeding plays
  the game's own feeding and gives **Namira's Feast**: +10 Health, Stamina and Magicka for 30 seconds. Feeding
  again starts the 30 seconds over. Each body only once (the game marks it as eaten).
- Only people: no Feed button on animals, creatures, or living people.
- The pact's text in the creator now reads "+10 to Health, Stamina and Magicka" (it said "health, stamina, and
  magic").
- Testing page, "Testing: Good chains" section, at the bottom: **Namira's pact** (on/off, whatever your past
  says) and **Spawn a dead bandit** (lies in front of you when the menu closes; not your kill).

### A. Setup
- [x] Install `Outputs\Who Are You 0.32.0.zip` over 0.30.0 or 0.31.0. Turn on the research log.
- [x] Testing page: "Namira's pact" switches to On. Magic > Active Effects shows Namira's Pact and its text.

### B. Feeding
- [x] "Spawn a dead bandit": looking at the body shows Feed (as well as Search).
- [x] Feed: the feeding animation plays; Active Effects shows Namira's Feast (Fortify Health, Stamina and
      Magicka, 10 each, 30 s). The log shows "Namira: fed on Bandit".
- [x] The same body has no Feed button any more. A second body works and starts the 30 seconds over.
- [x] A dead animal (a wolf, a skeever) has no Feed button.

### C. Off again
- [x] Testing page: "Namira's pact" to Off: dead people show no Feed button.
- [x] A new character who picks Namira in the creator gets the pact (Active Effects) and can feed.

## Builds 6b and 6c: Vaermina and Sheogorath (build 0.32.0)

Rusted-1 asked for all three pacts at once, so 0.32.0 has Namira (above), Vaermina and Sheogorath. All Testing page
rows are in the "Testing: Good chains" section, at the bottom.

**Vaermina:** kill an enemy in their sleep and a **Nightmare Ghost** rises where they fell and fights for you
(a generic warrior with the ghost glow, at your level). At most 5; one fades after 30 seconds without a fight.
"Enemy" = hostile to you before anything happened (bandits, Forsworn and the like); a townsperson you murder in
bed doesn't count. Asleep = the game still says so as they die, or the mod saw them asleep and they never
started fighting.

**Sheogorath:** about every 1 to 3 days, as soon as nothing could break (not fighting, in a menu, a conversation
or a scene, riding, swimming, sitting, or where fast travel is off), "Sheogorath wants to show you something."
and you're moved into one of 88 town houses for 5 seconds, then back to the same spot. About once a day you burst
into flames or frost: 5 damage a second for 20 seconds, to you only, and it can kill you.

Picked: the ghost's look (a generic warrior, "Nightmare Ghost"); the burst's frequency of every 12 to 36 hours
("about once a day"); the houses (town houses and farms from the game files; not player homes, inns, shops,
jails, barracks, cellars, halls of the dead, the orphanage, Calixto's house or the Jarl's longhouse).

### D. Vaermina
- [x] Testing page: "Vaermina's pact" to On. Active Effects shows Vaermina's Pact and its text.
- [x] "Vaermina: raise a ghost now": a Nightmare Ghost appears next to you with the ghost glow, follows you and
      fights for you.
- [x] Leave it out of combat: it fades after about 30 seconds.
- [x] The real thing: a bandit camp at night (or Swindler's Den), sneak up on a sleeping bandit and kill them:
      a ghost rises. The log shows "Vaermina: ... died; asleep TRUE, hostile TRUE".
- [x] Kill an awake bandit: no ghost (log "asleep FALSE"). With "Vaermina: any hostile kill counts" On: a ghost.
- [x] Six ghosts in a row (the test row): only 5 are out at once (log "no ghost (5 out already)").

### E. Sheogorath
- [x] Testing page: "Sheogorath's pact" to On. Active Effects shows Sheogorath's Pact and its text.
- [x] "Sheogorath: a trip now": the message, a loading screen, you stand inside someone's house, and 5 seconds
      later you're back where you were, facing the same way. The log names the house. Try it 2 or 3 times.
- [x] "Sheogorath: a burst now": flames or frost on you and "Sheogorath sets you on fire!" (or "covers you in
      frost!"); Active Effects shows Sheogorath's Flames (or Frost); you lose 5 Health a second for 20 seconds.
- [x] Wait a game day or two (console `set timescale to 2000`, or wait/sleep): a burst and a trip happen on their
      own. No trip while fighting or in a conversation.

### F. Off again
- [x] Testing page: both pacts to Off: no more ghosts, trips or bursts.

## 0.33.0: Namira's feed key (Rusted-1: "an option to use a different button bind for the feeding")

*0.38.4 (Rusted-1: "it has to be more accessible"): the two rows moved to the Your Story page, section "Namira's pact", named "Feed with" and "Feed key". Test them there: `notes/leftover-testing.md`, C.* **PASSED with 0.38.4 (Rusted-1, 2026-12-10).**

Good moments page, Settings: **"Namira: feed with"** switches between **Activate button** (the Feed choice when
you activate a dead person, as before) and **Feed key**. With Feed key, the Feed choice leaves the Activate button
(it only searches), and **"Namira: feed key"** (default G, *picked*: unbound in vanilla) feeds on the dead person
under your crosshair. Both ways feed the same way (the game's feeding, then Namira's Feast).

- [x] Install `Outputs\Who Are You 0.33.0.zip`. Good moments page: the two new rows under Settings.
- [x] "Namira: feed with" to Feed key: activating a dead bandit only searches; G feeds.
- [x] Pick another key under "Namira: feed key": that key feeds, G doesn't. A key that's already in use asks first.
- [x] The same body can't be fed on twice ("You have already fed on this body.").
- [x] Back to Activate button: the Feed choice is back, and the key does nothing.
- [x] Save, load: the setting and the key stay.
