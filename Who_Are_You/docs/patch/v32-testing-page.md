# v0.8.1 – A Testing page in the MCM, and adding any or all fears

Rusted-1 (2026-12-06): the testing tools should have their own window in the MCM, with a way to add
all the fears (or as many as you want) "so I can test them all at once".

- The MCM has a second page, **Testing**, only with the "Testing tools" install option (`OnConfigOpen`
  sets the pages when `testing.json` exists). The "Your Story" page keeps only Reset my story.
- Every fear has a row on it, in the story or not. Selecting one that isn't on gives it to you
  (`WAY_PlayerAlias.TestAddFear`: the same start as a story fear, plus its ability, plus the kill
  watcher if the story didn't give it). **Add all fears** does all 12.
- A fear that's on has a second row: Add 5 to the count | Jump to N. The soul-trap and atronach gear
  buttons are always there.
- Reset my story also removes the fears added this way and the watcher it added.
- `tools/simulate_creator.py` checks the page, the buttons, `TestAddFear` and the clean-up.

Testing: `notes/stage3-testing.md` (0.8.1, section 0).
