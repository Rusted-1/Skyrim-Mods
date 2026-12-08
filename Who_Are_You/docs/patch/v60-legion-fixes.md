# v0.21.2 – Summon the Legion fixes (Stage 4 step 4, build 4e-1)

Fixes from Rusted-1's first in-game test of Summon the Legion (2026-12-07).

## Following you without jamming
- Out of a fight the soldiers no longer march in formation around you (each kept a set spot, so they
  walked into each other whenever you or the commander turned). Each kind now has its own follow
  package (a copy of vanilla's summon follow package) with its own distance, so they spread out on
  their own. The formation is only used when they arrive and when stragglers catch up.
- The guardians still keep to the commander. When the commander falls there is no ring any more:
  everyone just follows you.

## Stronger
- They were already at your level, but vanilla's skeleton class gives them little Health and low
  skills. Now, before your summon boosts:
  - Health: your base Health × 100% for warriors, 75% for archers and mages, 150% for guardians and
    200% for the commander.
  - One-handed, Two-handed, Archery, Block, Heavy and Light Armor and Destruction: your level + 30
    (at least 40, at most 100).

## Quick to fight
- They're aggressive now, and out of a fight any enemy that comes within 25 m of you is attacked at
  once (the guardians stay by the commander). Nobody has to get hit first.

## Armor fit
- Vanilla's armor ties the left foot to a bone named "NPC L Foot [Lft ]", but the skeleton's rig calls
  it "NPC L Foot [LLft ]", so boots (and the lower edge of some cuirasses) didn't follow the foot. The
  mod now ships copies of those vanilla meshes, taken from the vanilla archives, with only that bone
  name changed (`Meshes\WhoAreYou\Skeleton`, 9 pieces: steel plate, Elven, Orcish and Ebony boots and
  cuirasses, and the Adept robes). Gauntlets, helmets and shields were already fine.
- The mages wear vanilla's own skeleton mage hood (the one vanilla's skeleton mages wear) instead of
  a copy of the Adept hood, which sat too low.
- Pieces vanilla already made for skeletons are worn as they are; helmets whose first vanilla
  armature is for a beast race now take the human one (for the Swarm).

## The freeze
- There was no crash log. The game stalled as the first fight after a cell change began, with 15
  soldiers each keeping a set spot around you while pathing mods (NPC Pathing NG, Walk With Me) worked
  out their paths. That's the likely cause but it's not proven. Only the 2 guardians keep a set spot
  now; tell me if it happens again.

## Picked (for Rusted-1 to confirm)
- The Health shares and the skill formula above.
- Follow distances (in game units, about 70 to a metre): guardians and commander 200–450, warriors
  250–550, mages 400–700, archers 450–800.
- 25 m for attacking enemies near you; aggressive AI.
- The vanilla skeleton mage hood for the mages.

## Checker
- Each soldier is aggressive with its own follow package and distances; WAY_Army sets Health and skills
  by role and attacks enemies within 25 m; no soldier keeps a spot around you any more.
- Every armature copy whose vanilla mesh uses the human foot bone wears our copy, and that copy exists
  and uses the skeleton's bone name; vanilla pieces worn as they are must be made for skeletons.

DLL 0.21.2 (version only). Testing: `Docs/Stage4_Testing.md`.
