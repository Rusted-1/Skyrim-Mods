# Who Are You? – Stage 4 step 5: the research parts (report, 2026-12-08)

Step 5 is every part that needed research before I could promise it. This is what I found for each
one: how it can be built, how sure I am, and what still has to be checked in the game. Nothing here is
built yet.

**How I checked:**
- The library WhoAreYou.dll is built on (CommonLibSSE-NG), for what the game lets a plugin do.
- Skyrim.esm's records (Magelight, the Illusion spells).
- The overhauls in your load order (Ordinator, Apothecary, Artificer, Thaumaturgy, Mysticism), for
  vanilla perk effects that already do what we need. When an overhaul uses one, it's proof the effect
  works in Skyrim SE.
- Other mods that already do something similar.

One limit: the game's own code is encrypted on disk, so I can't read how a game function works from
outside the game. Where that matters I say so, and the first build can log what we need (see "The
first build" below).

## Rusted-1's answers (2026-12-08)
- **Item weights (part 11):** "when you pick up the light item a dll or something similar can calculate
  the item, then how heavy it is, then calculate the perk, and you get it's new weight when its added
  to your inventory, that way items in the game world remain the same."
  - What this means in the game: one item can't carry a weight of its own (every copy shares its
    record), so the DLL works the new weight out each time the game adds up your pack. That is Way 2.
  - Your pack's total uses each light item's new weight; in the world, in shops and with followers,
    items keep their normal weight.
  - The inventory list's per-item column still shows the normal weight.
  - The log-only test checks first that the patch is safe. If it isn't, Way 1 is the fallback, and I'll
    say so before building it.
- **Over-encumbered (part 12):** "When you are over encumbered just make it so that the player can still
  fast travel, or if they have the running one, they can still run just slower."
  - B (and A): you can fast travel while over your limit.
  - A / A Mastery: you can run while over your limit, but slower than normal running.
  - Built on the over-encumbered check (Way 1), after the log-only test. The patched check gives back
    running; the DLL then slows you while you're really over.
  - The Stamina cost from the perk text (5x, Mastery 2x) is set aside for now. **Picked:** running over
    your limit is 30% slower (A) and 15% slower (A Mastery), flagged for Rusted-1.
- **Illusion (part 10):** "Bigger area": option (b).
- **The vampires' line (part 14):** first "Lets get back tho this one", then (same day): "How about there
  are no lines, they just walk up to you and give you something, it has to be of some value thought."
  Built in 0.24.1 (part 14 below).

## Kinds of work (easiest first)
- **Perk:** a vanilla perk effect does it. No new code in the DLL; it works with overhauls by itself.
- **Script:** Papyrus, like the chain parts so far.
- **DLL, safe kind:** the DLL listens to an event the game already sends, or replaces one entry in a
  table of functions. The mod's casting-speed, attack-speed, harvest and crafting parts already work
  this way.
- **DLL, new kind (a "detour"):** patching the start of a game function. The mod doesn't do this
  anywhere yet. It's riskier (another mod patching the same function, game updates), so I avoid it
  unless there's no other way.

## The parts

### 1. The ingredient hunter: brewing 3x (A) and 5x (A Mastery) - Perk, sure
Vanilla has a perk effect for "number of potions created". Ordinator's Double Toil and Trouble, and
Apothecary's and Artificer's potion perks, all use it, so it works. A: you get 3 potions per brew;
A Mastery: 5.

### 2. Ingredients not used (starting bonus, 50%) and "half an ingredient back" (A Mastery) - DLL safe kind, test needed
The DLL already sees every potion you make. While the alchemy menu is open it can also see each
ingredient leave your pack, then give it back on a 50% roll (A Mastery: its own chance). To check in
the game: the ingredients leave your pack before the game reports the potion (the first build logs this).
- **"Half an ingredient"** can't exist, since ingredients are whole items. *Suggestion:* a 50% chance
  for each ingredient used to come back.
- **Built in 0.24.13:** the research never showed ingredients leaving the pack as events, so the DLL notes the
  ingredient counts when the crafting menu opens (MenuOpenCloseEvent) and, a frame after each brew (ItemCrafted,
  an AlchemyItem that isn't food, at a lab whose bench type is Alchemy), compares them (up to 3 frames later
  if nothing went down yet). Each piece used rolls the keep chance; kept ones go back with AddObjectToContainer
  and a "WAY_IngredientKept" mod event shows a notification. Starting 50%; the A Mastery a second 50% roll
  (picked), 75% in all.

### 3. Potions and poisons lasting longer (starting 10%; Argonian A Mastery potions 15%, B poisons 15%) - DLL safe kind, test needed
No vanilla perk effect changes how long a potion lasts without also making it stronger. But every
spell, potion and poison effect passes through one function of the caster when it lands (the same
table the casting-speed hook uses). The DLL can lengthen the effect there, but only for:
- potions you drink that you made yourself (store-bought ones keep their time);
- your poisons on the enemies you hit.

To check in the game: that drinking a potion and a poison hit both go through that function. The
first build logs every effect's duration there.
- **Built in 0.24.13:** in AdjustActiveEffect (ActorMagicCaster slot 0x1C), after the game sets the duration:
  caster = the player, an AlchemyItem that isn't food, made in the game (form index FF), duration > 0 ->
  duration x (1 + pct). Potions 10% (the freezing Argonian) + 15% (A Mastery); poisons 10% + 15% (B). The
  research log's target: 0.24.13 reads it from the MagicTarget, but it is still empty at this point ("on ?"
  in the 0.24.13 log); the lengthening doesn't need it.
- **0.24.13 test (2026-12-08): works.** 9 brews, ingredients kept at 50% (0 to 2 of 2 back); Poison of Damage
  Stamina Regen on a Bandit Champion 35 s -> 43.8 s (+25%), also when it spread. Not in the log: the A
  Masteries (75%, potions +25%) and drinking a made potion.

### 4. Born to smith (all of it, plus its starting bonus) - Perk + DLL safe kind, test needed
These are the choices you made on 2026-12-06 (decision 5), now with how each is built:
- **"Half / a quarter of the materials"** (starting bonus, A Mastery):
  - While you have the part, the DLL halves (or quarters) the amounts in the smithing recipes, rounding
    up, so a recipe never needs 0.
  - Only you use recipes (NPCs never smith), so this is effectively "only you", and it works with any
    recipe mod, Artificer included.
  - Recipes reload with the game, so the DLL applies this on every load and undoes it if you lose the
    part.
  - This covers making and improving.
- **Refunds** (A 25% a material when smithing; starting bonus 25% when improving; A Mastery improving
  refunds everything):
  - The DLL already knows when you make something at a forge, so making refunds are sure.
  - For improving, I don't know yet if the game reports it the same way. The first build logs it.
    If it doesn't, the DLL can watch the materials leave your pack in the improving menu instead,
    like in part 2.
- **"Armor you smith weighs half / a third"** (A, A Mastery) → worn armor weighs less (decision 5).
  This uses vanilla Conditioning's perk effect; Ordinator's Born to Fight uses it too.
- **"1.5x / 3x as strong"** (B, B Mastery) → gear you make comes out already improved, Epic and
  Legendary (decision 5).
  - The DLL hears what you made, takes the plain one back and gives you one with that improvement
    level.
  - To check in the game: the names (Epic, Legendary) come out as expected.
- **"Improve 10% / 30% stronger"** (B, B Mastery): a perk, the tempering effect vanilla's Steel Smithing
  and Ordinator's smithing perks use.

### 5. The useful lockpick B: a broken lockpick has a 5% chance to open the lock - DLL safe kind, sure
The DLL sees a lockpick leave your pack while the lockpicking menu is open. It can ask that menu what
you're picking (the library has this), then unlock it and close the menu. With Ordinator's unbreakable
lockpicks nothing breaks, so this never triggers; that's fine.

### 6. The useful lockpick B Mastery: hit a locked chest with a melee weapon, 10% per swing - DLL safe kind, test needed
- **Way 1:** listen for hits on the chest. I don't know if the game reports a sword hitting a chest;
  the first build logs every hit so you can try it.
- **Way 2 (sure):** at the moment of your swing (the hit frame), check that the locked chest is under
  your crosshair and within reach.

*Suggestion:* Way 2, unless the log shows Way 1 works.
- **Built in 0.24.14** on the hit event (Way 1; the second research log showed chest hits arrive): the player
  hitting a locked container with a sword to warhammer, not a key-only lock, rolls 10%; the lock is opened next
  frame and marked changed so the save keeps it.

### 7. Arrow through the window A / A Mastery: two and five arrows per shot - built in 0.24.2 (moved ahead, Rusted-1)
**As built:** the research log showed OnPlayerBowShot misses crossbows, so the DLL watches the arrows instead:
a vtable hook on ArrowProjectile::UpdateImpl (slot 0xAB) sees each of your arrows or bolts on its first update,
and one frame later (an SKSE task) launches the extras with Projectile::Launch: same bow, ammo, draw strength
and enchantment, no poison, 3 degrees apart, gone after they hit. The count comes from the abilities you have
(looked up by ID, so older saves get it too). Crossbows count, per decision 3. The notes below are the plan.
**0.24.3:** in the 0.24.2 test the extra arrow barely flew: Projectile::Launch leaves the speed setting
(runtime speedMult) low, and the bow's own firing sets it afterwards. The extras now copy the real arrow's
speedMult, power, range, damage and velocity (turned to their side).
**0.24.4:** the 0.24.3 log showed the velocity is still zero on an arrow's first update (so copying it does
nothing), another mod launching test arrows for the player several times a second (no weapon name, damage
2.8; each set off extras), and real shots skipped because the game reuses projectile form IDs. Now the
player's animation event arrowRelease (sinks on every one of the player's graphs, added when the count is
sent after each load) arms a single shot for half a second; only an arrow from the equipped bow and ammo,
not a tracer and not one of ours (kDestroyAfterHit), can use it.
**0.24.5:** the 0.24.4 log showed arrowRelease and BowRelease (each twice: both graphs) on every shot, but no
arrow passed the checks. The projectile hook is gone: arrowRelease (once per 150 ms) queues a task that fires
the extras from the bow's firing node with the actor's aim (Unk_A0, as Projectile::LaunchArrow), power 1.0
when "BowDrawn" came since the draw began, else 0.35 (crossbows 1.0). A TESObjectLoadedEvent sink re-attaches
the listener when the player's 3D loads again.
**0.24.6:** the 0.24.5 extras flew weakly. Arrow speed = projectile speed * fArrowSpeedMult * (fArrowWeakSpeed
+ (1 - fArrowWeakSpeed) * draw) (UESP, FArrowSpeedMult), so a wrong draw guess (0.35) gives a weak arrow; the
animation events come from two graphs on different threads, and "BowDraw" also fires mid-draw. The animation
listener is gone: TESPlayerBowShotEvent (ScriptEventSourceHolder, the source of Papyrus OnPlayerBowShot) fires
the extras with its shotPower and its weapon and ammo. One log line per shot (draw and Projectile::GetSpeed).
**0.24.7:** the 0.24.6 log: LaunchData power 1.00, but rt.power after Projectile::Launch 0.35 (fArrowMinPower;
the launch seems to read the player's current draw, already let go), GetSpeed 756, damage 5.1 (= 14.7 * 0.35);
Unk_A0 aim pitch -0.88 to -1.26 rad (50 to 72 degrees up). Now rt.power is set back after the launch, the
damage scaled by draw / launched draw, any velocity already set scaled to GetSpeed(); the aim is the camera's
forward point 4096 units out (picked), seen from the bow, unless it is more than 0.5 rad off the player's
GetAimAngle/GetAimHeading (then those). The research log adds each arrow's speed a frame later.
0.24.7 test (2026-12-08): works. Four shots, one extra each, draw 1.00, GetSpeed 3780, aimed at the crosshair
(the camera aim passed the 0.5 rad check every time).
PASSED (2026-12-08). 0.24.8: bows only (Rusted-1: a crossbow firing one bolt is right), so IsCrossbow is out of
the DLL; the per-shot log line is research-log only again.
- **The trigger:** Skyrim tells scripts when the player shoots (OnPlayerBowShot). The DLL then launches
  the extra arrows with the library's own "launch an arrow" function: same bow and same arrow, so the
  damage and your perks are the game's own.
- **No ammo used:** the extra arrows never touch your inventory.
- **Can't be picked up:** each extra arrow gets the game's "destroy after hit" mark, so it vanishes
  when it hits. To check in the game: arrows stuck in bodies (the game's own "recover arrows" chance)
  don't show up as loot.
- **The spread:** a slight fan, about 3° between arrows (**a picked number**).
- **To check in the game:** that crossbows trigger it too. Decision 3 says bows include crossbows.
- Other mods do the same (Archery Techniques' multishot), so it's known to work.

### 8. Bending the world B Mastery: magic to Magicka (was: 15% chance to reflect spells) - built in 0.24.9
- **Changed by Rusted-1 (2026-12-08):** no reflecting and no 20% absorb chance. Instead: 25% less damage from
  all magic, and 80% of the damage magic does to you comes back as Magicka ("simpler").
- The 25% is the vanilla Resist Magic actor value on the ability (`resist_magic`, the same effect the Breton
  heritage uses).
- The Magicka: WhoAreYou.dll hooks ModifyActorValue (vtable slot 0x20) of ValueModifierEffect,
  DualValueModifierEffect and AbsorbEffect, the three effect kinds that damage Health. When the target is the
  player and the value is Health, it reads Health before and after the game's change and restores 80% of the
  loss as Magicka, so resistances and difficulty are already in. Counted: hostile or harmful effects of spells,
  powers, shouts, enchantments, staffs and scrolls not cast by the player (traps' spells too). Not counted:
  poisons, potions, ingredients, diseases, abilities.
- The research log adds it up and writes one line a second at most.
- **0.24.11:** the 0.24.10 test logged nothing from the ModifyActorValue hook (Flames from a Novice Fire Mage
  hit the player with the Mastery on): the game calls it directly, not through the vtable. Now Update (0x04)
  and Start (0x14) of the same three vtables are hooked, with Health read around them; Start logs each hostile
  effect that lands on the player when the research log is on.
- 0.24.11 test (2026-12-08): works. Flames from a Novice Fire Mage: 12.3 to 13.8 Health lost a second, 9.9 to
  11.0 Magicka back (80%).
- The earlier reflect notes: a bolt's own vtable could turn it back (Reflect Spell (SKSE) does that); dropped.

### 9. Bending the world A Mastery: Magelight weakens enemies within 10 m - DLL safe kind + script, sure
- Magelight (Skyrim.esm) is a bolt that sticks where it lands and glows (its own effect type, "Light";
  60 seconds).
- After you cast it, the DLL finds your newest Magelight among the game's live projectiles and gives its
  position.
- A script places an invisible marker there with an aura: enemies within 10 m deal 5% less damage and
  take 5% more, for as long as the light lasts (with your longer Magelight).

### 10. The ice cream prank B / B Mastery: Illusion 10% / 25% more range - needs your choice
- What I found: aimed Illusion spells (Fury, Calm, Fear, Courage...) already reach 10,000 units, about
  140 m. 10% more range there is something nobody would notice.
- What would be noticed is the **area** of area spells: Rout, Pacify and Rally hit within 15 feet of
  where they land; Harmony and Mayhem within 250 feet of you.
- There is no vanilla perk effect for spell area. The one for range only covers spells cast at a spot,
  such as runes and summons, not Illusion.
- **Option (a) range as written:** the DLL lengthens your Illusion bolts' reach. Safe kind, but you
  won't notice it.
- **Option (b) area:** while you have the part, the DLL makes Illusion spells' areas 10% / 25% bigger.
  It changes the spell records, so an NPC casting the same spell gets the bigger area too. Few NPCs cast
  Illusion area spells.
- *Suggestion:* (b).
- **Built in 0.24.14 as (b):** every Illusion spell effect with an area (spells only) is noted with its own area
  once, then set to area x (1 + pct); B 10%, B Mastery 25% more (35%, picked). Reset at every load.

### 11. Pockets and pouches: item weights (starting bonus, B, B Mastery) - needs your choice
You asked for the lower weights only in your own pack (2026-12-06). Two ways:
- **Way 1, sure, no detour:**
  - Items keep their real weight everywhere. The DLL adds up how much your light items would save
    ("items of 10 lb or less weigh half" saves half their weight) and raises your carry weight by
    exactly that.
  - It recounts each time something enters or leaves your pack. Being over or under your limit comes
    out the same as if the items were lighter.
  - **What you'd see:** your total shows the real weight and your limit goes up. For example, 260 / 350
    instead of 210 / 300.
  - Followers, shops and chests are untouched. Overhauls see a normal carry-weight bonus.
- **Way 2, a detour:**
  - The DLL changes the function the game uses to total your pack's weight, so the total itself shows
    the lower number.
  - The game's code can't be read from outside the game, so the first build would have to log that
    function's first bytes before I could say whether this is safe.
  - The inventory list's per-item "weight" column would still show normal weights.
- *Suggestion:* Way 1.

### 12. Pockets and pouches A / A Mastery: run and fast travel while over-encumbered - needs your choice, and maybe a detour
- What I found: the game has one check, "is this actor over-encumbered", and the walk-only rule and the
  fast-travel block most likely both use it. No vanilla perk effect touches it.
- **Way 1, a detour on that check, for you only:**
  - Being over your limit stops mattering: you can run, sprint and fast travel.
  - The Stamina cost is then the DLL draining Stamina while you run over your limit.
  - The first build would log the check's first bytes to see if it's safe.
- **Way 2, no detour:**
  - When you go over your limit, the DLL raises your carry weight by the amount you're over, so you're
    never over-encumbered.
  - It works out the Stamina cost from how far over you really are.
  - Downside: your carry weight goes up with every item you pick up past your limit, which looks odd in
    the inventory.
- **Also needs your answer, "running costs 5x as much Stamina":** in vanilla, running costs no Stamina
  at all; only sprinting does. *Suggestion:* while over your limit, normal running drains Stamina at
  the sprint rate, and sprinting drains 5x (A Mastery: 2x). At 0 Stamina you walk again.
- B's "fast travel while over-encumbered" uses the same check.

### 13. Kinship with the dead B: double undead from Novice and Apprentice spells - Script, test needed
- The vanilla Novice and Apprentice undead spells are Raise Zombie and Reanimate Corpse. *Suggestion:*
  when you raise a corpse with one of them, the nearest other corpse that spell could raise (within
  15 m) rises too.
- The script casts the same spell at it, so it's a normal raised dead with your perks. B's +2 to your
  summon limit leaves room.
- To check in the game: a script-cast reanimate works on a corpse.
- **Built in 0.24.14 in the DLL:** AdjustActiveEffect sees the player's reanimate effect (minimum skill under 50,
  a spell); a frame later the first corpse is found through the player's commanded actors, and the same spell is
  cast (CastSpellImmediate) at the nearest dead body within 15 m whose level the spell can raise.
- **Changed in 0.24.16 (Rusted-1, after 0.24.14 and 0.24.15 never raised the second body):** "spawn two weak
  skeletons who will fight for you". The DLL still spots the raise in AdjustActiveEffect (once per second at
  most) and sends WAY_UndeadRaised; WAY_PlayerAlias places two of the mod's 30 s skeletons (WAY_SummonSkeleton)
  in front of you. The 0.24.15 failure: SKSE runs tasks added from a task in the same frame, so the 180 retries
  all ran at once and never waited.

### 14. A vampire friend B Mastery: vampires give up and bring a gift - Script, built in 0.24.1
**Rusted-1's answer (2026-12-08):** no lines; they walk up to you and give you something of value.
- In a fight, a hostile vampire of the opposite sex within 30 m who falls below half Health gets one
  roll: 1 in 4 they give up (not essential ones, not leaders or bosses). **Picked:** 25%, half Health,
  30 m.
- They stop fighting at once. When your fight is over they walk up to you, you get a gift and they fade
  away. Nothing is spoken; a short notice on screen says what happens.
- The gift: 50/50 a random gem (vanilla's LItemGems) or a random piece of enchanted jewelry
  (LItemEnchJewelryAll), so it grows with your level the way loot does. **Picked.**
- The old notes on how to "say" a line are kept below for the record.
- "Persuasion 10% easier with vampires" uses the persuasion script the mod already has.
- **Open: how they "say" it.**
  - A spoken line needs a voice file for each vampire voice. We'd make them with xVASynth, if you have
    Skyrim voice models for it.
  - Without a voice file, the game skips the line almost at once, so the subtitle barely shows.
  - *Suggestion:* a subtitle-style notification with the line ("Vampire: Don't be a stranger."), and
    voiced lines later if you want them.

### 15. East Empire sailor: holding your breath 5% longer (starting bonus) - DLL safe kind, sure
The library gives access to the player's breath timer underwater. While you're underwater, the DLL
slows its countdown by 5%.

### 16. Two leftover labels (no research needed)
- **The Shooting star B Mastery's "dual-wielding aura"** was built and passed in build 2a. A later
  change (0.18.0) put "still to come: the dual-wielding aura" back on its description by mistake.
  That label goes.
- **Watching the fighters' "draw speed"** was done in build 3 (0.16.0). The old step 1 list still names
  it under step 5; that note gets fixed.

## The first build: a test that only writes to the log (suggested)
These unknowns can all be answered in one short session. A build that changes nothing in play would
only write to WhoAreYou.log:
- whether improving gear at a grindstone or workbench is reported like making it (part 4);
- whether ingredients leave your pack before the potion is reported (part 2);
- the duration of each potion, poison and spell effect as it lands on you or an enemy (part 3);
- every hit on something that isn't a person, while you hit a locked chest with a sword (part 6);
- the first bytes of the game's weight and over-encumbered functions, to see if a detour is possible
  (parts 11 and 12, only if you pick Way 2 for either);
- whether shooting a crossbow sends OnPlayerBowShot (part 7).

Each line is checked on a Testing page button, so you'd play about 5 minutes: brew, improve, hit a
chest, shoot a crossbow, drink a potion.

## Suggested build order
1. **5a, sure things:** brewing 3x/5x, the lockpick break chance, Magelight's weakening, holding
   your breath, the two labels; then the vampires' gift (0.24.1).
2. **5b, Born to smith:** all of it. On hold (2026-12-08): Rusted-1's game won't let him improve items at
   all, for a reason outside this mod; he'll find it first.
3. **5c, alchemy:** ingredients back, potions and poisons lasting longer.
4. **5d, combat:** the chest-hitting lockpick, Illusion range or area, double undead. (Extra arrows were
   built first, in 0.24.2 to 0.24.8; reflecting spells became magic to Magicka, 0.24.9.)
5. **5e, Pockets and pouches:** weights and over-encumbered running.

The log-only test can go out with 5a, so its answers are in before 5b to 5e.

## What the start-up log showed (0.24.1, 2026-12-08)
WhoAreYou.dll logs the first bytes of two game functions at every start (read only):
- `Actor::IsOverEncumbered` starts `40 53 48 83 EC 30 48 3B 0D ...`: an ordinary start (push, make stack
  room, compare). Nothing else has hooked it, so a detour there is the usual kind.
- `InventoryChanges::GetInventoryWeight` starts `FF 25 00 00 00 00` followed by an address: **another
  mod's DLL has already put a jump on it**. For the item weights (5e, Way 2) our hook must not overwrite
  that jump; it has to go through the address it jumps to (or hook the callers instead), so both mods keep
  working. Which mod it is can be found by looking up the address against the loaded DLLs (the research
  log can do that in 5e).

## The first research log (0.24.1, 2026-12-08, about 15 minutes before a crash)
The crash (18:27) was in the game's own mesh update of a goblin necklace from 1Goblins_AnatCorr.esp, worn
by an NPC; WhoAreYou.dll was not on the call stack.
- **Crafting (5b):** every forge and smelter make is logged with its station; improving armor at a workbench
  arrives as the same event with the first flag false. Improving a weapon at a grindstone: not done yet.
- **Brewing:** "came into your pack: ... x3" for a potion and a poison, so the 3x works for poisons too. The
  crafted event names a base potion ("Unknown Potion"); the real one (an FF... form) is what enters the pack.
- **Drinking (5c):** the effect hook sees the duration and magnitude as the effect starts (a made potion:
  10 s, magnitude 8; a bought one: 10 s, 5), so lasting longer can be done there.
- **Lockpicks:** two breaks, the second rolled 0.1 and opened the chest.
- **Bows (5d):** OnPlayerBowShot fires for the bow but **not for the crossbow**; crossbow bolts show up only as
  hits. Extra arrows for crossbows need another trigger.
- **Magelight:** a landed Magelight arrives as a hit event on the wall ("hit ... with Magelight"), a simpler
  sign of landing than watching projectiles.
- **Effect hook:** every line says "on ?": the target isn't read yet, and the log is mostly another mod's
  behaviour spells ("move on", "combat loop off"). To fix before 5c.
- **Still missing:** see the second log below.

## The second research log (0.24.1, 2026-12-08, 18:30 to 18:39)
- **Locked chests (5d):** sword and axe hits on a locked chest arrive as hit events with the lock state
  ("Chest, base type CONT, locked"), so hitting a chest open can be built on the hit event.
- **Poisons (5c):** a poisoned dagger hit shows the poison's effect as it lands ("Damage Stamina of Poison of
  Damage Stamina, poison, 10 s, magnitude 4"), so poisons lasting longer can use the same hook as potions.
- **Your spells:** Flames on an enemy shows as "Fire Damage of Flames, 4 s, magnitude 8"; the same hook sees
  the player's spells.
- **Breath:** the timer starts at 20 s, counts down while underwater and jumps back to 20 on surfacing. With
  East Empire sailor it fell about 0.91 to 0.96 per second, so the 5% stretch is working.
- **Grindstone:** no crafting lines at all this session (nothing left the pack with the Crafting Menu open),
  so either it wasn't done or the grindstone doesn't report. The workbench reports improving armor as a
  craft with the first flag false; the grindstone uses the same menu, so it most likely reports the same way.


## 5e hook research (2026-12-09)
Both 5e parts need a hook in the game's own code (parts 11 and 12). Nothing below is built yet.

**What the start-up log shows (0.24.16):**
- `Actor::IsOverEncumbered` starts `40 53 48 83 EC 30`: save a register, make room on the stack. Nothing else
  has hooked it.
- `InventoryChanges::GetInventoryWeight` starts `FF 25 00 00 00 00` and then an address (7FFCF30D58F0 this run):
  a 14-byte jump that another mod wrote. Its own bytes go on after that (`48 83 EC 70 ...`).

**Which mod it is:** the files alone can't say for sure, because the address only means something while the
game runs. Reading the plugin folder:
- That kind of jump is what the SafetyHook library writes when it can't use a short jump. Two of your SKSE
  plugins use SafetyHook: **Engine Fixes** and **Wait Your Turn**. Engine Fixes' debug symbols name
  GetInventoryWeight, but that may only be from the shared library both are built on.
- Equip Enchantment Fix ("RecalcPlayerInventoryWeightOnLoad") most likely calls the function rather than
  hooking it. Inventory Injector, SkyPatcher and others only name carry weight.

**How the weights would work with it (part 11, Way 2):**
- Our hook goes in front: it reads where the other mod's jump goes, writes its own jump in its place, and
  "the original" for us becomes the other mod's hook. Every call goes ours, then theirs, then the game's, so
  both mods keep working. Nothing of theirs is overwritten except the jump, which we keep calling.
- Ours lets the total be worked out as usual, then, for the player's pack only, takes off what the light items
  save. Followers, chests and shops are never touched.
- If the other mod turns out to need its jump left alone (some check that their hook is still there), the
  fallback is Way 1 (a carry-weight bonus, no hook).

**How the over-encumbered part would work (part 12):**
- A normal hook at the start of the check: it runs the two instructions it replaces, then the rest of the
  game's function. For the player, when the part allows it, it answers "not over".
- Open question: the same check most likely decides both "walk only" and "no fast travel", and other mods call
  it too (Papyrus Extender's IsOverEncumbered, OAR conditions). The B part should only lift fast travel, so we
  need to know which game code asks. That needs a look while the game runs.

**Suggested next build (0.24.17, log only, changes nothing in play):**
1. Name the module the weight function's jump goes to, and log its first bytes.
2. A log-only hook on the over-encumbered check: for the player, each place in the game that asks (as an
   offset into SkyrimSE.exe) is logged once, with the answer and a count. It always gives the game's own answer.
3. A Testing button to make you over-encumbered and back (carry weight -1000, then +1000), so no heavy items are
   needed.
Test (about 3 minutes): press the button, walk, try to run and sprint, jump, open the map and try to fast
travel, press the button again. Then the log says which mod hooked the weights and which asks are movement and
which is fast travel.
- **Built in 0.24.17 (Rusted-1: "Yes, build it").** The watch-only hook checks the six bytes it covers first and
  stays out if they differ (another mod got there, or another game version). The trampoline grew from 14 to 128
  bytes for it.

## What the 5e research log showed (0.24.17, 2026-12-09)
- **The weight hook belongs to Scrambled Bugs** (`ScrambledBugs.dll+58F0`). Its fix "modifyArmorWeightPerkEntryPoint"
  ("Modify the weight of only worn armor with the Mod Armor Weight perk entry point") replaces the pack-weight
  total with its own version, which starts like a whole function (`4C 8B DC 56 48 81 EC A0 ...`).
  - Plan: our hook goes in front and calls Scrambled Bugs' version for the total, then takes off the light
    items' savings for the player's pack only. Both fixes keep working, and the Steed Stone rule still applies.
- **Who asks "is the player over-encumbered?"** (with the test button on, all answers "yes"):
  - `TrueDirectionalMovement.dll+3AF5E`: about 65 times a second, all the time. True Directional Movement asks
    every frame (its own movement handling).
  - `SkyrimSE.exe+7338D0`: twice, while walking, running, sprinting and jumping.
  - `SkyrimSE.exe+731899`: 5 times, only while the map was open and fast travel was tried. **This is the fast
    travel check.**
  - After the button was turned off, the next answer was "no" at once.
- **What that means for the parts:**
  - A / A Mastery (run and fast travel): answer "no" for the player, whoever asks, while the part is on; the DLL
    then slows the player while they're really over (30% / 15% slower, picked). That works with or without True
    Directional Movement, since it doesn't depend on who asks. Other mods asking (Papyrus Extender, OAR) also hear
    "not over-encumbered", which matches what the player can do.
  - B (fast travel only): answer "no" only while the map is open. That avoids depending on the game's exact
    code address (it differs between game versions), and running stays blocked.
  - Still to see in the game: that "no" really lets you run (the walk-only rule might also read a stored flag).
    The real build's test shows it.
- **Built in 0.24.18 (Rusted-1: "Yes, build it").** One helper puts our function at a game function's start: in front
  of another mod's 14-byte or 5-byte jump (that mod's function becomes our "original", so both run), or, when
  nothing is there, by copying the game's first whole instructions (only simple stack set-up ones; anything else
  isn't hooked and the log says so). The exe on disk is packed, so the game's own first bytes of the weight
  function can't be read beforehand; players without Scrambled Bugs get the copy path.
  - Weights: the total from the game (and Scrambled Bugs) minus what the player's light items save, worked out
    again only when the total changes, something enters or leaves the pack, or something is equipped. A worn
    armor piece counts as the Mod Armor Weight perk entry makes it (the Steed Stone), never lower than our rule.
  - The slowdown: A -30 SpeedMult and A Mastery +15 back, conditioned on WAY_OverLimitGlobal, with the usual
    carry-weight nudge; WAY_ChainAuras sets the global every second from the game's own answer.

## 5b: Born to smith (built in 0.25.0, 2026-12-09)
- **Why improving was blocked:** the Smithing Tracer (a separate watch-only DLL, Plugin/src/tracer) showed the
  game's own "You lack the required skill to improve this item". Aetherius.esp sets iAVDSkillStart to 10, and at
  Smithing 10 a weapon's gain rounds to nothing; armor still improves. Rusted-1 kept it as it is.
- **What the trace showed about improving:** the improve screen keeps, per item, an inventory entry (not the item
  itself) and the recipe it picked; the Flash file calls ChooseItem, then the "improve this?" box answers.
  Improving reports an ItemCrafted event (the first flag false).
- **Built:** materials by changing the smithing recipes' counts in memory (originals kept; benches by keyword);
  refunds by comparing material counts (misc and ingredients) before and after each craft, like the ingredient
  hunter; Epic / Legendary by swapping the plain copy for a placed one with SetItemHealthPercent 1.5 / 1.6;
  lighter worn armor (Mod Armor Weight) and stronger improvements (Mod Tempering Health) as perks.
