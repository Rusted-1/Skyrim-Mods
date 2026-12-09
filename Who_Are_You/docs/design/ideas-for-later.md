# Who Are You? – ideas for later

Rusted-1's ideas to build near the end, after the stages in the README.

## New fear: Interrogated by the Thalmor (Rusted-1, 2026-12-06)

**Built in 0.36.0 as Stage 8** (`docs/design/stage8-thalmor-fear-spec.md`, named "The Thalmor interrogation").

Not in the diagram yet. Rusted-1's boxes, as sent:

- **Fear:** "You were interrogated by the thalmor, there methods put the dragon cults to shame as they
  hurt you in ways that not even you soul will forget. Take 20% more damage from the thalmore and
  move 5% slower when fighting them"
- **Overcome:** "You have overcome the fear by Killing 15 Thalmore forsworn"
- **Conquered:** "You have killed many thalmore now, they fear you as they should. They are little more
  then wannabe rulers. You take great pleasure whenever you kill one. You deal 25% more damage to the
  Thalmore and when you kill one you gain a filled black soul gem, as you deny them the afterlife they
  wish for. This counts towards conjuration magic. Kill 30 Thalmore to unlock."

Spelling and grammar to fix when it's added:
- "thalmor" / "thalmore" / "Thalmore" → **Thalmor**
- "there methods" → "their methods"; "the dragon cults" → "the Dragon Cult"
- "not even you soul" → "not even your soul"
- "Killing 15 Thalmore forsworn" → "killing 15 Thalmor" ("forsworn" looks left over from the
  Forsworn fear)
- "little more then" → "little more than"

To ask Rusted-1 when we build it:
- "This counts towards conjuration magic": does killing a Thalmor give Conjuration experience (as
  if you had trapped a soul), or does it mean the soul gem counts as a Conjuration effect?
- Who counts as Thalmor: the Thalmor faction (soldiers, wizards, justiciars, embassy staff)?
- Like the other fears: 15 kills overcome it, 30 in all conquer it.

## After the main mod: DLC integration (Rusted-1, 2026-12-06)

Once the main mod is done, go through Dawnguard, Dragonborn and Hearthfire: their creatures, spells,
summons, items and places, and make every part of the mod (fears, injuries, Good moments' goals and
perks) recognize them.

## After the main mod: recognize other mods' summons, undead and daedra (Rusted-1, 2026-12-06)

Rusted-1's worry: mods that add more daedra and undead summons or raised dead, "and whatever else
might be added by other mods", may not be detected, because much of the mod checks Skyrim's own
spells and keywords. We need a system so added content is recognized.

Found while testing 0.11.1: Kinship with the dead missed **raised** undead (raising someone from the
dead).

Ideas to look at when we build it:
- Count summons by **what appears**, not by the spell: the watcher cloak already sees every actor the
  player commands (WAY_Native.IsPlayerSummon). Undead = ActorTypeUndead keyword, or a raised corpse
  (it carries a reanimate effect); daedra = ActorTypeDaedra. Mods that use Skyrim's summoning system
  then count without any patch.
- Spells by **school and effect type** (archetype: summon, reanimate, damage element) instead of lists
  of vanilla spells.
- Creatures by **keyword and race** (ActorTypeUndead / Daedra / Dragon, Vampire) rather than vanilla
  form lists; check what popular creature mods use.
- A small **compatibility list file** (JSON in SKSE\Plugins\WhoAreYou) that patches or users can add
  forms to, for mods that don't use the vanilla keywords.

## The mod's Dremora are silent (Rusted-1, 2026-12-08: set aside "for now")

**Resolved (Rusted-1, 2026-12-09): "The Dremora talk now, it's fine they all talk."** Nothing to build; the notes
below are kept for reference.

The Minor Gate's and the Breach of Oblivion's Dremora never say their vanilla combat lines (taunts, attack
and hit lines, death lines). Checked on 2026-12-08 (0.23.2), from the files only:
- Our copies (WAY_GateDremora1-5, WAY_BreachDremoraLord) keep vanilla's voice type, CrDremoraVoice.
- Vanilla's Dremora lines are in the quest DialogueDremora (0x10074F): combat topics (Attack, Hit, Taunt,
  Power attack, Block, Bash, Death, Bleedout, detection lines), conditioned only by the quest's
  GetIsVoiceType CrDremoraVoice. 43 of the 46 lines have no conditions of their own.
- No active plugin changes that quest, the voice type, the Dremora race's voices or the vanilla Dremora
  records' voices. USMP only keeps 7 lines from playing when the target is a creature, an animal, a ghost
  or a dwarven machine.
- What our copies do differently from vanilla: only our summon faction (vanilla: CreatureFaction and
  DremoraFaction), aggression 0 and assistance 1 (vanilla 2 and 2), our follow package, and
  SetPlayerTeammate. Nothing found in the dialogue data checks any of these.
- Not yet answered in game: do hostile vanilla Dremora (console `player.placeatme 16ff8`) and vanilla
  Conjure Dremora Lord (`player.addspell 10ddec`) talk in Rusted-1's load order? That tells whether it's our
  copies or the load order.

