# v0.1.11 – full menu audit: no selectable text, nothing off-screen, no stray capitals (second in-game test)

## Problems found in game (0.1.10)
1. **Option names in capitals**, e.g. "IMPERIAL" in the family-tree list.
2. **Non-choices could be selected**: the step header "== Parents - the female line (9/19) ==",
   the "Current choice" line, "== Your story ==", and the Yes/No question line.
3. **Text running off screen**: the Yes/No question ("Write this story? It can't be changed
   after…") and long summary rows.
4. **The Reborn pedestal faced the wrong way.**

## Causes
- **Capitals:** Papyrus keeps one case-insensitive copy of every string, so a bare single word
  like "Imperial" takes another mod's "IMPERIAL". The 0.1.4 fix only covered descriptions.
- **Selectable text:** UIExtensions' list menu has no plain-text rows, so headers and questions
  had to be entries.

## Fix
- **Collision-proof display text.** Everything the game shows comes from a display field ending
  in an invisible space, so it's a string no other mod uses:
  - option `label`s, `group_label`s, step `label`s
  - `short_label`s ("Moment 3: ")
  - stat-bonus `label`s ("+5 Stamina ")
  - the MCM's fixed words ("Testing ", "None yet ")

  `WAY_Creator.Shown()` reads them, and lookups still use the plain id/name.
- **Only actionable entries in lists:**
  - **Step list:** the title is now a notification ("9/19: Parents - the female line (* = current
    pick)"). The current pick is marked "* " on its own entry.
  - **Summary:** the header is removed, rows use short step names ("Youth: Market guard in
    training"), and a notification says to select a line to change it.
  - **Yes/No:** a new `WAY_ConfirmMsg` (MESG `0x808`), a Skyrim pop-up with only **Yes** and
    **No**. The question comes from the `WAY_Title` text slot and wraps inside the box. There's a
    fallback menu holding only Yes/No.
  - Details pop-up (0.1.6) unchanged.
- **Width:** the longest option name "Sailing with the East Empire Company" is renamed **"East
  Empire sailor"** (id `good_east_empire_sailor`; "Around the world" requires it).
- **Pedestals:** both are turned 180°. Reborn room 141.78° → **321.78°**, vanilla AP room 225° →
  **45°** (same assumption about which side is the front).

## New automated audit (`tools/simulate_creator.py`)
The test builds every line a list menu can show and checks each one:
- every option with the "* " marker
- every group
- every summary row for every option
- every fixed entry

It fails if any line is longer than **36 visible characters**, or if a displayed field isn't
collision-proof.

## Verification
- Scripts compile.
- Plugins read back with the separate inspection tool: `WAY_ConfirmMsg` is linked, and both
  pedestal rotations are confirmed.
- The simulation and display audit passed.
- The zip was compared file by file against its folder.
- In-game recheck and SSEEdit check (plugins regenerated) pending.
