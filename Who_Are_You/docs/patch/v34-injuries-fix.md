# v0.9.1 – Injuries fix and updated descriptions

Rusted-1 tested 0.9.0: the injuries "don't seem to work".

- Fixed: a speed change that is always on never applied. Skyrim refreshes movement speed only when
  carry weight changes too, and the build added that refresh (a 0.1 carry-weight "nudge") only to
  speed changes with conditions. Every ability that changes speed now gets the nudge (Damaged Lungs,
  Bad Legs, the daedra summon boost and older choices); `tools/simulate_creator.py` checks it.
- New: `WAY_Native.Log` (DLL native) writes Papyrus lines to `WhoAreYou.log`. Each injury the
  Testing page adds logs Stamina, Magicka, carry weight, speed, Stamina regeneration and weapon
  speed before and after, so the next test shows which part doesn't change.
- Descriptions brought in line with what is built (`build_options.DESC_UPDATES`): The bandit raid
  (what "less loot" means), Trying to breathe water, Ate the alchemist's shop, Melted the forge,
  Can't swim, A weak stomach, The Fus mishap, Alchemy disaster, Headbutting rocks, Foxy passes away
  (which animals), The Dwemer trap. Every fear now ends with how many kills overcome and conquer
  it. Texts that ended without a full stop get one.

Testing: `notes/stage3-testing.md` (0.9.1).
