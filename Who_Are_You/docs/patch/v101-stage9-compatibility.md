# v0.37.0 – Stage 9: recognizing DLC and other mods' content

- WhoAreYou.dll (new `Plugin/src/compat.cpp`) gives 25 of the mod's own "kind" keywords at every game start to
  the races and magic effects of every loaded plugin that fit, from `SKSE/Plugins/WhoAreYou/Compat/*.json`
  (`WhoAreYou_Base.json` from the build, plus any file a patch or player adds; README.txt explains the format).
- Rules: creatures by skeleton and name; people's races by the vanilla race's editor ID (and Khajiit/Argonian);
  summons by the summoned creature's race, raising the dead as undead; banishing and aimed light by archetype;
  Falmer poison, spider venom and dragon breath by the creatures that carry them (unshared effects only).
- Perks check "vanilla form OR kind"; daedra summons by the kind only (Seekers, Golden Saints, Lurkers count;
  the CC staves' draugr don't).
- Scripts: fear kills and One with the snow by kind (`KindRaces` / `KindKeywords`), the haunted house's daedra
  summons, persuasion and How? (`PeopleRace`), Foxy, banishing. `CastKeyword(Name)` renamed `CastKeywords` /
  `CastKeywordNames` (4th = WAY_SummonDaedra) so old saves follow.
- Testing page: "Recognized content", spawn a werebear / 3 albino spiders / a frozen Falmer, learn Conjure Seeker.
- Stage 8 passed (Rusted-1: "The thalmor fear works.").
