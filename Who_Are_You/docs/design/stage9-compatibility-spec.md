# Stage 9: recognizing DLC and other mods' content

Rusted-1 (2026-12-09): "make sure that this mod recognizes the new content added by the DLCs and any new mods. We
need to make sure that this mod is as compatible friendly as possible." This merges the two "after the main mod"
ideas (DLC integration; other mods' summons, undead and daedra). This spec is the audit, the plan, and the
questions at the end that need Rusted-1's answers before building. *Picked* marks things I chose.

Checked against Rusted-1's own game files: Skyrim.esm, Dawnguard, Dragonborn, Hearthfire and the 83 Creation Club
plugins installed.

## What already works with DLC and mods (no change needed)
The mod already identifies most things by **keyword, faction or location type**, which DLC and well-made mods
use too:
- **Undead, daedra, dragons, vampires** (fears, Good chain kill counts, Conquered parts): by the game's keywords
  (ActorTypeUndead, ActorTypeDaedra, ActorTypeDragon, Vampire). Checked: Dawnguard's vampire lords and Soul
  Cairn skeletons, and Dragonborn's hulking draugr, dragon priests, Seekers and dragons all carry them.
- **Bandits, the Forsworn, the Thalmor**: by faction. Dragonborn's 204 Solstheim bandits and reavers are in the
  normal bandit faction.
- **Caves, dungeons, bandit camps, Dwemer ruins**: by location keyword. Dawnguard's 17 and Dragonborn's 25
  dungeons, their crypts, ruins and camps all carry them.
- **Counting summons** for the Good chains: by what appears next to you (undead or daedra), so any mod's
  summons and raised dead already count.
- **Spell schools, weapon types, healing, shouts, damage elements**: by the game's keywords and schools.

## What misses DLC and mod content today
Some checks still use **lists of vanilla races or spells**. Anything a DLC or mod adds is invisible to them:

| Check | Uses today | Missed, from Rusted-1's own game |
|---|---|---|
| Spiders (fear, Conquered, stomping) | 3 vanilla frostbite spider races | Dragonborn's albino spiders, CC giant frostbite spider, CC pet spider |
| Wolves (fear, Conquered friendliness) | WolfRace | any mod's new wolf race |
| Bears (fear, Conquered) | 3 vanilla bear races | CC spirit bears, any mod's new bear race |
| Werewolves (fear penalty, Conquered) | WerewolfBeastRace | Dragonborn's **werebears** (they count as kills, but the penalty and Conquered skip them) |
| The Falmer (fear penalty, Conquered) | FalmerRace | Dawnguard's **frozen Falmer** (same: kills count, perks skip them) |
| Falmer poison, spider venom (fears) | the vanilla poison spells | any other Falmer or spider poison |
| Dragon breath (Akatosh's Ward) | the vanilla breath spells | Dragonborn's and mods' dragon breath |
| **Summoned daedra** (summon one more, 15% cheaper, faster casting) | 3 vanilla keywords on the spell | Dragonborn's **Seekers** and **Ash Guardian**, CC **Golden Saints** and **Dark Seducers**, CC **Lurkers**: none carry them |
| **Summoned undead** (same perks) | the vanilla "summon undead" keyword | CC staves' **draugr** carry the *shock* keyword, so they'd even count as daedra |
| Small animals (Good moments) | 10 vanilla races | CC pets (fox, rabbit, skeever, goat), Solstheim mudcrabs |
| Frost atronachs (One with the snow) | AtronachFrostRace | any mod's frost atronach race |
| People's races (Attraction, Prejudice, the family's How?) | the 10 races and their vampire forms | Dawnguard's **DLC1NordRace**, **NordRaceAstrid**, any custom race mod |
| Banish Daedra, Magelight (Good chain counts) | the vanilla spells | mods' banishing and light spells |

## The plan: the mod tags things itself when the game loads
**How:** when the game finishes loading its data, `WhoAreYou.dll` (already part of the mod) gives the mod's own
keywords to every race, spell and magic effect that fits a kind, from **every** loaded plugin. The perks and
scripts then check those keywords instead of vanilla lists. No new requirement (no KID or other mod): it's the
DLL the mod already ships (*picked*).

How it decides, in order:
1. **The vanilla and DLC forms** (so nothing that works now can break).
2. **Rules that recognize new content the way the game builds it:**
   - Creatures by **skeleton**: mods almost always reuse the game's skeletons and animations. In Rusted-1's
     game, every new spider, wolf, bear and werebear race above uses its vanilla skeleton. Exceptions are
     handled: foxes share the wolf's skeleton, the CC Elytra (insects) share the spider's.
   - **Summons by what they summon:** a summoning spell counts as daedra or undead from the summoned creature's
     own keywords, not the spell's. Raising the dead counts as undead.
   - **Poisons and breath by who carries them:** the poison spells spiders and Falmer carry, the breath shouts
     dragons carry.
   - **People's races by name:** a race whose name starts with a vanilla race's (DLC1NordRace, NordRaceAstrid)
     counts as that race.
3. **A compatibility file anyone can add to:** `SKSE\Plugins\WhoAreYou\Compat\*.json`. A patch author or player
   can add (or remove) forms for any kind: `{"spiders": ["SomeMod.esp|0x801"], "not_wolves": [...]}`. The mod
   ships one for the DLC and CC exceptions.
4. **Shown in the MCM and the log** (*picked*): a "Compatibility" row on the Testing page says how many races and
   spells were recognized for each kind, and from which plugins; the research log lists each one.

## Questions for Rusted-1
1. **The approach:** the mod's own DLL tags things when the game loads (no new requirement for players). OK?
2. **Which DLC and CC creatures should join which kind?** My suggestions:
   - Spiders: albino spiders, the CC giant frostbite spider and the pet spider **yes**; the CC Elytra (insects)
     **no**.
   - Werebears count as werewolves **everywhere** (today only their kills count). **Yes.**
   - Frozen Falmer count as Falmer everywhere. **Yes.** Chaurus and chaurus hunters (the Falmer's pets): **no**.
   - Dawnguard's death hounds (undead dogs on the wolf skeleton): **not wolves** (they already count as undead).
   - Dragonborn's Lurkers (Hermaeus Mora's creatures, without the daedra keyword): **count as daedra**.
   - Small animals: CC pet foxes, rabbits, skeevers and goats, and Solstheim mudcrabs: **yes**.
   - Gargoyles, rieklings, CC goblins, bristlebacks, netch, ash hoppers: no fear covers them; **leave them**.
3. **Custom player races from mods** (a race mod's new playable race): for Attraction, Prejudice and How?, should
   they count as nobody unless the compatibility file says which race they are (my suggestion), or should the
   mod try to guess from the race's looks (often wrong)?
4. **Spells:** should *any* banishing spell count for Joining the Vigilants, and *any* light spell you throw
   (like Magelight) for Bending the world? I suggest **yes**.

## Build order (after the answers)
- 9a: the tagging in the DLL, the compatibility file, the MCM row and log.
- 9b: switch every check in the table above to the keywords; the checker proves the vanilla forms still match.
- 9c: Testing page rows to spawn a DLC creature of each kind (a werebear, an albino spider, a frozen Falmer, a
  Seeker summon), so Rusted-1 can check each one.

## Decisions (Rusted-1, 2026-12-09)
"Use your suggestions": all four as suggested (the DLL tags things; the creature list as in question 2; custom
races count as nobody unless the compatibility file says which race; any banishing spell and any light spell you
throw count).

## Built in 0.37.0 (PASSED)
Testing: `notes/stage9-testing.md` (Rusted-1, 2026-12-09: "Looks like it all works!").
- **WhoAreYou.dll** (`Plugin/src/compat.cpp`): at kDataLoaded it reads `SKSE\Plugins\WhoAreYou\Compat\*.json` (in
  name order; the format is in the folder's README.txt and at the top of compat.cpp) and gives 25 keywords of
  WhoAreYou.esp (`WAY_Kind...`, `WAY_People...`, `WAY_SummonDaedra`, ...) to the races and magic effects that fit.
  Nothing is saved; it's done again at every start. Two Papyrus functions: `CompatSummary()` (the Testing row) and
  `PeopleRace(race)` (the vanilla race a recognized people's race counts as).
- **The rules** (data in `bonuses.COMPAT`, written by the build as `WhoAreYou_Base.json`):
  - creatures: the race's skeleton is under the kind's folder **and** its editor ID or name holds the kind's word
    (skeleton alone found scorpions, Elytra, sloads, daedroths and owls on Rusted-1's 2,193 plugins); undead and
    daedra versions don't count, except Falmer vampires (frozen Falmer) and frost atronachs (daedra);
  - people: the editor ID holds the vanilla race's (DLC1NordRace, NordRaceAstrid, TKAANordRace, UBE and
    polymorph races, children's races), plus "Khajiit" / "Argonian" in the ID or name; needs ActorTypeNPC;
  - summons: by the summoned creature's race (following templates and leveled lists): daedra or undead; raising
    the dead is undead; vanilla's MagicSummon keywords only when the race can't be found;
  - banishing: the Banish archetype; thrown light: the Light archetype, aimed;
  - Falmer poison, spider venom, dragon breath: the poison (or fire/frost) effects of the spells those creatures
    carry (spell lists, shouts, attacks, perks' hit spells), only when no other spell, enchantment, potion, scroll
    or ingredient shares the effect (dragons' frost breath shares a frost slow with Frostbite: that one doesn't
    count).
- **Perks:** "the vanilla form OR the kind" everywhere (so nothing vanilla needs the DLL); daedra summons by the
  kind only (that's the draugr fix).
- **Scripts:** `WAY_PlayerAlias.Matches` counts a race of the same kind (`KindRaces` / `KindKeywords`), so the
  fear kills and One with the snow's atronachs need no other change; the haunted house's daedra summons by the
  kind; persuasion and How? use `PeopleRace`; Foxy (`FleeingAnimalKind`) and banishing (`BanishKind`) check the
  kinds. `CastKeyword(Name)` was renamed `CastKeywords` / `CastKeywordNames`: the 4th is now WAY_SummonDaedra, so
  an old save's Scamps for chores 10% moves to it.
- **Testing page:** DLC and other mods: Recognized content, spawn a werebear / 3 albino spiders / a frozen Falmer,
  learn Conjure Seeker.
- Not changed (*picked*): Conquered spiders' stomp stays on vanilla small frostbite spiders only (a kind has no
  size).
