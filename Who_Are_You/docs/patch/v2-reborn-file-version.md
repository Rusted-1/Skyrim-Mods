# v0.1.1 – Reborn patch file version fix

## Problem
SSEEdit's *Check for Errors* on `WhoAreYou - Alternate Perspective Reborn.esp`:

```
CELL \ LTMP - Lighting Template -> Found a STAT reference, expected: LGTM,NULL
CELL \ XCIM - Image Space -> [000000C5] <Error: Could not be resolved>
```

The patch carries a copy of Reborn's `APStartCell` header. That header points at Reborn's own
lighting template (`APRebornLightingTemplate`) and imagespace (`APRebornIS`), which have object
IDs `0xC4` and `0xC5`. Those IDs are below `0x800`, which only plugins with file version
(HEDR) **1.71** may use. In a 1.70 plugin, a reference to an object ID below 0x800 is redirected
to Skyrim.esm. So the patch pointed the room at a Skyrim.esm static and a missing imagespace, and
Reborn's start room would have lost its lighting.

## Fix
- `WhoAreYou - Alternate Perspective Reborn.esp` is now file version **1.71**, the same as Reborn
  itself. Anyone running Reborn is already on a game version that supports 1.71.
- `WhoAreYou.esp` and the AP patch stay at **1.70**, so they still load on SE 1.5.97.
- `tools/esp.py`: `header()` takes a `version` argument.
- `tools/build_plugins.py`: the AP patch build now **fails** if its copied cell header ever
  refers to a non-Skyrim.esm object ID below 0x800 (`low_id_refs`), so this can't slip through
  silently again.

## Verification
- SSEEdit *Check for Errors*: `WhoAreYou.esp` and the AP patch had no errors. The Reborn patch
  recheck after this fix is pending.
- In-game test pending.
