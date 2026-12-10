Who Are You? - compatibility files
==================================

At every game start, WhoAreYou.dll reads every .json file in this folder (in name order). It uses them to
recognize the DLC's and other mods' creatures, people's races and spells: a new spider race counts for the fear of
spiders, a new summoning spell counts as a daedra or undead summon, and so on. Nothing is saved in your game and
no plugin is changed: the files are read again at every start. Testing > "Recognized content" in the MCM shows
how many forms were recognized, and Documents\My Games\Skyrim Special Edition\SKSE\WhoAreYou.log lists every one.

WhoAreYou_Base.json comes with the mod and is replaced by every update: don't edit it. To change something, add
your own file next to it, for example "MyPatch.json":

{
  "_comment": "My changes for Who Are You?",
  "spider": ["SomeMod.esp|0x000801"],
  "not_wolf": ["OtherMod.esp|0x000D62"],
  "nord": ["MyRaceMod.esp|0x000800"]
}

A form is written as "Plugin.esp|0xID": the plugin it comes from and its ID in that plugin (the last six digits
of its FormID in SSEEdit; for a light .esl plugin, the last three). A plugin that isn't loaded is skipped quietly,
so one file can name optional mods.

Keys
----
  "<kind>"          these forms are this kind (a race; or a magic effect or spell for the magic kinds)
  "not_<kind>"      these forms are never this kind, whatever any file or rule says
  "<kind>_words"    any race whose editor ID or name contains one of these words is this kind (if it also fits
                    the kind's skeletons, when the kind has any)
  "<kind>_skeletons" folders under meshes\ (like "actors/bear/"): races using a skeleton from there

Kinds
-----
  Creatures:   spider, wolf, bear, falmer, werewolf (werebears too), frost_atronach, small_animal,
               fleeing_animal (the animals Foxy calms)
  People:      nord, imperial, breton, redguard, orsimer, dunmer, bosmer, altmer, khajiit, argonian
               (for Attraction, Prejudice and the family tree's "How?"; a new playable race counts as nobody
               until a file names the race it should count as)
  Magic:       summon_daedra, summon_undead, falmer_poison, spider_venom, dragon_breath, banish, thrown_light

Summons are recognized by what they summon (the creature's race: daedra or undead), raising the dead counts as
undead, banishing and thrown light (like Magelight) by the kind of effect, and poison and dragon breath by the
creatures that carry them.
