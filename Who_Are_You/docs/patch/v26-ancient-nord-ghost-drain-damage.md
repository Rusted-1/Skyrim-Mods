# v0.6.2 – Ancient Nord ghost, stronger Drain Knowledge

0.6.1 passed in game on 2026-12-06 (all four choices work). Rusted-1 asked for two changes after the test:

- **Talos' ghost warrior** now wears the player's **Ancient Nord** set (helmet, cuirass, gauntlets,
  boots) and carries an **Ancient Nord sword**, "to make it more fitting". Vanilla has no Ancient Nord
  shield (draugr carry iron or ebony ones), so Rusted-1 picked the **Banded Iron Shield**. The outfit
  `WAY_TalosGhostOutfit` now lists the five items directly (it used to point at the iron set's
  leveled list). The gear is set in `tools/build_plugins.py` (`TALOS_GHOST_OUTFIT`, `TALOS_GHOST_WEAPON`).
- **Drain Knowledge** does **7 damage per second** (was 2, "simply too weak"). The cost stays 5
  Magicka per second. The description shows the new number by itself (`<mag>`).
- Talos' perk text now says "in Ancient Nord armor".
- `tools/simulate_creator.py` checks the ghost's exact gear and the 7 damage.

Testing: `notes/stage2-testing.md`, "Ancient Nord ghost and stronger Drain Knowledge (build 0.6.2)".
