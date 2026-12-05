# v0.1.16 – quest script data matches the Creation Kit exactly

## Found by SSEEdit (Check for Errors on 0.1.15)
`Warning: Unused data in: WAY_MCMQuest [QUST:FE000805] \ VMAD - Virtual Machine Adapter`
(0 errors).

## Cause
In a quest's VMAD, the script-fragments block is: version (int8), fragment count (uint16) and
then a **file name** (uint16 length + text). The Creation Kit writes that file name even when
there are no fragments: an empty name, `00 00`. `tools/esp.py` left it out, so readers took the
alias count as the name length and read everything after it 2 bytes off.

The bug was in every build since 0.1.0. On `WAY_MCMQuest` the misread part is the player alias
that runs SkyUI's `SKI_PlayerLoadGameAlias`, which re-registers the MCM after loading a save.

## Fix
- `vmad()` now writes `02 | 00 00 | 00 00` (version, 0 fragments, empty file name).
- `WAY_MCMQuest`'s VMAD tail is now byte-identical to a CK-made MCM quest (evgCLAMBER's),
  apart from the quest FormID.
- `WAY_CreatorQuest` is fixed the same way.

## Verification
- The bytes were compared with a CK-made quest.
- Only `WhoAreYou.esp` changed. The AP, Reborn and Hidden Bonuses plugins are byte-identical.
- The zip was compared file by file against its folder.
- SSEEdit recheck pending.
