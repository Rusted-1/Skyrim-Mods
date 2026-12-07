# v0.20.1 – the Minor Oblivion Gate keeps sending daedra, and looks minor

Rusted-1 (2026-12-07): "It spawned in fine, but only one dedra would spawn, no others would spawn at all,
just one at a time. Also the minor oblivion gate should represent it being minor, it should just be a
floating ball of light, like the summon magic for conjuration but constantly going."

## Why only one came through
- In 0.20.0 the gate opened and sent its first daedra itself, but every later one depended on
  `WAY_ChainAuras`' shared one-second timer. Rusted-1's log shows the gate opening and closing with no
  further spawns, so that timer never reached the gate. The exact reason isn't in the log; rather than
  guess, the gate no longer depends on it.

## Fixed
- Each gate is now its own object, `WAY_MinorGate` (an activator with a script), with its own
  one-second timer: the first daedra at once, then one every 5 s, up to 5 at a time, then it closes and
  sends them back. `WAY_ChainAuras` only places and closes gates (one, or two with the B Mastery).
- Every daedra that comes through is logged: "Minor Oblivion Gate: Dremora comes through (2 out)".

## New look
- The gate is a floating ball of conjuration light: vanilla's summoning-spell hand effect
  (`Magic\SummonHandFX01.nif`), three times as big, about 1.4 m off the ground, set to its charged,
  always-spinning state. The fire pillar is gone. Daedra appear with the summoning flash beside it and
  drop to the ground.

## Picked (for Rusted-1 to confirm)
- The ball's size (3x the hand's) and height (100 units, about 1.4 m).

## Checker
- The gate is an unnamed activator with that model and WAY_MinorGate; it runs its own timer, respects
  the limit, logs, and sends the daedra back on closing; WAY_ChainAuras no longer drives it.

DLL 0.20.1 (version only). Testing: `Docs/Stage4_Testing.md`.
