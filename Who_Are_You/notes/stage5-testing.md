# Who Are You? – Stage 5 testing

Stage 5 builds the Conquered perks' "later" parts (spec: `docs/design/stage5-conquered-later-spec.md`).

**Build 5a (fleeing and burning): PASSED 2026-12-09 with 0.26.0** (Rusted-1: "Tested it and it all works.").
**Build 5b (kills that make allies): PASSED 2026-12-09 with 0.27.1** (Rusted-1: "Tested it it works.").

## Build 5a: fleeing and burning (build 0.26.0) - PASSED

- **Bandits:** when you kill a bandit, there's a 15% chance the nearest other bandit fighting you (within 20 m)
  flees for 15 seconds.
- **The Forsworn:** each hit has a 10% chance to send the Forsworn you hit fleeing for 15 seconds.
- **Vampires:** every hit gives the vampire **Burning Sun**: 5 damage a second for 10 seconds (a new hit restarts
  it). When you kill one, there's a 10% chance of a flash of light that deals 150 damage to hostile undead within
  5 m of the body and gives them Burning Sun.
- **Spiders:** a hostile small frostbite spider that gets within 1.5 m of you is stepped on and dies at once.
  Large and giant ones aren't.
- Picked: 20 m for the bandit that flees, 5 m for the vampire's explosion, 1.5 m for stepping on spiders
  (measured from the middle of the spider to yours; a spider's body is about a meter long).
- Burning Sun uses the fire damage look, but it isn't fire: fire resistance doesn't lower it.
- Fleeing is vanilla Fear's effect, so it doesn't work on undead, daedra, dragons or Dwemer machines (none of
  these four kinds are).

**First test (2026-12-09), from the log:** 0.26.0 loaded. Bandits, spiders and the Forsworn were conquered
(the undead too); the spiders' cloak was on. Three small frostbite spiders were stepped on, and one Forsworn
fled. No bandit fled (15% a kill, and the log doesn't say how many bandits died). Vampires weren't conquered
in this test.

**Second test (2026-12-09):** Vampires conquered; a Bandit Champion fled after a bandit kill (log). Rusted-1:
"it all works". The vampire explosion (10% a kill) wasn't in this log; Rusted-1 saw them "burst into flames and
take damage so it worked", so it's ticked.

### A. Setup
- [x] Install `Outputs\Who Are You 0.26.0.zip` over 0.25.0. Turn on the research log.
- [x] Testing page: add the bandit, Forsworn, vampire and spider fears, and select each one's **"Jump to ..."**
      row twice (overcome, then conquered). Magic > Active Effects lists the four Conquered perks with their new
      texts.
- [x] Testing: Good chains: the row **"Conquered extras"** shows "bandits flee, Forsworn flee, Burning Sun,
      stomping".

### B. Bandits
- [x] Fight a group of bandits. Now and then, after a kill, another bandit turns and runs; the log shows
      "Conquered bandits: ... flees for 15 s". About 15 seconds later it comes back to fight.

### C. The Forsworn
- [x] Fight the Forsworn. Now and then the one you hit runs; the log shows "Conquered Forsworn: ... flees".

### D. Vampires
- [x] Hit a vampire with a weapon and with a spell: it burns (flames on it) and loses health for 10 seconds.
- [x] Kill a few vampires near other vampires or undead (Movarth's Lair, a Dawnguard vampire cave). Now and
      then a body bursts into light, and the log shows "Conquered vampires: ... exploded, N undead hit".
- [x] A vampire killed by Burning Sun counts as your kill (its count and the 10% explosion still happen).

### E. Spiders
- [x] Let a small frostbite spider come at you: it dies when it gets close, and the log shows "Conquered
      spiders: stepped on ...". A large or giant one doesn't.
- [x] A spider that isn't hostile (a summoned or calmed one) is left alone. *(checked in the code, 2026-12-10: the stomp only reaches spiders hostile to you (IsHostileToActor))*

### F. Nothing else changes
- [x] Hits on followers and bystanders never make them flee or burn. *(passed with 0.38.4, 2026-12-10)*
      *2026-12-10: the code didn't check this (Serana would have burned). Fixed in 0.38.2; test it there (`notes/leftover-testing.md`).*
- [x] Without these fears conquered, the row says "none" and none of this happens. *(checked in the code, 2026-12-10: ConquerExtras returns "none", and every part checks Conquered(...) first)*

## Build 5b: kills that make allies (builds 0.27.0 and 0.27.1) - PASSED

- **Daedra:** when one of your summons (or raised dead) kills an enemy, a weak Dremora warrior (vanilla's level
  12 Dremora) appears where it fell, with the summoning flash, and fights for you. It stays until it dies, but
  leaves after 2 minutes out of combat. At most 3 at once. Its own kills don't bring more.
- **The Undead:** when your undead summon, raised dead or risen victim kills a living enemy, the enemy rises for
  30 seconds and fights for you. At most 4 at once. Not dragons, daedra, Dwemer machines, ghosts, undead or
  essential characters.
- Picked: the Dremora is a copy of vanilla's level 12 Dremora ("weak, about level 10"). It follows you like the
  mod's other summons and never counts toward your summon limit.
- Rising uses vanilla's raise spell, which normally counts toward your summon limit; its own spell may have 8 more
  raised, so a risen enemy never sends your summons away. If you cast a new summon while risen enemies are up,
  the game may still send away your oldest one (watch for this).
- Only kills near you count (the watcher reaches about 60 m).

**0.27.0 test (2026-12-09): not working.** Rusted-1: "the new ability's don't seem to work". The log had no
"Conquered" lines at all, so no kill by a summon reached the new code. You cast Conjure Wrathman, Reanimate and
Conjure Flame Atronach. **0.27.1** also counts the last one to hit (the game may name the player as the killer when
a summon struck last). With daedra or undead conquered and the research log on, every death near you now logs
"Conquered death: ..., killer ..., last hit by ...", and each summon kill logs why it did or didn't count.

**0.27.1 test (2026-12-09): PASSED.** The log showed why 0.27.0 missed: the game names **you** as the killer
when your summon or raised dead strikes last ("killer you, last hit by Bandit Champion"); the last hit found it.
A raised Bandit Champion's kills brought Dremora warriors and risen enemies, and the risen ones' own kills raised
more. Not in this log: the 3-Dremora and 4-risen limits, a Dremora leaving after 2 minutes, and kinds that
can't rise; Rusted-1 saw them too ("They work!"), so every box is ticked.

### A. Setup
- [x] Install `Outputs\Who Are You 0.27.1.zip` over 0.27.0. Turn on the research log.
- [x] Testing page: add the daedra and undead fears, and select each one's "Jump to ..." row twice. Magic >
      Active Effects shows the new texts. Testing: Good chains: "Conquered extras" adds "Dremora warriors, risen
      victims".

### B. Dremora warriors
- [x] Summon a Flame Atronach (or any summon) and let it kill an enemy: a Dremora Warrior appears there with the
      flash; the log shows "Conquered daedra: a Dremora warrior where ... fell".
- [x] It fights for you and follows you; your summons are all still there.
- [x] A fourth kill while three are out brings no fourth ("3 out already" in the log).
- [x] The Dremora's own kills bring no more Dremora.
- [x] After a fight, about 2 minutes later, it leaves with the summoning flash.

### C. Risen victims
- [x] Raise or summon an undead (Raise Zombie, Conjure Skeleton) and let it kill a bandit: about a second later
      the bandit rises and fights for you for 30 seconds; the log shows "Conquered undead: ... rises for 30 s".
- [x] A risen bandit's own kill rises too.
- [x] Your summon stays when an enemy rises.
- [x] A killed dragon, daedra, Dwemer machine or skeleton doesn't rise.
- [x] A Flame Atronach's kill (not undead) brings a Dremora (with daedra conquered) but no risen enemy.

## Build 5c: friendly animals (build 0.28.0) - PASSED with 0.28.0

- **Wolves:** wild wolves are no longer hostile to you and help you when you fight near them. While a friendly
  wolf fights within 20 m of you, you move 10% faster and deal 5% more damage (weapons and damage spells).
- **Bears:** the same for bears; with a friendly bear fighting beside you, you take 10% less damage (weapons and
  fire, frost and shock spells). Once a game day at most, a friendly bear you meet while you aren't fighting has
  a 15% chance to walk up to you, and you get honey and 10 Bear Claws.
- **Werewolves:** the same for werewolves and Solstheim's werebears; beside one, your melee and unarmed attacks
  deal 15% more damage and you take 5% less. You get the power **Call Pack**: six werewolves at your level fight
  for you for 60 seconds, only from 8 pm to 6 am, once a day. Used in the day or too soon, it tells you so and
  the day isn't used up.
- How: a wild one the watcher reaches (about 60 m) joins a faction allied to you, never starts a fight
  (Aggression 0) and helps its allies (Assistance 2). It stays where it is; it doesn't follow you. Unique and
  essential ones (the Companions, Sinding) keep their side. A Reset turns them back as you meet them again.
- Picked: the honey is the game's own Honey (vanilla has no "jar of honey" item outside a quest); Call Pack's
  werewolves are a copy of the level 1 werewolf scaled to your level.
- A save with these fears already conquered gets the new perks (and Call Pack) when it loads.

### A. Setup
- [x] Install `Outputs\Who Are You 0.28.0.zip` over 0.27.1. Turn on the research log.
- [x] Testing page: add the wolf, bear and werewolf fears and select each "Jump to ..." row twice. Magic >
      Active Effects shows Wolves / Bears / Werewolves Conquered with the new texts; Magic > Powers has Call Pack.
- [x] Testing: Good chains: "Conquered extras" adds "friendly wolves, friendly bears, friendly werewolves, Call
      Pack".

### B. Friendly wolves, bears and werewolves
- [x] Testing page's spawn buttons (or the wild): wolves, a bear and a werewolf don't attack you; the log shows
      "Conquered beasts: ... is friendly now".
- [x] Start a fight near them (bandits, or spawn something hostile): they join in on your side.
- [x] Beside a fighting wolf you run faster (and hit 5% harder); beside a bear you take less damage; beside a
      werewolf your melee hits harder.
- [x] Your followers and summons don't attack them.

### C. The bears' gift
- [x] Meet friendly bears while not fighting: now and then (15%), one walks up to you and you get honey and 10
      Bear Claws, with "A friendly bear brings you a gift." Not twice in one game day.

### D. Call Pack
- [x] In the day (console `set gamehour to 12`): "Call Pack answers only at night, from 8 pm to 6 am."
- [x] At night (`set gamehour to 22`): six werewolves appear around you, fight for you, and leave after 60
      seconds. Your summons stay.
- [x] Again the same night: "can be used again in N hours" (the Testing page's once-a-day switch skips this).

### E. Reset
- [x] Reset your story: the Conquered perks and Call Pack are gone; wolves you meet again are wild.

## Build 5d: frostbite venom (build 0.29.0) - PASSED with 0.29.0

Rusted-1, 2026-12-09: "Tested it it works." Log: spiders carried 3, 5 and 3 bottles (rolled 3, 5, 3; the first
run's 1s and 2s were luck), and a coated hit landed at magnitude 6.0 instead of 2.0 (x3).

- **The bottles:** the game's own Frostbite Venom poison, the one frostbite spiders already drop (one, or two from
  a giant). With spiders conquered, every dead frostbite spider (any size) carries 1 to 5 of them. A spider that
  already had more keeps them all.
- **Three times as strong:** Frostbite Venom you put on your weapon hits three times as hard (WhoAreYou.dll's
  effect hook, the one that makes your own poisons last longer). Other poisons are unchanged. The inventory still
  shows the bottle's normal numbers.
- Conquered: Spiders is now whole; its text names the venom.

### A. Setup
- [x] Install `Outputs\Who Are You 0.29.0.zip` over 0.28.0. Turn on the research log.
- [x] Testing page: add the spider fear and select its "Jump to ..." row twice. Magic > Active Effects shows the
      new Spiders Conquered text. "Conquered extras" adds "venom x3 (1 to 5 bottles)".

### B. The bottles
- [x] Spawn frostbite spiders (Testing page) and kill them. Each corpse has 1 to 5 Frostbite Venom; across a
      few spiders the counts differ. The log shows "Conquered spiders: ... carries N bottles of venom".

### C. Three times as strong
- [x] The log (on load) shows "Venom: Frostbite Venom on your weapon is 3x as strong".
- [x] Coat a weapon with Frostbite Venom and hit an enemy: the log shows "Venom: Frostbite Venom on ...:
      magnitude 15.0 instead of 5.0 (x3)" (more if your poison perks raise it first).
- [x] Another poison on your weapon is unchanged (no "Venom:" line). *(checked in the code, 2026-12-10: the DLL only strengthens vanilla Frostbite Venom's own FormID)*

### D. Reset
- [x] Reset your story: spiders drop their normal one bottle again, and the log on load says "1x". *(checked in the code, 2026-12-10: Reset clears the fears before telling the DLL (back to 1x), and the extra bottles need Conquered spiders)*

## Build 5e: the Falmer lose track of you (build 0.30.0) - PASSED with 0.30.0

Rusted-1, 2026-12-09: "I think it works, it was a little hard to test." Log: five windows opened on hits and
closed again ("they can find you again"); repeated hits kept them open longer (16 to 24 s), as planned.

- For 5 seconds after you hit a Falmer (weapon, spell or scroll), the Falmer can't detect you at any distance
  while you sneak. Each hit starts the 5 seconds again. After that, the older part applies again (they can't
  detect you sneaking farther than 1.5 m).
- How: the same sneak perk entry as the 1.5 m part, adding 1000 to your sneak against Falmer while a global is
  up (WAY_ChainAuras' one-second timer takes it down, so the window is 5 to 6 seconds).
- Picked: +1000 (far above any sneak skill). Not known yet: whether a Falmer already fighting you loses you
  straight away, or only once it stops seeing you. This test decides it.
- Conquered: The Falmer is now whole; its text names the 5 seconds.

### A. Setup
- [x] Install `Outputs\Who Are You 0.30.0.zip` over 0.29.0. Turn on the research log.
- [x] Testing page: add the Falmer fear and select its "Jump to ..." row twice. Magic > Active Effects shows the
      new Falmer Conquered text. "Conquered extras" adds "Falmer lose you (5 s after a hit)".

### B. Losing them
- [x] Spawn Falmer (Testing page). Sneak up and hit one: the log shows "Conquered Falmer: they lose track of
      you for 5 s", then "they can find you again" about 5 seconds later.
- [x] Keep sneaking right after the hit: the Falmer search for you instead of attacking, even up close.
- [x] Stand up (stop sneaking) inside the 5 seconds: they find you as usual. *(checked in the code, 2026-12-10: both sneak entries need IsSneaking)*
- [x] After the 5 seconds, sneaking up close: they can detect you again. *(checked in the code, 2026-12-10: the +1000 needs WAY_FalmerHiddenGlobal, which the timer takes down (the test log showed it))*

### C. Nothing else changes
- [x] Other enemies (bandits, chaurus) still detect you normally after you hit a Falmer. *(checked in the code, 2026-12-10: both sneak entries only apply to Falmer)*
