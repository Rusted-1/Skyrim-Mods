# Who Are You?

**Write your character's past before your life in Skyrim begins, and live with it.**

Before you step out into Skyrim, you answer nineteen questions about who you were: what runs in your blood, who
your family was, how you were born, where you grew up, what you did as a child, the five moments that shaped you,
who you are drawn to and who you can't stand. Every answer is a real bonus or a real burden in the game. Pick each
one, or let the dice decide.

## Your past, step by step

| Step | Choices |
|---|---|
| **Bloodline** | 42: a curious creature (dragon, Daedroth, Golden Saint, werewolf, lich, troll and more), a pact with one of the nine Divines, or a pact with one of the seventeen Daedric Princes |
| **Family tree** | Eight picks from the ten races, from your ancestors down to your parents. The closer the generation, the bigger the race's bonus |
| **Birth** | 5, from a loving home to being born in a library |
| **Homeland** | 9 provinces, from Skyrim to Black Marsh |
| **Youth** | 8, from market guard in training to student of the Dwemer |
| **Five defining moments** | Three Good (35 to choose from) and two Bad (13 fears, 13 injuries and 2 losses) |
| **Attraction and prejudice** | Who you are drawn to, and which race you resent, with an effect on how you deal with them |

## Fears you can overcome

A fear weakens you against what you fear: you deal less damage, take more, and sometimes worse. Fight through it:
kill enough of what you fear and you **overcome** it, and the penalty goes. Keep going and you **conquer** it, and
it becomes a strength: fleeing bandits, Falmer who lose track of you, spiders you crush underfoot, vampires that
burst into sunlight, friendly wolves and bears, and more. There are thirteen, including the Thalmor.

## Good moments that grow

Each Good moment starts as a small bonus and becomes a chain. Reach its goal (spells cast, ingredients gathered,
undead destroyed, weapons forged...) and you choose one of two perks; go further for its Mastery. Some end in powers:
raise a Bone Ship, summon the Legion or the Swarm, open a Breach of Oblivion, call your own Dwemer defenders.

## Injuries and losses

Some moments leave a mark that doesn't heal: you can't swim, the sun burns, raw meat makes you sick, magic sometimes
sets you alight, a shout might bring mudcrabs. Your story is yours, bad parts included.

## The family tree's shapes

How your tree is built matters too: a pure bloodline, two lines that each kept to themselves, a 50-50 family, one
parent who stands out, or a tree with no two alike. Each shape adds to your race bonuses, and you're told when you
have one.

## In the game

- **The MCM** (Mod Configuration Menu) shows your whole story, every active bonus, your fears' kill counts, your Good
  moments' goals and perk choices, and a few settings (Namira's feed key, the Breach of Oblivion's gate, pop-ups).
- **Reset my story** (MCM > Your Story > The creator) removes everything your past gave you and lets you write it
  again.
- With **Alternate Perspective**, a pedestal in its start room opens the creator before you choose where your life
  begins. Without it, a journal titled "Who Are You?" appears in your pack once you can move; reading it opens the
  creator.

## Requirements

- Skyrim Special Edition or Anniversary Edition. Tested on 1.6.1170. The SKSE plugin is also built for 1.5.97, but
  hasn't been tested there. Not for VR.
- [SKSE64](https://skse.silverlock.org/)
- Address Library for SKSE Plugins
- SkyUI
- UIExtensions
- JContainers SE

## Installing

Install with a mod manager that runs FOMOD installers (Vortex, Mod Organizer 2). The installer asks about:

1. **Alternate Perspective**: the start-room pedestal, and a fix for Alternate Perspective Reborn's room. These can
   only be ticked if those mods are installed.
2. **Active Effects**: show your bonuses under Magic > Active Effects, or keep that list clean (they always show in
   the MCM).
3. **Breach of Oblivion**: which gate the power opens. Automatic picks the best one you have (The Cause, See Through
   Portals and Oblivion Gates, s6o6t Lore - Oblivion Gates, Oblivion Gates Remade), or a ball of conjuration light.
4. **Testing tools**: leave these out for a normal game.

It's made for a **new game**. Removing it in the middle of a playthrough isn't supported (it adds scripts).

## Compatibility

- **Perk and leveling overhauls** (Ordinator, Vokrii, Adamant and the like): your bonuses are your own abilities
  and perk effects, and don't change any vanilla perk, skill tree or leveled list.
- **Other mods' creatures and races**: at every start the mod looks through DLC and other mods for spiders,
  wolves, bears, Falmer, werewolves, the playable races, frost atronachs and summons, so your fears and bonuses
  recognize them too (vampires, daedra and undead are found by the game's own keywords). You can add your own in
  `SKSE\Plugins\WhoAreYou\Compat` (see the README there).
- **Start mods**: Alternate Perspective has its own patch. With any other start, the journal arrives once you can
  move.

## Credits

- `WhoAreYou.dll` is built with CommonLibSSE-NG and is free software under the GNU GPL v3 (the license and a link
  to its source are installed next to it).
- The Skeleton summons' armor uses Bethesda's own meshes, edited.
- Source code: [github.com/Rusted-1/Skyrim-Mods](https://github.com/Rusted-1/Skyrim-Mods).
