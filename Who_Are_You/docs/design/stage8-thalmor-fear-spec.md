# Stage 8: a new fear, The Thalmor interrogation

**Built in 0.36.0** with Rusted-1's answers (below) and **PASSED**. Testing: `notes/stage8-testing.md`.

Rusted-1's idea from 2026-12-06 (`Docs/Ideas_For_Later.md`), the first of the "build near the end" ideas. It's a
new Bad moment that works like the other 12 fears: a penalty from the start, overcome by killing them, then a
Conquered bonus. This spec says how it would work; the questions at the end need Rusted-1's answers before
building. *Picked* marks things I chose.

Rusted-1's boxes, spelling fixed:
- **Fear:** "You were interrogated by the Thalmor. Their methods put the Dragon Cult to shame: they hurt you in
  ways not even your soul will forget. Take 20% more damage from the Thalmor and move 5% slower while fighting
  them."
- **Overcome:** "You have overcome the fear by killing 15 Thalmor."
- **Conquered:** "You have killed many Thalmor now, and they fear you as they should. They are little more than
  would-be rulers, and you take great pleasure whenever you kill one. You deal 25% more damage to the Thalmor,
  and when you kill one you gain a filled black soul gem, as you deny them the afterlife they wish for. This
  counts towards Conjuration magic. Kill 30 Thalmor to unlock."

Spelling fixed: "thalmor" / "thalmore" / "Thalmore" → Thalmor; "there methods" → "their methods"; "the dragon
cults" → "the Dragon Cult"; "not even you soul" → "not even your soul"; "Killing 15 Thalmore forsworn" →
"killing 15 Thalmor" ("forsworn" looks left over from the Forsworn fear); "little more then" → "little more
than"; "wannabe rulers" → "would-be rulers" (*picked*; say if you'd rather keep "wannabe").

## How it would work
Built the same way as the Forsworn fear, so it gets everything the fears already have for free: the MCM's
"Your fears" row with the kill count, the Testing page's spawn and add buttons, the overcome and Conquered
messages, Reset my story.

- **Who counts as Thalmor:** anyone in the game's Thalmor faction (`ThalmorFaction`, 0x39F26): the soldiers,
  wizards and justiciars (*picked*; see question 3). When building, I'll check the game files that the roadside
  patrols and the Embassy's guards are in it too.
- **The fear:** 20% more damage from them (any hit, weapon or spell), and 5% slower while you're in combat
  with at least one of them (like the bandit, Falmer, wolf and Forsworn fears' "while fighting them").
- **Overcome** at 15 of your own kills: the penalty goes away.
- **Conquered** at 30 kills in all (see question 2):
  - 25% more damage to the Thalmor.
  - Each Thalmor you kill puts a **filled black soul gem** in your inventory, with a message (*picked*: "You
    deny them the afterlife: a black soul gem."). It's a real gem holding a human soul, so it can recharge
    weapons or make grand enchantments.
  - The Conjuration part: question 1.
- **Testing page:** "Spawn 3 Thalmor" (a hostile Thalmor patrol soldier), like the other fears' spawn rows.

## Questions for Rusted-1
1. **"This counts towards Conjuration magic":** what should it mean?
   - (a) Each kill gives you the Conjuration experience of trapping a soul (as if you had cast Soul Trap on
     them). My suggestion.
   - (b) It's just flavor: the gem is what you get.
   - (c) Something else.
2. **The numbers:** the other fears use the "three times" rule (overcome at 25, Conquered at 75 in all). Your
   box says 15 to overcome and 30 to conquer. Keep **15 and 30** (Thalmor are rarer than bandits; my
   suggestion), or 15 and 45 like the others?
3. **Who counts:** the Thalmor faction only (my suggestion), or also people working with them who aren't in it
   (for example the hired mercenaries and Thalmor-friendly guards in some quests)?
4. **Where it goes in the creator:** the new fear needs a Bad moment box. Should I add it from this text (my
   suggestion: it appears in the Bad moments list like the others), or will you add a box to the diagram first?

## Decisions (Rusted-1, 2026-12-09)
1. **(a)**: each Conquered kill gives the Conjuration experience of a Soul Trap (*picked*: the spell's cost in the
   game files, 107, as skill use).
2. **15 and 30**, as in the box.
3. **Just the Thalmor.** In the game files that's the Thalmor faction plus the College's Thalmor faction (Ancano
   and Estormo are only in that one); the Embassy guards get the Thalmor faction from their templates. Prisoners
   don't count.
4. The Bad moment is the left box of the picture Rusted-1 sent (2026-12-06); it isn't in the diagram file, so the
   tools add it with that text, spelling fixed.

Built differently from the spec, *picked*:
- The name is **The Thalmor interrogation** (like "The Forsworn ambush"): "Interrogated by the Thalmor" is too
  long for the creator's summary list.
- "20% more damage from the Thalmor": their weapon hits, and damage spells while you fight them (a perk can't
  tell who cast a spell).
- The Testing page's spawned Thalmor are made to attack (patrols don't attack on sight).
- The fears' lists inside the mod were renamed (FearKey to FearKeys and so on) so saves made before this build
  get the 13th fear.
