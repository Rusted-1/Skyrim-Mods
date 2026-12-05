# v0.1.13 – pop-ups with fixed text (alias text replacement didn't work)

## Problem found in game (0.1.12)
Every pop-up that relied on alias text replacement showed **"[...]"** instead of its text:
- the option details (title and all four text slots)
- the Yes/No confirm question

Skyrim shows "[...]" when a `<Alias=...>` tag can't be filled in. The renamed hidden carrier
references (SetDisplayName, verified with GetDisplayName) were never picked up by the message's
text replacement.

## Fix: only parts proven to work in game
- **Picking an option** now shows:
  1. A plain `Debug.MessageBox` with the option's name and full description, and **OK**. This is
     the same kind of box as the step explanations, which displayed correctly.
  2. A fixed pop-up, **"Take this into your past?"**, with **Choose this** / **Back**.
- **Yes/No questions** are fixed pop-ups, one per question:
  - `WAY_ConfirmMsg` (`0x808`) "Write your past? It can't be changed afterwards."
  - **new** `WAY_StartOverMsg` (`0x80B`) "Clear every choice and start over?"
- **Removed:** the hidden carrier item (`0x807`, not to be reused), the five text-slot aliases on
  `WAY_CreatorQuest`, the `TextSlot0-4` / `WAY_TextCarrier` properties, and `FillTextSlots` /
  `SetSlotText`.
- `WAY_DetailsMsg` (`0x806`) keeps its FormID with fixed text.
- `options.json` still contains the pre-split `chunks`, but nothing uses them any more.

## Verification
- Scripts compile.
- The plugin's three pop-ups were read back (text and buttons). Script properties match the
  compiled script exactly, with no text-slot leftovers.
- The simulation passed.
- The zip was compared file by file against its folder.
- The AP patches are unchanged.
- In-game check pending.
