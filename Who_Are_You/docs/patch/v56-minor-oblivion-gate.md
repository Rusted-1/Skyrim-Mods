# v0.20.0 – Stage 4 step 4d: the Minor Oblivion Gate

Rusted-1 (2026-12-07): "Start build 4d". Build 4d of step 4.

## New
| Part | What it does | How |
|---|---|---|
| Scamps for chores B | the **Minor Oblivion Gate** spell (Expert Conjuration, 120 Magicka): a breach opens 3 m in front of you for 2 minutes; right away and every 5 s a Dremora or flame atronach comes through to fight for you, up to 5 at a time; when the gate closes they go back. One gate at a time | power 10 in `WAY_PlayerAlias.UsePower`; `WAY_ChainAuras.OpenGate` / `GateTick` / `GateSpawn` / `CloseGate` on the 1-second timer |
| Scamps for chores B Mastery | two gates at once ("Scamps Mastery: Dagon's Heir"); the Breach of Oblivion power is still to come (4f) | `scampsBM` in `OpenGate` |

- The spell is a daedra summon (keyword MagicSummonFire): Scamps B's 15% lower cost and 10% faster
  casting apply, and so do the Conjuration cost perks (vanilla's Expert half-cost perk, Ordinator's).
- The gate's 2 minutes go through the game's duration perks (like Bone Ship since 0.17.1), so Scamps A
  Mastery's +25% and an overhaul's summon-duration perks keep it open longer.
- What comes through gets this mod's summon boosts (Scamps A / A Mastery for daedra). The daedra are
  allied copies of vanilla Dremora (EncDremoraMelee01-05) and flame atronachs (the conjured and the
  Potent one), placed by script: they don't count toward your summon limit.
- The look is vanilla: a pillar of fire (FXFirePillar01) with burning flames and their sound
  (FXfireWithEmbersHeavy); each daedra arrives with the summoning flash.
- Reset my story (or losing the part) takes the spell and closes any open gate.
- No DLL change besides the version; no hooks.

## Picked (for Rusted-1 to confirm)
- **"Medium powered":** the strongest Dremora / flame atronach whose level is at most **60%** of
  yours (Dremora levels 6, 12, 19, 27, 36; never the level-46 one or a Dremora Lord; flame atronach 5
  or 10).
- **Half Dremora, half flame atronachs** (each one a coin flip).
- The gate opens **3 m in front of you** (the design says "where you cast").
- With the gate limit reached, casting again **closes the gate with the least time left** and opens
  the new one.
- The B Mastery's name: **Scamps Mastery: Dagon's Heir**.
- The breach's look (the fire pillar and flames) until 4f's gate model is decided.

## Testing page
- Testing: Good chains, Speed and powers: "Open a Minor Oblivion Gate" (free of Magicka).

## Checker
- The spell is Expert Conjuration at 120 Magicka with the daedra-summon keyword; UsePower 10 opens a
  gate with no daily limit; Refresh gives the spell and closes gates when the parts go; the timer keeps
  them going; spawns respect the limit, lifetime and boosts; closing sends the daedra back; the copies,
  their levels, the look and the numbers match `bonuses.GATE`; Scamps B left CHAIN_LATER and B Mastery
  waits only for the Breach; the Testing button exists.

DLL 0.20.0 (version only). Testing: `Docs/Stage4_Testing.md`.
