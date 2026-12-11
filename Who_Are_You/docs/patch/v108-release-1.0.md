# v1.0.0 – release candidate

Everything that 0.38.5 does, made ready for people downloading it. The clean-install test is in
`notes/release-1.0-testing.md`; the mod page text is in `docs/mod-page.md`.

- **Texts that promised too much** (Rusted-1's choices, 2026-12-10): Watching the fighters no longer says weapons are
  drawn 15% faster (never built: "Remove the phrase"); One with the snow says its frost spells drain 20% more stamina,
  which is what the game does ("Text says 20%").
- **No more "later version"**: 33 Good moments were still marked partly built from Stage 4 step 1, so the MCM told
  players "the rest arrive in a later version". All are whole. `simulate_creator.py` now fails for any option that
  isn't.
- **The Your Story page's last section** is called "The creator" (it was "Testing"); Reset my story's help text says
  what it does, for every player.
- **The installer**: the Alternate Perspective patches can only be ticked when their mods are installed (they would
  stop the game from starting without them); a "Missing requirements" page appears when SkyUI or UIExtensions is
  missing; the Testing tools description covers all three Testing pages; the installer's description is current.
- **WhoAreYou.dll** reports 1.0.0, and the note installed next to it says what it does today.
