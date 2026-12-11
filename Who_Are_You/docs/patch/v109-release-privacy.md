# v109 - 1.0.0: the release files no longer name their builder

The 1.0.0 release candidate was rebuilt so nothing in the download points to the person or PC that made it.
Nothing in the game changes.

- **Plugins**: the author field of all four plugins is now "Rusted-1" (`tools/esp.py`).
- **Compiled scripts**: the Papyrus compiler writes the Windows user name and computer name into every `.pex`.
  The new `tools/scrub_pex.py` sets them to "Rusted-1" and empty after every compile; `Build-Scripts.ps1` runs it.
  The game never reads these two fields, and the rest of each file is unchanged.
- **SKSE plugin**: the DLL carried full source paths from the build PC (log and assert locations). It is now built
  with `/d1trimfile`, so they read `Plugin\src\main.cpp` (`Plugin/CMakeLists.txt`).
- **Script comments**: notes that named a tester now say "Rusted-1".
- **Packaging**: the new `tools/privacy_check.py` runs on every zip `package.py` makes. It looks for the PC's user
  name, computer name and folders (read from the PC at run time, never stored), email addresses, Windows paths,
  the compiler's header fields and the plugins' author, and removes the zip if any are found.
