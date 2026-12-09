# Stage 6 testing: the last three Daedric pacts

Spec: `docs/design/stage6-daedric-pacts-spec.md`.

## Build 6a: Namira (build 0.31.0)

- With Namira's pact, looking at a dead person shows a **Feed** button (like the Ring of Namira). Feeding plays
  the game's own feeding and gives **Namira's Feast**: +10 Health, Stamina and Magicka for 30 seconds. Feeding
  again starts the 30 seconds over. Each body only once (the game marks it as eaten).
- Only people: no Feed button on animals, creatures, or living people.
- The pact's text in the creator now reads "+10 to Health, Stamina and Magicka" (it said "health, stamina, and
  magic").
- Testing page, "Testing: Good chains" section, at the bottom: **Namira's pact** (on/off, whatever your past
  says) and **Spawn a dead bandit** (lies in front of you when the menu closes; not your kill).

### A. Setup
- [ ] Install `Outputs\Who Are You 0.31.0.zip` over 0.30.0. Turn on the research log.
- [ ] Testing page: "Namira's pact" switches to On. Magic > Active Effects shows Namira's Pact and its text.

### B. Feeding
- [ ] "Spawn a dead bandit": looking at the body shows Feed (as well as Search).
- [ ] Feed: the feeding animation plays; Active Effects shows Namira's Feast (Fortify Health, Stamina and
      Magicka, 10 each, 30 s). The log shows "Namira: fed on Bandit".
- [ ] The same body has no Feed button any more. A second body works and starts the 30 seconds over.
- [ ] A dead animal (a wolf, a skeever) has no Feed button.

### C. Off again
- [ ] Testing page: "Namira's pact" to Off: dead people show no Feed button.
- [ ] A new character who picks Namira in the creator gets the pact (Active Effects) and can feed.
