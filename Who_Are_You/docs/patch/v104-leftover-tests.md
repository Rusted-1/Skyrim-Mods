# v0.38.2 – the leftover tests sorted, and one fix

- **Fix:** the Conquered perks' hit reactions (Burning Sun on vampires, the Forsworn fleeing, the Falmer losing
  you) now only happen to enemies. Before, hitting a vampire follower such as Serana by mistake set her burning.
  `simulate_creator.py` checks the guard stays in place.
- The 33 test boxes left open in Stages 1 to 7 were sorted: 9 closed because the code guarantees them (each has
  its reason), 3 because the Dremora were already confirmed talking, 9 research-log boxes because everything
  that research was for has since been built and passed. The 12 left are in `notes/leftover-testing.md`.
