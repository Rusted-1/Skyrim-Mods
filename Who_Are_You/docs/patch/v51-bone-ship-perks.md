# v0.17.1 – Bone Ship gets your Conjuration perks

Rusted-1 (2026-12-07): "Make sure bone ship benefits from the other conjuration perks. Lets keep the three
spheres for now." (Mechanical Defenders at 56+ stays three sphere masters.)

## The problem
Bone Ship's five skeletons are placed by script, so they sit outside the summon limit. The game only
runs Conjuration perks on its own summoning, so no perk touched them.

## What they get now
- **Duration perks.** The DLL asks the game the same question it asks when it summons something: the
  "Mod Spell Duration" perk entry point, through the game's own perk function (no hook). Whatever perk
  mod is installed answers: vanilla Necromancy (x2), Ordinator's undead-summon perks, and Kinship with
  the dead A's +50%. Each skeleton then lasts that long (`WAY_SummonedActor.SetLifetime`).
- **Perks that put a spell on raised undead** (vanilla Dark Souls, Ordinator's version of it): the
  "Apply Reanimate Spell" entry point, for each skeleton. An ability goes on the skeleton; any other
  spell is cast on it by you.
- **This mod's summon boosts** (Kinship with the dead, its chain's A part, and the rest that fit
  undead): `BoostSummon`, the same code the game's own summons go through.
- **Keyword:** the Bone Ship effect now carries `MagicSummonUndead` instead of the
  `MagicSummonFamiliar` it had copied from Conjure Familiar's look, so perk conditions treat it as
  undead summoning. That also means The undead conquered's casting speed now covers it.
- Not covered: perks that raise how many summons you can have (Twin Souls): Bone Ship always brings
  five. Perks that change a summon spell's magnitude: summons have no magnitude to change.

## Research
- The arguments of each perk entry point: SkyrimSE.exe's code is encrypted on disk (Steam), so they
  were worked out from 2,000+ perk conditions in the installed plugins (Ordinator, Apocalypse,
  Wintersun, Biggie Traits, Simonrim). Mod Spell Duration's second tab always holds spell checks, the
  third actor checks: (perk owner, spell, target).
- Ordinator keeps vanilla perk FormIDs with new contents (Dark Souls 0x581DE is Ordinator's Ravenous
  Dead), so nothing here looks for a perk by its ID.

## Checker
- The Bone Ship effect carries exactly MagicSummonUndead; BoneShipSpell is wired; Bone Ship asks for
  the duration, sets each skeleton's lifetime, applies the reanimate spell and the boosts; NoteSummon
  and Bone Ship share `BoostSummon`; both natives are declared, registered and ask their entry point.

DLL 0.17.1 (two new natives: `GetPerkSpellDuration`, `ApplyPerkReanimateSpell`). Testing:
`notes/stage4-testing.md`.
