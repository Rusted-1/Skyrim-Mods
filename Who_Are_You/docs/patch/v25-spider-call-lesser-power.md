# v0.6.1 – Spider Call is a lesser power

Spider Daedra's **Spider Call** was a greater power (once a day). Two frostbite spiders aren't
strong enough to deserve that slot (Rusted-1, 2026-12-05), so it's now a **lesser power** that can be
used any time, like the Lich's Raise Bones.

- Like Raise Bones, it's **one pair at a time**: using it again while either spider is still out
  does nothing (`WAY_PlayerAlias.UsePower` keeps the two spiders it placed).
- The power's description now says "Only one pair at a time." instead of "Once a day."
- `tools/bonuses.py` POWERS sets the power type, and `tools/build_plugins.py` takes it from there.
- `tools/simulate_creator.py` checks that both powers are lesser and limited to one lot of summons.
- The 0.6.0 in-game test wasn't run yet; `notes/stage2-testing.md` now targets 0.6.1.
