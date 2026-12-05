# v0.1.5 – MCM story page layout (first in-game test)

## Problems found in game
On **MCM > Who Are You? > Your Story**:
1. **Questions and answers drew over each other**, e.g. "Defining moment 2 (Bad)" and "The vampire
   in the nursery". Each row was a single text option with the answer as its value, inside one
   half-width column, and long questions and answers don't both fit there.
2. **The prejudice answer was blank** when "None" was picked. SkyUI shows an option value that
   is literally "None" as empty.

## Fix
- **`WAY_MCM`** now uses SkyUI's `LEFT_TO_RIGHT` fill: the question in the left column and the
  answer in the right column of the same row, each with a full half-page of room. The "Testing"
  section follows below.
- **The prejudice option "None" is renamed "No one".** Its id stays `prej_none`, so saved choices
  keep working.
- **`tools/simulate_creator.py`** now fails if any option is named "None".

## Verification
- Scripts compile.
- The simulation passed 3,000 runs.
- The zip was compared file by file against its folder.
- In-game recheck pending.
