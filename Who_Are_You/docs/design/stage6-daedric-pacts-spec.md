# Stage 6: the last three Daedric pacts (Namira, Sheogorath, Vaermina)

**Stage 6 complete: all three PASSED with 0.32.0** (Rusted-1, 2026-12-09). 0.33.0 adds a setting to feed with a key
instead of the Activate button (Rusted-1's request).

The other 14 pacts were built in Stage 2. These three do nothing yet (status "none"): choosing one in the creator
gives no bonus. This spec says how each could work; the questions at the end need Rusted-1's answers before
building. *Picked* marks numbers I chose.

Rusted-1's boxes, as in the diagram:
- **Namira:** "Feed on corpses to gain +10 to health, stamina, and magic, for 30 seconds."
- **Sheogorath:** "You are randomly teleported to a random person's house for 5 seconds, then teleported back.
  Random chance for you to burst into flames or frost, damaging everyone around you and yourself for 20 seconds
  for 5 points of damage per second."
- **Vaermina:** "Killing a sleeping enemy causes them to spawn a friendly ghost that will attack other enemies
  until it is dead."

Spelling for the player text: "magic" becomes "Magicka", and the stats get capitals (Health, Stamina, Magicka).

## 1. Namira: feeding on corpses
- **How:** like the Ring of Namira. Looking at a dead person shows a **Feed** button; feeding plays the game's own
  feeding animation (the same command the ring uses) and gives +10 Health, Stamina and Magicka for 30 seconds.
- Vanilla's ring works through a perk with an "activate" entry and a small script; this pact gets its own perk
  built the same way, so it works without the ring and doesn't change the ring.
- Feeding again while it's active starts the 30 seconds over (it doesn't add up). Each body can be fed on once
  (*picked*).
- If you also wear the Ring of Namira, or are a Dawnguard vampire, the game may show two Feed buttons; both work.
- Whatever the game does when someone sees you feed (as with the ring) happens here too.

## 2. Sheogorath: the teleport and the bursts
**The teleport**
- **How:** at a random moment, about once every 1 to 3 in-game days (*picked*), you're moved into a random
  person's house somewhere in Skyrim, and 5 seconds later back to the exact spot you left.
- The house list comes from the game files: town houses (interior cells marked as houses), not player homes,
  inns, shops, dungeons or Solstheim (*picked*). It would also work with houses added by other mods only if they
  mark them the same way.
- Never while it could break something (*picked*): not in combat, in dialogue or a menu, on a horse, swimming,
  in jail, during the start (before your past is written), inside a quest scene, or while the game won't let you
  fast travel (that covers most quest moments and places like Sovngarde).
- A short message first, e.g. "Sheogorath wants to show you something." (*picked*)
- To check while building: whether the house doors can be reached from a script while their town isn't loaded
  (load doors usually are; if not, a fixed list of houses).

**The bursts**
- **How:** at a random moment, about once every in-game day (*picked*), you burst into flames or frost (50/50):
  for 20 seconds you and everyone within 3 m (*picked*) take 5 damage a second (fire or frost, like a Flame
  Cloak that also burns you).
- Built like the mod's other cloaks (Fire and Flame's aura), plus a damage effect on you.

## 3. Vaermina: ghosts from sleeping enemies
- **How:** when you kill an enemy who was asleep (bandits in their beds at night, for example), a ghost of them
  rises: their look and gear with the ghost glow (like Talos' ghost), on your side. It fights enemies near you and
  follows you.
- It lasts until it's killed. So that they don't pile up, at most 3 at a time (*picked*), and one leaves after
  2 minutes without a fight (*picked*, like the Dremora warriors).
- It doesn't count toward your summon limit (the mod's rule for its summons).
- To check in the game (first build): whether "asleep" can still be read at the moment of the killing blow. If
  not, the mod remembers who was asleep when you got near them.

## Build order (suggestion)
1. **6a, Namira** (the perk and feeding). **Built in 0.31.0** (testing: `notes/stage6-testing.md`).
2. **6b, Vaermina** (the ghosts; one in-game check on sleeping). **Built in 0.32.0.**
3. **6c, Sheogorath** (the bursts, then the teleport and its house list). **Built in 0.32.0** (Rusted-1 asked
   for all three pacts at once; testing: `notes/stage6-testing.md`).

Each gets rows on the MCM Testing page (e.g. "Sheogorath: teleport now", "burst now"), so nobody has to wait
days for a random moment.

## Questions for Rusted-1
1. **Namira, which corpses:** only people (like the Ring of Namira), or animals too?
2. **Sheogorath, how often:** is about once every 1 to 3 days for the teleport, and about once a day for the
   bursts, right? Or should one of them be rarer or more frequent?
3. **Sheogorath, the bursts hitting "everyone around you":** everyone (followers, guards and townspeople may
   fight back, and it may count as assault), or only enemies and you?
4. **Sheogorath, can the burst kill you?** 5 a second for 20 seconds is 100 damage. Suggestion: it can't take you
   below 1 Health.
5. **Vaermina, who counts as a "sleeping enemy":** only people hostile to you (bandits, Forsworn, necromancers
   and the like), or anyone you kill in their sleep?
6. **Vaermina, the ghost:** a ghost copy of the person you killed (suggested), or a generic ghost?
7. **Vaermina, "until it is dead":** is at most 3 at a time, leaving after 2 minutes without a fight, OK?

## Decisions (Rusted-1, 2026-12-09)
1. **Namira:** only people.
2. **Sheogorath, how often:** as suggested (the teleport about once every 1 to 3 days, the bursts about once a day).
3. **Sheogorath, the bursts:** they hurt **only you**, not the people around you.
4. **Sheogorath, deadly:** yes, a burst can kill you.
5. **Vaermina, sleeping enemies:** only hostile groups and factions (bandits, Forsworn, necromancers and the like).
6. **Vaermina, the ghost:** a generic ghost, not a copy of the person.
7. **Vaermina, the limits:** at most **5** ghosts at a time; one leaves after **30 seconds** without a fight.
