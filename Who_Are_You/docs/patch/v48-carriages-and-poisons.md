# v0.15.2 – Animated Carriage passengers stay friendly; poisoned hits are noticed

Rusted-1 (2026-12-07), testing 0.15.1: "It all works except for the poison stuff." Also: "it's anyone who
is from the mod animated carriages" who turn hostile.

## Animated Carriage
- **Cause:** Animated Carriage's passenger and driver scripts (`zxAC_PassengerAliasScript`,
  `zxAC_JustOnCartAliasScript`) treat any OnHit from the player on a moving cart as an attack. The
  passenger stops the cart, joins an enemy faction and starts combat; the driver does the same after
  3 hits.
- Our cloaks put an effect on everyone around the player about once a second: the watcher, Kynareth's
  and Foxy's calm, and the chain auras. Each time, the game reports it to scripts as a hit by the player.
- **Fix:** those effects now carry *No Hit Event* (MGEF flag 0x10). Vanilla uses this flag for what
  touches everyone around (Detect Life, Aura Whisper, the Imperials' Voice of the Emperor). The watcher
  still hears every real hit; only its own touch is no longer reported. Checker: every effect applied
  by any of our cloaks has the flag.

## Poisons (The freezing Argonian B / Mastery)
- **Cause:** `WhoAreYou.log` had no poison lines. A poisoned weapon hit is reported as a plain weapon
  hit, and a one-charge poison is already used up when the script reads the weapon.
- **Fix:** WAY_ChainAuras.PoisonHit now sees a poisoned hit three ways:
  1. the poison still on the weapon (several charges);
  2. the poison that was on that hand's weapon before this hit and is gone after it. The script
     remembers it when you apply a poison (OnObjectEquipped) and after each hit;
  3. the DLL's new `GetPlayerPoisonOn(target, maxAge)`: a player-cast poison effect that landed on the
     target within the last 1.5 s. It reads the target's active effects and is not a hook.
- PoisonKill also uses `GetPlayerPoisonOn` when the victim isn't in its list (a poison still working on
  them as they die).
- **Log lines:** "Poison applied", "Poisoned hit (how)", "The Plague", "Poison spreads", plus each
  poison cast.

DLL 0.15.2. Testing: `notes/stage4-testing.md`.
