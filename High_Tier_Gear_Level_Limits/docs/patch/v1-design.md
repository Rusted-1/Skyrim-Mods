# v1 design (2026-12-19)

- **SPID**: ship same-named copies of the three `_DISTR.ini` files. `build_spid.py` sets the level field (4th) to
  30 (Northern God) or 45 (Daedric Lord, Markynaz). It asserts the field was `NONE` and the line has 7 fields,
  and skips Dremora and Redoran Guard rules. It adds one comment line and writes one UTF-8 BOM with CRLF.
  The originals had three BOMs. Vortex reports a file conflict, and the patch is set to load after.
- **Plugin**: `High Tier Gear Level Limits.esp`, ESL-flagged, file version 1.70, author Rusted-1. It overrides the
  six Skyrim.esm lists that Legendary Alpha Shields was winning, copying its subrecords byte for byte. Only the two
  spike shields' LVLO level changes, from 12 to 32. It keeps form version 40. Masters are Alpha's masters
  plus Alpha itself, so no FormIDs needed remapping.
- **Levels picked by me**: 30 for Northern God (Ebony-class heavy), 45 for Daedric (vanilla Daedric starts at 48),
  32 for AR 36 shields (agreed earlier; vanilla Ebony-tier start).
- `check_patch.py` proves:
  - the HEDR count, ESL flag, author, and that masters are present and active;
  - each record has exactly 2 differing subrecords, with the right levels and LLCT;
  - no later plugin overrides the lists;
  - each SPID file lost no rule, changed only the level field, and has no unlimited non-Dremora rule left.
