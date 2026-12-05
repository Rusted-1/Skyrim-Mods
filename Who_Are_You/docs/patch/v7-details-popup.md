# v0.1.6 – option details as a pop-up with two buttons (first in-game test)

## Problem found in game
On the option details screen, **every description line could be highlighted and selected**,
like a button. Only "Choose this" and "Back" should be selectable, with mouse and controller.
Cause: UIExtensions' list menu has no plain-text rows, so each description line was a list entry.

## Fix
The details screen is now a **standard Skyrim message box**: the option's name and full
description as plain text, with two real buttons, **Choose this** and **Back**.

Vanilla message boxes have fixed text, so the text is filled in by Skyrim's alias text
replacement:
- **`WhoAreYou.esp`** has new records:
  - `WAY_DetailsMsg` (MESG `0x806`): a message box owned by `WAY_CreatorQuest`. Its text is
    `<Alias=WAY_Title>` followed by `<Alias=WAY_Text1>` … `<Alias=WAY_Text4>`, and its buttons
    are "Choose this" (0) and "Back" (1).
  - `WAY_TextCarrier` (MISC `0x807`): a hidden item.
  - Five optional reference aliases on `WAY_CreatorQuest` (`WAY_Title`, `WAY_Text1-4`, flags
    Optional + Allow Disabled), wired to the script as `TextSlot0-4`.
- **`WAY_Creator.FillTextSlots`** places five disabled, persistent carrier references once. It
  forces one into each alias and renames them with SKSE `SetDisplayName` to the option's name and
  description pieces. `WAY_DetailsMsg.Show()` then returns which button was pressed.
- **`tools/build_options.py`** pre-splits every description into at most 4 `chunks` of up to
  180 characters at word boundaries. This keeps the earlier fix: no word-splitting in Papyrus.
- **Fallback:** if a rename doesn't take (checked with `GetDisplayName`) or a record is
  missing, the creator shows the text in a plain `Debug.MessageBox`, then a two-entry menu
  holding only "Choose this" and "Back".

## Notes
- **Start a new game to test.** The new aliases and properties on the already-running creator
  quest aren't guaranteed to appear in saves made with an earlier build.
- The two AP patches are unchanged, byte for byte.

## Verification
- Scripts compile.
- The plugin was read back with the separate inspection tool: every script property resolves,
  and the text slots point at aliases 0-4.
- The simulation passed 3,000 runs, now checking the chunks instead of lines.
- The zip was compared file by file against its folder.
- SSEEdit check and in-game test pending.
