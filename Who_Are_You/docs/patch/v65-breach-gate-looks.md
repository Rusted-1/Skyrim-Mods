# v0.23.1 – Breach of Oblivion: more gate looks (Stage 4 step 4, build 4f)

Breach of Oblivion can now use two more Oblivion gate mods' gates, when they're installed: **s6o6t Lore -
Oblivion Gates** and **Oblivion Gates Remade**. Nothing from either mod is shipped, and neither is required:
the mod only points at their models while their plugin is loaded, the same way it uses The Cause's gate.

## The looks
- **The Cause** (Creation Club): as in 0.23.0, with its own opening and closing animation.
- **s6o6t Lore:** s6o6t's gate, about 5 m tall.
- **Gates Remade:** Oblivion Gates Remade's full gate, made about 5 m tall.
- **Conjuration ball:** the big floating ball, always there.
- Both new gates are empty frames (they're the ruins left after the Oblivion Crisis), so a spinning ball of
  conjuration light (the Minor Gate's) fills the opening. They fade in when the gate opens; when it closes,
  the ball goes out and the frame fades away.
- You can walk through all of them: WhoAreYou.dll turns off the new gates' collision too.

## MCM
- Good moments page, Settings: **"Breach of Oblivion: gate look"**. Automatic (the default) uses the first
  one installed: The Cause, then s6o6t Lore, then Gates Remade, then the conjuration ball. You can also pick
  any installed gate; gates that aren't installed are skipped. It applies to the next gate.
- The Testing page's "Breach look" switch is gone; the setting does its job.

## Picked numbers (for Rusted-1 to confirm)
- s6o6t's gate at 90% (about 4.9 m tall); Gates Remade's at 43% (about 5 m).
- The ball in their openings at 5 times its size (about 1.6 m across), about 1.9 m up.
- The beam starts near each gate's top; the fire cloak is around its middle, at the same size as on
  The Cause's gate.
