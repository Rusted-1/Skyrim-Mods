# Stage 9 testing: recognizing DLC and other mods' content (build 0.37.0)

**PASSED with 0.37.0** (Rusted-1, 2026-12-09: "Looks like it all works!"). Stage 9 is complete.

Spec and decisions: `docs/design/stage9-compatibility-spec.md`. At every game start, WhoAreYou.dll gives the mod's own
"kind" keywords to the races and magic effects of every loaded plugin that fit (the vanilla, DLC and Creation Club
forms named in `SKSE\Plugins\WhoAreYou\Compat\WhoAreYou_Base.json`, plus what its rules recognize). The perks and
scripts now check "the vanilla form OR the kind", so DLC and mod creatures, races and spells count too.

What changes in play:
- **Fears and Conquered perks:** the DLC's and other mods' spiders, wolves, bears, Falmer and werewolves count,
  for kills *and* for the perks: werebears count as werewolves, frozen Falmer as Falmer, albino spiders as spiders.
- **Daedra summons** (summon one more, cheaper, faster casting) go by what the spell summons: Seekers, the Ash
  Guardian, Golden Saints, Dark Seducers and Lurkers count. The CC staves' draugr don't count as daedra any more.
- **Undead summons:** a mod's raising or undead-summoning spell counts even without vanilla's keyword.
- **People:** Dawnguard's Nord race, Astrid's race and other mods' versions of the ten races (and Khajiit and
  Argonian variety races) count for Attraction, Prejudice and the family tree's How?. Other custom races count as
  nobody until a compatibility file names them.
- **Small animals, Foxy, One with the snow, Falmer poison, spider venom, dragon breath, banishing, Magelight:**
  the same, for the DLC's and other mods' versions.

## A. The recognition
- [x] Install `Outputs\Who Are You 0.37.0.zip` (it adds `SKSE\Plugins\WhoAreYou\Compat\` with
      `WhoAreYou_Base.json` and a README).
- [x] Testing tools page, **DLC and other mods** > **Recognized content**: a message with the counts. In my test
      of the rules on your plugins, roughly: spiders 15, wolves 8, bears 13, Falmer 9, werewolves 21, frost
      atronachs 2, small animals 67, animals that flee 33; Nords 12, Khajiit 21; daedra summons over 200, undead
      summons about 300.
- [x] `WhoAreYou.log` has "Compat: read WhoAreYou_Base.json ..." and a "Compat: <kind> + <race or effect>" line for
      each one (for example "Compat: werewolf + DLC2WerebearBeastRace", "Compat: nord + DLC1NordRace").
- [x] Nothing says "No keyword for ..." or "could not read".

## B. Creatures (Testing tools page: add the fear first, then the DLC row)
- [x] Werewolf fear added, **Spawn a werebear**: it attacks; its hits hurt you more (the fear's 15%), and killing
      it counts toward "Werewolves killed".
- [x] Spider fear added, **Spawn 3 albino spiders**: they hurt you more, and each kill counts toward the spiders.
- [x] Falmer fear added, **Spawn a frozen Falmer**: it counts as a Falmer (hurts more, the kill counts).
- [x] Werewolves, spiders or Falmer conquered (Add 5 / Jump to): the Conquered perk also works on these.

## C. Summons
- [x] **Learn Conjure Seeker**. With the daedra fear conquered ("summon one more daedra"): two Seekers can be out
      at once, and the spell costs less.
- [x] Scamps for chores B (or an old save that had it): Conjure Seeker and Conjure Flame Atronach cast faster; the
      log says "Casting 10% faster with WAY_SummonDaedra".
- [x] (If you have the CC Staves) a staff's summoned draugr no longer counts as a daedra summon.

## D. People and the rest
- [x] Attraction or Prejudice for Nords: talking to or trading with someone of Dawnguard's Nord race (or a
      Nord from a race mod) gets the bonus, like a vanilla Nord.
- [x] Old save from 0.36.0: loads fine; fears, Conquered perks and casting speed keep working.
