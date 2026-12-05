# Undead Mastery powers: Summon the Legion and Summon the Swarm

Decided with Rusted-1 on 2026-12-03. Not built yet; these are Mastery perks from the "skeletons rose
from the grave" chain.

## Shared rules (both powers)
- **Duration:** 5 in-game hours (about 15 real minutes at the default timescale).
- **Use:** once per in-game day.
- **Dismiss:** using the power again while they're out dismisses them. Dismissing does **not** use
  up that day's use.
- **Waves:** the undead arrive group by group, 1–2 seconds apart, so the game isn't hit all at
  once: warriors → archers → mages → guardians / commander (Legion).

## Formation and spawn order (from the diagram, confirmed 2026-12-03)
The square to the right of the Abilities box, linked from both powers. Top = front:

```
              [ ======= Warriors (front line) ======= ]
    [ Warriors ]   [ ======= Archers ======= ]   [ Warriors ]
         [ Archers ]                       [ Archers ]
                    [ Mages ]     [ Mages ]
                     [ Commander + Guards ]
```

- **Spawning:** both armies appear in these positions, front to back, in the 1–2 second waves:
  warriors → archers → mages → commander + guards. The formation faces the way the player is
  facing.
- **The Legion marches in this formation** when it advances.
- **The Swarm only arrives in it,** then breaks up into its small hunting groups.
- **Implementation:** each slot is an offset from the player, rotated to the player's facing.
  Spawned skeletons use travel/escort packages to hold their slot while the Legion is advancing,
  and switch to their combat style when the fight starts.

## Summon the Legion: coordinated and defensive
**Who:** 8 warriors (steel plate, shield, sword), 4 archers (Elven armor, bow, dagger), 2 mages
(Adept fire / Adept frost, robes), 2 guardians (Orcish armor, shields, war axes) and the **commander** (Ebony armor, greatsword).

- **The commander** is the heart of the Legion. **Aura:** all nearby allies, summons included,
  within **20 meters** get **+25% damage** and **+25% to all damage resistances**.
- **The guardians never leave the commander's side.** They protect him and don't chase enemies.
- **Defensive style:** they block and hold formation rather than rushing in.
- **They pick big fights:** they advance **as a group** towards **large groups of enemies and
  powerful targets** (bosses, dragons, high-level enemies).
- **They rally around the commander or around you.** The player can **toggle** which.
- **If the commander falls,** the Legion turns **more defensive** and forms up **around the player**.

## Summon the Swarm: aggressive and spread out
**Who:** 16 warriors (iron armor, shield, sword), 8 archers (leather, hunting bow, iron dagger),
4 mages (novice fire / frost), 2 guardians (steel armor, shields, war axes) and **1 commander** (Orcish armor, greatsword).
- **The Swarm's commander (reworked 2026-12-03)** gives an **aura**: all nearby allies, summons
  included, within **35 meters** get **+10% movement speed** and **+10% attack speed**. His two
  guardians stay with him. Assumed: he stays near the player (his earlier role) unless Rusted-1 says
  otherwise; the 35 m radius covers a good part of the fight around the player.
- Both auras last as long as their army (5 in-game hours, once per day, using the power again
  dismisses everything). They aren't separate powers. Losing a commander ends his aura; the rest
  of the army carries on (the Legion also turns defensive, see above).
- **"Allies" means everyone on the player's side** within range: the player, followers, all
  summons (ours and others), and friendly NPCs fighting alongside the player. Example: helping the
  Imperial Legion against the Stormcloaks, the Imperial soldiers near the commander get the buff
  too. Implementation: a cloak-style aura on the commander whose effect applies to actors that
  aren't hostile to the player (and the player), so it follows whoever is on the player's side in
  that fight.

- **Aggressive style:** no holding back.
- **Infantry gangs up on single targets** in small groups.
- **Archers pick off targets from range.**
- **They spread out wide** and break into **small groups** going after **individual targets**.
  They're not one fighting force.
- **They go for the weak enemies first,** so the player can focus on the main target or boss.
- **Fights on:** a Swarm skeleton that falls has a chance to rise **once more** as a weaker
  skeleton.

## How it maps onto Skyrim (implementation notes)
- **Behavior:** combat styles (defensive for the Legion, aggressive for the Swarm) and AI packages
  through quest aliases: guardians use an escort/follow package on the commander, and the Legion
  uses follow-commander / follow-player depending on the toggle.
- **Picking targets:** Skyrim's AI can't do this by itself. A script checks the fight every couple
  of seconds and hands out targets:
  - **Legion:** the biggest enemy group, or the highest-level / most dangerous enemy.
  - **Swarm:** the weakest / lowest-health enemies, split across squads of 3–4.
- **Toggle:** probably a second small power, or an MCM/hotkey option.
- **Commander death:** an `OnDeath` event switches the Legion to defensive mode and a
  follow-player package.
- **Performance:** spacing out the waves helps the moment they appear, but 30 Swarm skeletons
  still cost the game frame time for the whole duration. If testing shows slowdowns, cap how many
  can be out at once.
- **Confirmed (2026-12-03):** both the Legion and the Swarm get **1 commander + 2 guardians**.
