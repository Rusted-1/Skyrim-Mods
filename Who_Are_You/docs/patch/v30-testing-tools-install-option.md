# v0.7.3 – Testing tools as an install option

Rusted-1 (2026-12-06): the testing tools should be a FOMOD option.

- The installer has a third page, **Testing tools**: "No testing tools" (recommended) or "Testing
  tools". The second installs one file, `SKSE\Plugins\WhoAreYou\testing.json` (no extra plugin).
- The MCM shows the testing tools only while that file exists (`JContainers.fileExistsAtPath`); the
  0.7.2 on/off switch in the MCM is gone. "Reset my story" is always there.
- `tools/package.py` writes the file into the FOMOD's `TestingTools` folder and checks it's in the
  zip; `tools/simulate_creator.py` checks the installer option, the file and the MCM agree.

Testing: `notes/stage3-testing.md` (0.7.3).
