# v0.21.0 – Summon the Legion (Stage 4 step 4, build 4e-1)

Kinship with the dead A Mastery is whole now: it gives the **Summon the Legion** power. Summon the
Swarm (B Mastery) comes in build 4e-2.

## Summon the Legion
- Seventeen armored skeletons fight for you for 5 in-game hours: 8 warriors (steel plate, steel shield,
  steel sword), 4 archers (Elven armor, bow and dagger), 2 battle mages (Adept robes; one casts Fireball,
  one Ice Storm), and a commander (Ebony armor, Ebony greatsword) with 2 guardians (Orcish armor, shields
  and war axes).
- They arrive in four waves (warriors, archers, mages, then the commander and his guardians) and stand
  in formation, facing your way. Out of a fight they march in it around you; soldiers left behind (a
  door, or more than 50 m away) catch up.
- In a fight they go after one target together; the guardians stay by the commander.
- **The commander's aura:** within 20 m of him, you and everyone on your side deal 25% more damage and
  take 25% less.
- **If the commander falls,** the aura ends and the Legion forms a ring around you.
- Once a day. Using it again while the Legion is out sends it back, without using up the day.

## Rally the Legion (Rusted-1, 2026-12-07: "Small extra power")
- A small power you have while the Legion is out (and its commander stands). Each use switches between
  **following the commander into the fight** (strong enemies first: a boss, a dragon, or anyone at
  least your level; otherwise the biggest group, up to 40 m away) and **holding around you** (only the
  nearest enemies within 20 m of you).

## Fitted armor (Rusted-1, 2026-12-07: "Fitted armor copies")
- Vanilla armor doesn't fit skeletons, so the mod has its own copies of each piece made for them
  (SkeletonRace). They can't be picked up, and no vanilla armor is changed.

## How it runs
- A new script, `WAY_Army`, sits on the mod's main quest with its own timer, so it keeps working
  through doors and cell changes. It brings the waves, keeps the formation, picks targets every 2 s,
  and sends the Legion back.
- The aura is a perk with relative numbers (×1.25 damage dealt, ×0.75 damage taken), put on allies by
  a cloak on the commander, so it stacks with perk overhauls.

## Picked (for Rusted-1 to confirm)
- The name **Kinship Mastery: The Legion**.
- The soldiers are your level; combat styles are vanilla's draugr ones (defensive warriors, tank
  guardians, missile archers, magic mages, boss commander).
- Mages: left-handed Fireball and Ice Storm (as vanilla's skeleton mages), 300 more Magicka, and an
  Elven dagger to fall back on.
- "+25% to all damage resistances" read as 25% less damage from weapons and from fire, frost and shock
  spells.
- Rally starts on the commander. Distances: targets up to 40 m (with the commander) / 20 m (around
  you) / 12 m (commander fallen); enemies within 6 m count as one group; 2 m between soldiers; a ring
  of 3 m when the commander falls; catching up past 50 m.
- Timings: waves 1.5 s apart (the design said 1–2 s), targets every 2 s.

## Testing page
- "Summon or send back the Legion" (free of the daily limit) and "The Legion's commander falls".

## Checker
- The power and Rally run UsePower 11 / 12; using the power again sends the Legion back before
  DailyReady; WAY_ChainAuras gives the power with Kinship A Mastery and sends the Legion back without it.
- WAY_Army is on the creator quest with all 17 soldiers in wave order, the numbers above, and its own
  timer; it spawns with the flash and summon boosts, keeps formation, picks targets (guardians stay),
  handles the commander falling, catches up stragglers, and banishes everyone at the end.
- Every soldier is a skeleton at your level with its name, combat style, gear, spells and Magicka; every
  armor piece is a non-playable copy whose one armature is made for SkeletonRace.
- The aura: an ability with a 20 m cloak → a hidden effect applying the aura perk only to those not
  hostile to you → ×1.25 / ×0.75.

DLL 0.21.0 (version only). Testing: `Docs/Stage4_Testing.md`.
