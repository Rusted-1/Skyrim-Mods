# v0.22.1 – Army fixes (Stage 4 step 4, build 4e-2)

Fixes from Rusted-1's first Swarm test: "some of them just straight up have human skin/parts on them" and
"they won't attack someone right away, or if they do they run around a lot and don't directly attack
them." The Legion was re-checked too and had the same two problems.

## No more human skin on the skeletons
- Many vanilla armor meshes draw the bare arms, hands and the body under a robe as separate shapes, with
  the skin shader and the human body texture. A skeleton's own bones are drawn under any armor, so those
  human parts covered them.
- The mod's fitted copies of those vanilla meshes (taken from vanilla's own archives, as before) now hide
  those shapes (one flag per shape; nothing else in the file changes), so the bones show through.
- Swarm: iron, steel and leather cuirasses, steel gauntlets and leather gloves.
- Legion: the guardians' Orcish cuirass, the champions' Ebony cuirass and the mages' robes.
- 17 pieces now ship (34 files, both weights). No vanilla file is changed.

## Quicker soldiers that stay on their enemy
- Each Papyrus call on an actor waits about a frame. The army script asked each of the 31 soldiers
  several questions every tick, so a tick took seconds and the soldiers reacted late.
- WhoAreYou.dll now does that work in one call each: **ArmyStatus** (who stands, who fights, who has a
  living enemy, who is left behind), **PickFoe** (the Legion's target, by the same rules as before) and
  **SwarmOrders** (each squad's enemy, and which soldiers need an order). They only read the game and
  return lists; **no new hook**.
- A soldier is only given an order when it has no living enemy, or when its squad picks a new one and it
  is an archer or mage or not already at arm's length (4 m, picked). Nobody runs off from an enemy it is
  hitting.
- A Swarm squad without an enemy prefers one within 15 m of the squad (picked), then the weakest.
- The Legion no longer re-sends its target to every soldier each tick, only to those without a living
  enemy or when the target changes.
- The log's squad lines now name the enemy's FormID, how many squads are on it and how many enemies are
  near, so identical enemies can be told apart.

## Unchanged
- How the armies arrive (waves, their timing, their strength) is as in 0.22.0.

## Picked numbers (for Rusted-1 to confirm)
- A squad's "near" enemy: within 15 m of the squad.
- Arm's length: 4 m (a warrior closer than this to its enemy keeps it when the squad changes target).
