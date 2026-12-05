# v0.3.1 – Jyggalag covers bounty targets

Rusted-1's request: Jyggalag's 5% should also hit the targets of bounty quests.

NPCs don't carry a bounty in Skyrim. The Jarls' bounty quests (Skyrim.esm BQ01–BQ04: bandit
leader, giant, dragon, Forsworn) keep their target in alias 7, "Bounty". A perk can't look into
another quest's aliases, so:

- New faction **WAY_BountyTargetFaction** (0x90D). It has no relations, so joining it changes
  nothing else.
- `WAY_Creator.MarkBountyTargets()` puts the target of each running bounty quest into that
  faction. It runs on every location change (player alias `OnLocationChange`), on every save load,
  and when the story is confirmed.
- Jyggalag's perk: bandits **or** Forsworn **or** WAY_BountyTargetFaction, ×1.05 weapon and
  damage-spell damage.

Dawnguard and Dragonborn have no bounty quests of this kind.

## Verification
- `simulate_creator.py` passes. It now also accepts conditions that point at our own forms.
- All scripts compile, and the zip was compared file by file against its folder.
