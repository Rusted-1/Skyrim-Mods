# v0.22.0 – Summon the Swarm (Stage 4 step 4, build 4e-2)

Kinship with the dead B Mastery is whole now: it gives the **Summon the Swarm** power. Both Kinship
Masteries are done.

## Summon the Swarm
- Thirty-one skeletons fight for you for 5 in-game hours: 16 warriors (iron armor, iron shield, iron
  sword), 8 archers (leather armor, hunting bow, iron dagger), 4 mages (Novice robes; two cast Firebolt,
  two Ice Spike), and a commander (Orcish armor, Orcish greatsword) with 2 guardians (steel armor,
  shields and war axes).
- They arrive in five waves of at most 8, in the formation, then follow you loosely, each kind at its
  own distance (the 0.21.2 follow packages).
- **Hunting in squads:** in a fight they split into 7 squads of 4. Each squad goes after its own enemy,
  the weakest (lowest Health) first, spread over the enemies before two squads share one. Bosses and
  dragons are left to you while anything else stands. An enemy within 25 m of you is hunted at once.
- **The commander** stays near you and fights enemies within 15 m of you; his guardians stay with him.
- **His aura:** within 35 m of him, you and everyone on your side move and attack 10% faster.
- **Rising again:** a fallen soldier (not the commander) has a 30% chance to rise once more, with half
  his Health.
- **If the commander falls,** the aura ends and his guardians join the fight.
- Once a day. Using it again while the Swarm is out sends it back, without using up the day.

## How it runs
- The same `WAY_Army` script runs both armies (a story has one Kinship Mastery, so one army is out at a
  time). A Legion that is out in a 0.21.x save keeps going.
- Movement speed: a cloak on the commander (SpeedMult +10 on top of 100, so it's relative, plus the
  hidden carry-weight change that makes a speed change apply at once).
- Attack speed: no new DLL hook. The 0.16.0 attack-speed hook gets one more factor: ×1.10 for you and
  anyone not hostile to you within 35 m of the living commander, on top of whatever the game and other
  mods worked out. The script sends it every 2 s, so it comes back after a load.
- Armor: 6 more vanilla meshes with the skeleton's foot-bone name (iron, leather and steel cuirasses and
  boots); the iron helmet and shield are vanilla's own skeleton pieces; the leather and steel helmets use
  the human armature (vanilla lists the Khajiit or Argonian one first).

## Also
- Summon the Legion's description no longer says they march in formation (they follow you since
  0.21.2): "They arrive in waves and fight as one, going after big groups and strong enemies first."
- The Testing page's "The Legion's commander falls" is now "The commander falls (Legion or Swarm)", and
  its help no longer mentions the ring.

## Picked (for Rusted-1 to confirm)
- The name **Kinship Mastery: The Swarm**.
- Squads of 4: four of warriors, two of archers, one of mages.
- Health 60% / 50% / 50% / 100% / 150% of your base Health (warrior, archer, mage, guardian,
  commander); skills your level + 15 (30 to 100). Weaker one by one than the Legion, nearly twice as many.
- Firebolt and Ice Spike for the mages (Flames and Frostbite only reach a few meters), 150 more Magicka.
- Distances: squads hunt up to 40 m from you; the commander fights within 15 m of you; catching up past
  60 m. Follow distances (game units): commander and guardians 150–350, warriors 300–700, mages
  450–800, archers 500–900.
- Rising: 30% (the design said "a chance"), with half the Health; everyone but the commander.
- Combat styles: vanilla's draugr ones (offensive warriors, missile archers, magic mages, tank guardians,
  boss commander).

## Testing page
- "Summon or send back the Swarm", "The commander falls (Legion or Swarm)", "Six Swarm warriors fall".

## Checker
- Power 13 summons or sends back the Swarm like the Legion's; WAY_ChainAuras gives it with Kinship B
  Mastery and sends only that army back without it.
- Both armies: soldiers in wave order with roles and slots, their numbers, each soldier's name, style,
  gear, spells, Magicka, aggression and follow package; every armor piece fitted (human armature, fixed
  foot-bone mesh, vanilla form version); the Swarm's 7 squads of 4 and waves of at most 8.
- WAY_Army: the shared engine, Hunt / Weakest / Rise / Haste for the Swarm, the Legion's own targeting.
- The Swarm aura: a 35 m cloak with SpeedMult +10 and the carry nudge, only for those not hostile to
  you; the DLL's SetArmyHaste in the attack-speed hook.

DLL 0.22.0 (the Swarm commander's attack-speed aura). Testing: `Docs/Stage4_Testing.md`.
