# 02 – How Alternate Perspective starts a game (AP 4.1, Reborn, 2026-12-01)

Read from AP's shipped script sources and its plugin records.

## Flow
1. A new game puts the player in **`APStartCell`** (`AlternatePerspective.esp` `0x2C1D00`), where
   they make their character.
2. Talking to **the Messenger** sends `AP_MessengerMenuOpen`. `APDialoguePlayer` opens AP's
   custom menu, which lists start options from `Data/SKSE/AlternatePerspective/*.json` (AP 4.0's
   JSON registration). Picking one sends `AP_MessengerMenuSelect` and stores `StartingQuest`.
3. Walking into the exit trigger (`APEnterGameTrigger`) calls `APMessengerUtil.enterGame()`. It
   starts `StartingQuest`, or moves the player to the Helgen inn by default, then waits for the
   player to leave the cell.

## Why a pedestal, and not an edit to AP
- **Placing an object in `APStartCell`** needs no change to AP's own records, so AP updates
  can't break it. The Book of Origins' AP patch does exactly this: one placed book.
- Hooking the Messenger's dialogue or AP's menu would mean overriding AP records or scripts.

## Reborn rebuilds the room
`Alternate Perspective Reborn.esp` places 321 new objects, disables 13 of AP's, and moves the
Messenger and the player spawn:

| | Vanilla AP room | Reborn room |
|---|---|---|
| Player spawn (`PlayerSpawn002`) | (2337, 2381, 112) | (2048, 2232, −288) |
| Messenger | (2120, 2163, 121) | (2030, 3032, 101) |
| Book of Origins book | (2052, 2477, 176) | (992, 2278, −218) |

So Reborn needs its own patch. Ours contains a single override that **moves the same pedestal**,
so you never get two.

## Cell header
Any plugin placing a reference in the cell must also carry the cell's own record. Our patches
copy it exactly from AP (AP patch) and from Reborn (Reborn patch). The Reborn patch loads last,
so Reborn's lighting and imagespace win.
