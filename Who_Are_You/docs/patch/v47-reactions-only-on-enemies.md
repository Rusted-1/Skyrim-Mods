# v0.15.1 – Chain perks no longer turn people hostile

Rusted-1 (2026-12-07): "I think this mod is causing some factions or groups to become randomly hostile to
the player."

**Cause (from the code; not yet seen in a log):** WAY_GoodChains.PlayerHit reacted to *every* hit the
player made, on anyone. That includes friendly fire on followers and summons, Illusion spells like
Courage, Rally, Calm and Harmony on guards and townspeople, and shouts like Kyne's Peace or Animal
Allegiance. Each reaction is a hostile spell cast by the player: the ice cream prank's 15% stun, the
dragon tongue's shout stun, Struck by lightning's stun and drain, One with the snow's chill, Fire and
flame's Pure Burn, and the Fighters' throws and whittling. A paralysis or burn on a guard counts as an
assault, so the guard and their whole group turned on the player. Bending the world's thorns likewise
hit anyone who struck the player, including a summon's or guard's stray hit.

**Fix:**
- PlayerHit returns before any reaction unless the (living) target is already hostile to the player.
  The ice cream prank's Courage for followers still works.
- Thorns only for attackers hostile to the player.
- IsOwnSpell also covers Courage and Dread, so they never set off more reactions.
- Checker: every reaction in PlayerHit comes after the hostility check; Thorns checks it; IsOwnSpell
  covers Courage and Dread.

Not changed: the auras (their effects already require IsHostileToActor, like vanilla Flame Cloak),
Blast / knockdown / Pure Burn jumps and poison spreading (they already pick only hostile actors),
the mod's two marker factions (no relations), and the Dwemer automaton ally bonus.

Testing: `notes/stage4-testing.md`.
