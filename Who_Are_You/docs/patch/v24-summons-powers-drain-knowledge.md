# v0.6.0 – summons, powers and Drain Knowledge

The last four "Partly active" choices are complete, as decided in `docs/design/stage2-powers-spec.md`:

| Choice | New |
|---|---|
| Spider Daedra | Greater power **Spider Call**, once a day: two frostbite spiders for 30 seconds |
| Lich | Lesser power **Raise Bones**, any time: one skeleton for 30 seconds, one at a time |
| Talos | Each shout has a 10% chance to call a Nord ghost warrior in full iron for 30 seconds, one at a time |
| Hermaeus Mora | Spell **Drain Knowledge** (Alteration, Apprentice): a beam that costs 5 Magicka and does 2 damage per second; every 5 seconds on a living target, a random skill gets 5% of a level |

## How
- **Summons don't count toward the summon limit.** Like vanilla's Howl of the Pack, a script places
  them (`WAY_PlayerAlias.Summon`) with vanilla's summoning flash (`SummonTargetFXActivator`) instead
  of using a summon effect. Your own Conjuration summons are never sent away.
- New actors, copied from vanilla in `tools/build_plugins.py` (`summon_npc`):
  - `WAY_SummonSpider` from `EncFrostbiteSpider`
  - `WAY_SummonSkeleton` from `dunSummonedSkeleton01Melee1HShield`
  - `WAY_TalosGhost` from `EncBandit01Melee1HNordM`: level follows the player's, outfit
    `WAY_TalosGhostOutfit` (vanilla's iron set plus an iron shield), and an iron sword
  - All three are in the new `WAY_SummonFaction` (allied to the player), unaggressive but helping
    allies, follow the player with Howl's own follow package, and never respawn.
- New script `WAY_SummonedActor` on those actors: after 30 seconds, or when killed, they leave with the
  summoning flash. The ghost gets vanilla's ghost shader (`GhostFXShader`) and is see-through.
- New script `WAY_PowerEffect` on the two powers' effects calls `WAY_PlayerAlias.UsePower`.
- Talos: a new script bonus `talos_ghost`. The alias registers for SKSE's actor action 4 (a shout
  fires) only while the story has it.
- Drain Knowledge: its effect is a copy of vanilla's Absorb Health beam, changed into Health damage
  in Alteration with Apprentice as the minimum skill. Vanilla's Dwemer condition is removed so the
  damage hits anything. The new script `WAY_DrainKnowledgeEffect` gives the XP every 5 seconds, but
  only on living targets (not undead, not Dwemer machines).
- The powers and the spell are given when the story is written and removed by Reset, like the
  abilities. They're listed in the MCM's active bonuses and are never hidden by the "hide bonuses" option.
- `tools/simulate_creator.py` checks the spell types, costs and numbers, the summon actors (faction,
  no respawn, script, their own AI), the ghost's outfit and level, and the alias properties. It now
  reads int and float script properties too.

## Testing
`notes/stage2-testing.md`, "Summons, powers and Drain Knowledge testing (build 0.6.0)".
