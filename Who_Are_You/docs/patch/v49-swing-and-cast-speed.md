# v0.16.0 – Good chains build 3: swing, draw and casting speed

Rusted-1 (2026-12-07) approved the DLL hook for attack speed, with Cut Fingers and Quick Hands moved into
it, and asked for a weak-undead spawner on the Testing page.

## Attack speed (WhoAreYou.dll)
- **How:** the game keeps each hand's attack speed in the animation's weapon-speed channels
  (`ActorWeaponSpeedChannel`, `ActorLeftWeaponSpeedChannel`). The DLL hooks the function that refreshes
  them, lets the game (and Ordinator, Blade and Blunt, Elden Rim) work the value out first, then
  multiplies it. The channels are matched to their actor when the game creates them
  (`CreateAnimationChannels` on `Character` and `PlayerCharacter`), so their layout is never guessed.
  Values outside 0.01–20 are left alone.
- **Kinds** (`WAY_Native.SetAttackSpeed`): all, melee, bow, unarmed, spell_hand (a one-handed weapon with
  a spell in the other hand), vs_undead / vs_vampire (while a hostile one is within 5 m;
  `WAY_ChainAuras` reports it every second through `SetFoeNear`).
- **Enemies:** hostile undead within a distance attack slower (`SetUndeadAttackSlow`, two distances).
- **Log:** "Attack speed: found the player's weapon-speed channels", then "Attack speed (right hand):
  x1.25 (the game's value 1.00)" whenever the player's factor changes.

## Casting speed (the casting hook)
- By spell keyword (`SetKeywordCastSpeed`), again while both hands hold such a spell and the player
  isn't dual-casting, and with a one-handed weapon in the other hand (`SetWeaponHandCastSpeed`).

## The parts
- Arrow A: bows draw 25% faster. **Arrow Mastery: Rapid Fire** (new): 30% faster again.
- Fighters B: a one-handed weapon with a spell in the other hand swings 10% faster, the spell charges
  15% faster.
- Struck by lightning B: shock casts 5% faster; with a shock spell in each hand, 10% cheaper again.
  Mastery: 20% faster.
- Throwing hands: A 15%, A Mastery 30% again, B 5% faster fists.
- Rage against the dead: A attacks 5% faster near undead; A Mastery 10% faster again and moves 10%
  faster; B: undead within 5 m attack 5% slower; B Mastery: within 3 m, 15% slower.
- One with the snow A Mastery: frost 20% faster.
- A vampire friend A Mastery: near a hostile vampire, move and attack 10% faster
  (`WAY_VampireNearGlobal`).
- **Flame: Quick Fire** (new, Fire and flame A): fire 10% faster; with a fire spell in each hand, move
  10% faster and pay 10% less. A Mastery: 30% faster; with a fire spell in each hand, cast one at a time,
  35% faster again and 10% stronger. B Mastery: 10% faster.
- Scamps for chores B: daedra summoning 10% faster.
- Conditions on the spell in each hand use `SpellHasKeyword` (596) with a second parameter;
  `build_plugins.ctda` now writes one.

## Moved into the hook
- **Cut Fingers:** -15% for every attack. It was a WeaponSpeedMult effect with a second one to
  correct for Quick Shot and the like.
- **Quick Hands** (A werewolf best friend, Watching the fighters): melee +10% each. It was two
  WeaponSpeedMult effects that had to check each other.
- Those three magic effects are gone.

## Testing page (Testing: Good chains)
- Speed section: the attack-speed hook On/Off (saved), "Speed now" (`GetAttackSpeedInfo`),
  "Spawn 3 weak undead", "Spawn a weak vampire".

## Checker
- Every speed bonus kind is handled, sent on load and cleared on Reset. The Papyrus, bonuses and DLL
  kind names match. SpellHasKeyword conditions name a hand and a keyword. No effect changes
  WeaponSpeedMult any more. The new globals, keywords and test NPCs are wired.

DLL 0.16.0. Testing: `notes/stage4-testing.md`.
