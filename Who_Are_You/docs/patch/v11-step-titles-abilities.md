# v0.1.12 – step titles, every bonus visible as an ability, "your past" wording (third in-game test)

## Third in-game test (0.1.11): results
- **Passed:**
  - test bonuses apply
  - controller works
  - creator menus (Back, random, summary, start over, resume)
  - MCM (highlight, description pop-up, Active bonuses, reset)
  - journal hand-off
- **Kynareth / Arkay didn't show under Active Effects.** They were plain base-stat changes
  (+5 stamina / health), which Skyrim never lists there.
- **Picking an option didn't show its description as expected.** Still being diagnosed: a
  screenshot of the pop-up was requested. The MCM's description pop-up works.
- **Requests:**
  - say which part of the family line a list is for
  - "Your story is written" → "Your past has been written"

## Changes
- **Every bonus is an ability**, so it shows under Magic > Active Effects. There are new test
  abilities in `WhoAreYou.esp`, using vanilla's Peak Value Modifier effects as vanilla abilities
  do:
  - `WAY_TestKynareth` (`0x809`) "Kynareth's Gift (test)", AbFortifyStamina 5
  - `WAY_TestArkay` (`0x80A`) "Arkay's Gift (test)", AbFortifyHealth 5

  Kynareth and Arkay now use them instead of base-stat changes. The `av` effect type stays
  supported, but won't be used for bonuses.
- **Step title entry:** every step list now starts with a title line, e.g. "== Parents - the
  female line ==" or "== When you were young ==". Selecting it opens a plain Skyrim message box
  explaining the step. For family-tree steps it says which line and generation you're picking
  for, and that the generation adds +1 to +4 to its race's bonus.
  - It's generated in `tools/build_options.py` (`head_label`, `help`) and kept within the list
    width.
  - The audit now checks it too.
  - The notification now just says "9/19 - * marks your current pick".
- **Wording:** the creator's messages say "past" instead of "story":
  - "Your past has been written."
  - "Write your past? It can't be changed afterwards."
  - "Your past is saved…"
  - "Your past: select a line to change it."

## Verification
- Scripts compile.
- The new abilities were read back from the plugin: effect, magnitude and FormIDs match
  `options.json`.
- The simulation and display audit passed.
- The zip was compared file by file against its folder.
- The AP patches are unchanged.
