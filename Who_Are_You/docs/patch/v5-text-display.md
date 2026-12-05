# v0.1.4 – description text display fix (first in-game test)

## Problems found in game
On the option details screen (e.g. "The vampire in the nursery"):
1. **Lines ran off the right edge.** Text was wrapped at 52 characters, but the list menu only
   fits about 38.
2. **Words had random capitals:** "when You were young A Vampire…", "his little BODY A dried…".
   The diagram text is written correctly.

## Cause of the capitals
The creator split each description into single words in Papyrus (`StringUtil.Split`) to wrap
it. The Papyrus VM keeps **one shared, case-insensitive copy of every string**. When a word
matches a string that any loaded script already uses ("You", "A", "Vampire", "BODY", "when"),
it takes that script's capitalization.

## Fix
- **`tools/build_options.py`** now pre-wraps every description into `"lines"` (36 characters
  maximum) in `options.json`. It also tidies each description so it starts with a capital
  letter and ends with punctuation, and turns "+ 3%" into "+3%".
- **`WAY_Creator.ShowDetails`** shows those whole lines as they are. The in-game word-splitting
  (`WrapText`) is **removed**, and the compiled script has no `StringUtil.Split` calls left.
  Whole lines don't match other scripts' strings, so their capitals stay as written.
- **`tools/simulate_creator.py`** now checks that every option has `lines`:
  - each line fits 36 characters
  - the lines join back into the exact description
  - descriptions are capitalized and punctuated
  - there are no hidden control characters

## Verification
- Scripts compile.
- The simulation passed 3,000 runs.
- The zip was compared file by file against its folder.
- In-game recheck pending.
