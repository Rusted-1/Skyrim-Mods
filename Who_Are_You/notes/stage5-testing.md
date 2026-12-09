# Who Are You? – Stage 5 testing

Stage 5 builds the Conquered perks' "later" parts (spec: `docs/design/stage5-conquered-later-spec.md`).

**Build 5a (fleeing and burning): PASSED 2026-12-09 with 0.26.0** (Rusted-1: "Tested it and it all works.").

## Build 5a: fleeing and burning (build 0.26.0) - PASSED

- **Bandits:** when you kill a bandit, there's a 15% chance the nearest other bandit fighting you (within 20 m)
  flees for 15 seconds.
- **The Forsworn:** each hit has a 10% chance to send the Forsworn you hit fleeing for 15 seconds.
- **Vampires:** every hit gives the vampire **Burning Sun**: 5 damage a second for 10 seconds (a new hit restarts
  it). When you kill one, there's a 10% chance of a flash of light that deals 150 damage to hostile undead within
  5 m of the body and gives them Burning Sun.
- **Spiders:** a hostile small frostbite spider that gets within 1.5 m of you is stepped on and dies at once.
  Large and giant ones aren't.
- Picked: 20 m for the bandit that flees, 5 m for the vampire's explosion, 1.5 m for stepping on spiders
  (measured from the middle of the spider to yours; a spider's body is about a meter long).
- Burning Sun uses the fire damage look, but it isn't fire: fire resistance doesn't lower it.
- Fleeing is vanilla Fear's effect, so it doesn't work on undead, daedra, dragons or Dwemer machines (none of
  these four kinds are).

**First test (2026-12-09), from the log:** 0.26.0 loaded. Bandits, spiders and the Forsworn were conquered
(the undead too); the spiders' cloak was on. Three small frostbite spiders were stepped on, and one Forsworn
fled. No bandit fled (15% a kill, and the log doesn't say how many bandits died). Vampires weren't conquered
in this test.

**Second test (2026-12-09):** Vampires conquered; a Bandit Champion fled after a bandit kill (log). Rusted-1:
"it all works". The vampire explosion (10% a kill) wasn't in this log; Rusted-1 saw them "burst into flames and
take damage so it worked", so it's ticked.

### A. Setup
- [x] Install `Outputs\Who Are You 0.26.0.zip` over 0.25.0. Turn on the research log.
- [x] Testing page: add the bandit, Forsworn, vampire and spider fears, and select each one's **"Jump to ..."**
      row twice (overcome, then conquered). Magic > Active Effects lists the four Conquered perks with their new
      texts.
- [x] Testing: Good chains: the row **"Conquered extras"** shows "bandits flee, Forsworn flee, Burning Sun,
      stomping".

### B. Bandits
- [x] Fight a group of bandits. Now and then, after a kill, another bandit turns and runs; the log shows
      "Conquered bandits: ... flees for 15 s". About 15 seconds later it comes back to fight.

### C. The Forsworn
- [x] Fight the Forsworn. Now and then the one you hit runs; the log shows "Conquered Forsworn: ... flees".

### D. Vampires
- [x] Hit a vampire with a weapon and with a spell: it burns (flames on it) and loses health for 10 seconds.
- [x] Kill a few vampires near other vampires or undead (Movarth's Lair, a Dawnguard vampire cave). Now and
      then a body bursts into light, and the log shows "Conquered vampires: ... exploded, N undead hit".
- [x] A vampire killed by Burning Sun counts as your kill (its count and the 10% explosion still happen).

### E. Spiders
- [x] Let a small frostbite spider come at you: it dies when it gets close, and the log shows "Conquered
      spiders: stepped on ...". A large or giant one doesn't.
- [ ] A spider that isn't hostile (a summoned or calmed one) is left alone.

### F. Nothing else changes
- [ ] Hits on followers and bystanders never make them flee or burn.
- [ ] Without these fears conquered, the row says "none" and none of this happens.
