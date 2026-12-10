# Stage 8 testing: the Thalmor fear (build 0.36.0)

**PASSED with 0.36.0** (Rusted-1, 2026-12-09: "The thalmor fear works."). Stage 8 is complete.

A new Bad moment, **The Thalmor interrogation** (in the Fears group), built like the Forsworn fear
(spec: `docs/design/stage8-thalmor-fear-spec.md`):
- **The fear:** 20% more damage from the Thalmor's weapons. While you fight them, you move 5% slower and damage
  spells hurt you 20% more (a perk can't tell who cast a spell, so it's every damage spell during the fight).
- **Overcome** at 15 Thalmor kills; **Conquered** at 30 in all: 25% more damage to them, and each Thalmor you
  kill gives you a filled black soul gem ("You deny them the afterlife: a black soul gem.") and the Conjuration
  experience of a Soul Trap.
- Who counts: the Thalmor faction (soldiers, wizards, justiciars, the Embassy, Ondolemar, Elenwen) and the
  College's Thalmor (Ancano, Estormo). Not their prisoners.

The fears' lists were renamed inside the mod, so a save made with an older version picks up the 13th fear too.

## A. The creator
- [x] Install `Outputs\Who Are You 0.36.0.zip`. Turn on the research log.
- [x] A new game (or Reset my story): a Bad moment's list has **The Thalmor interrogation** under Fears, with the
      fixed text and "Kill 15 Thalmor to overcome this fear, and 30 in all to conquer it."

## B. The fear (Testing page: add the fear, then "Spawn 3 Thalmor")
- [x] Testing page: the Thalmor fear's row is there (with the other 12). Add it: Active Effects shows Fear of the
      Thalmor and its text.
- [x] "Spawn 3 Thalmor": three Thalmor soldiers appear and attack you.
- [x] While fighting them you're slower (Fear: The Thalmor in Active Effects), and their hits hurt more.
- [x] Each kill counts (the Your Story page's fears list: "Thalmor killed"). At 15: overcome.

## C. Conquered
- [x] "Add 5 to the count" up to 30 (or kill them): the Conquered message; Active Effects shows Conquered: The
      Thalmor.
- [x] Kill a Thalmor: a filled black soul gem in your inventory, the message, and Conjuration experience (the
      skill bar moves).
- [x] Kill someone else (a bandit): no gem.

## D. An old save
- [x] Load a save made with 0.35.0 or earlier: the Testing page lists 13 fears, and the Thalmor fear works when
      added.
