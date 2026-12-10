Scriptname WAY_Native Hidden
{Who Are You? - functions from the mod's SKSE plugin, WhoAreYou.dll (Plugin\src\main.cpp).
Only call these after Loaded() says the plugin is there.}

; The player's total casting-speed bonus in % (Hagraven 5, Inspired by a Wizard 2). 0 = none.
; The plugin forgets it whenever a save loads, so WAY_PlayerAlias sends it again on every load.
Function SetCastSpeed(float percent) global native
float Function GetCastSpeed() global native

; Kidnapped by necromancers (0.7.1): while on, Actor.TrapSoul fails when the player is the caster, and
; the plugin sends the mod event WAY_SoulTrapBlocked. Also forgotten on every save load.
Function SetSoulTrapBlocked(bool blocked) global native
; False if the plugin couldn't install the block (another mod changed the code, or an unknown game version).
bool Function SoulTrapBlockWorks() global native

; The bandit raid (0.7.2): the first time the player opens a container in a location with keyword `camp`,
; `percent` of its gold, `gem`-keyword gems, potions, ingredients, arrows and soul gems is removed
; before the menu shows. 0 = off. Also forgotten on every save load.
Function SetBanditLootCut(float percent, Keyword camp, Keyword gem) global native

; Bandits conquered (0.8.0): the first time the player opens a container in a bandit camp, it gets
; `percent` more of its gold and gems (the camp and gem keywords from SetBanditLootCut). 0 = off.
; Forgotten on every save load.
Function SetBanditLootBonus(float percent) global native

; The undead conquered (0.8.0): spells with keyword `kw` (undead summoning) charge `percent` faster
; when the player casts them from a hand (100 = twice as fast). 0 = off. Forgotten on every save load.
Function SetSummonCastSpeed(float percent, Keyword kw) global native

; Is `a` summoned (or raised) by the player? (Its commanding actor is the player.)
bool Function IsPlayerSummon(Actor a) global native

; Good chains (0.11.3): every actor the player commands right now (summons and raised dead, from any
; mod that uses Skyrim's summoning).
Actor[] Function GetPlayerSummons() global native

; Step 4a.1 (0.17.1): `base` seconds of `sp` after the player's perks that change spell duration (the
; game's own perk function, so vanilla, Ordinator and this mod's perks all count).
float Function GetPerkSpellDuration(Spell sp, float base) global native

; The spell the player's perks put on a raised or summoned undead (Dark Souls and the like), applied to
; `target` as if `sp` had raised it. Returns its name, or "" for none.
string Function ApplyPerkReanimateSpell(Spell sp, Actor target) global native

; Build 4c (0.19.0): every living actor within radius (units) of center but the player, hostile or not.
Actor[] Function GetActorsNear(ObjectReference center, float radius) global native

; Good chains (0.13.0): living actors hostile to the player within `radius` game units of `center`
; (70 units are about 1 meter).
Actor[] Function GetHostilesNear(ObjectReference center, float radius) global native

; Testing (0.9.1): writes `line` to Documents\My Games\Skyrim Special Edition\SKSE\WhoAreYou.log.
Function Log(string line) global native

; Injuries (0.9.2). Spells take factor times as long to charge (1 = normal; Magic makes you sick: 2).
Function SetCastSlow(float factor) global native
; Send the "WAY_Crafted" mod event (strArg "forge" / "alchemy", sender = the item) for things made at a
; forge and potions or poisons made at an alchemy lab.
Function SetCraftWatch(bool forge, bool alchemy) global native
; pct% chance that harvesting a plant gives nothing (Alchemy disaster; 0 = off).
Function SetHarvestLoss(float pct) global native

; Good moments (Stage 4). Spells of `school` ("Alteration", "Conjuration", "Destruction", "Illusion",
; "Restoration") charge `percent` faster when the player casts them from a hand (0 = off).
Function SetSchoolCastSpeed(string school, float percent) global native
; pct% chance that harvesting a plant gives double (The ingredient hunter; 0 = off).
Function SetHarvestDouble(float pct) global native

; Is WhoAreYou.dll loaded? (SKSE says -1 for a plugin it didn't load.)
bool Function Loaded() global
	return SKSE.GetPluginVersion("WhoAreYou") != -1
EndFunction

; Good chains (0.15.0): the ingredient hunter's 3x / 4x / 5x harvest chances (times = 3, 4 or 5).
Function SetHarvestMore(int times, float percent) global native
; The player's followers and summons within radius game units of center (living, loaded).
Actor[] Function GetAlliesNear(ObjectReference center, float radius) global native
; A potion takes effect on target as if drunk (target drinks it); a poison is cast on target by source.
; effectiveness 1 = as it is, 3 = three times as strong.
Function CastPotion(Potion akPotion, Actor source, Actor target, float effectiveness) global native
; The poison the player put on target within the last maxAge seconds (its effect is still on them), or None
; (0.15.2: a poisoned weapon hit is reported as a plain weapon hit).
Potion Function GetPlayerPoisonOn(Actor target, float maxAge) global native

; Good chains build 3 (0.16.0): attack speed through the animation's weapon-speed channels.
; kind: "all", "melee", "bow", "unarmed", "spell_hand" (a one-handed weapon, a spell in the other hand),
; "vs_undead" / "vs_vampire" (one is within 5 m, see SetFoeNear). percent < 0 = slower.
Function SetAttackSpeed(string kind, float percent) global native
; Hostile undead within meters of the player attack percent slower (slot 0 or 1; the strongest applies).
Function SetUndeadAttackSlow(int slot, float meters, float percent) global native
; Summon the Swarm (0.22.0): the player and everyone not hostile to the player within meters of center (the
; Swarm's commander) attack percent faster. center None ends it. Reset on every load; WAY_Army resends it.
Function SetArmyHaste(Actor center, float meters, float percent) global native
; The armies (0.22.1): one call each for what WAY_Army needs about every soldier and enemy (each Papyrus call on an
; actor waits for a frame). ArmyStatus, per soldier: 0 gone, 1 standing, 2 dead; +4 in combat, +8 has a living
; enemy, +16 left behind (not loaded, elsewhere, or further than leash game units from the player).
int[] Function ArmyStatus(Actor[] units, float leash) global native
; The Legion's target within radius game units of the player: mode 0 the nearest; 1 a strong enemy (boss, dragon,
; at least the player's level), else the biggest group (enemies within groupRadius of each other). None if none.
Actor Function PickFoe(float radius, int mode, float groupRadius, LocationRefType boss, Race priest, Keyword dragon) global native
; The Swarm's squads: the soldiers' orders (an enemy to StartCombat on, or None), then each squad's enemy.
; Empty when no enemy is within seek game units of the player. Distances in game units.
Actor[] Function SwarmOrders(Actor[] units, int[] squad, int[] role, Actor[] squadTarget, float seek, float defend, float squadNear, LocationRefType boss, Race priest, Keyword dragon) global native
; Breach of Oblivion (0.23.0): the living actor hostile to the player nearest center, within radius game units
; (None if none); and a placed object with no collision (its loaded model's too).
Actor Function NearestHostile(ObjectReference center, float radius) global native
Function SetNoCollision(ObjectReference ref) global native
; kind "undead" / "vampire": a hostile one is within 5 m right now.
Function SetFoeNear(string kind, bool isNear) global native
; The Testing page: the attack-speed hook on/off, and the player's two hands' speed factors now.
Function SetAttackSpeedOn(bool on) global native
bool Function IsAttackSpeedOn() global native
string Function GetAttackSpeedInfo() global native
; Spells with this keyword cast percent faster (dual: only while both hands hold one, not dual-casting).
Function SetKeywordCastSpeed(Keyword kw, float percent, bool dual) global native
; Spells cast percent faster while the other hand holds a one-handed weapon.
Function SetWeaponHandCastSpeed(float percent) global native

; 0.24.0 (Stage 4 step 5a). The useful lockpick B: percent chance a breaking lockpick opens the lock.
Function SetLockBreakOpen(float percent) global native
; The step 5 research log (Testing page): "Research:" lines in WhoAreYou.log.
Function SetResearchLog(bool on) global native
bool Function ResearchLogOn() global native
; Bending the world A Mastery: enemies within radius (game units) of one of the player's landed Magelights.
Actor[] Function MagelightFoes(float radius) global native
; East Empire sailor: call every second while swimming; the breath timer runs down percent % slower.
Function StretchBreath(float percent) global native

; 0.24.2: Arrow through the window: each arrow the player shoots from a bow brings this many extra
; arrows (0 = off), fanned out sideways spreadDegrees apart. They use no ammo and vanish after they hit.
Function SetExtraArrows(int count, float spreadDegrees) global native

; 0.24.9: Bending the world B Mastery: the share (0.8 = 80%) of the Health hostile magic takes from the player
; that comes back as Magicka (0 = off). WAY_PlayerAlias sends it on every load and every change.
Function SetMagicToMagicka(float share) global native

; 0.24.13 (5c): potions and poisons the player made last potionPct / poisonPct percent longer; at an alchemy lab,
; each ingredient a brew uses has a keepPct percent chance to come back. WAY_PlayerAlias sends them on every load.
Function SetAlchemyBonuses(float potionPct, float poisonPct, float keepPct) global native

; 0.24.14 (5d): a melee hit on a locked chest opens it at lockHitPct percent; Illusion spells' areas are areaPct
; percent bigger (the spell records, so for everyone); raising a corpse with a Novice or Apprentice spell sends
; WAY_UndeadRaised for that many skeletons (0.24.16; 0 = off). WAY_PlayerAlias sends them on every load.
Function SetCombatBonuses(float lockHitPct, float areaPct, float skeletons) global native

; 0.24.18 (5e): Pockets and pouches. weightRules (bits): 1 items of 10 lb or less weigh half, 2 items under 10 lb
; weigh 1 lb, 4 everything half and under 5 lb nothing (only in the player's pack). overMode: 2 the player is never
; over-encumbered to anyone who asks (run and fast travel), 1 only while the map is open (fast travel), 0 normal.
Function SetPockets(int weightRules, int overMode) global native

; 0.25.0 (5b): Born to smith. divisor: smithing recipes need 1/divisor of their materials (1, 2 or 4, rounded up).
; improveRefund: the chance (%) an improvement's materials all come back. makeRefund: the chance (%) for each kind
; of material when making at a forge. madeLevel: weapons and armor made at a forge come out Epic (1) or
; Legendary (2) (WAY_PlayerAlias does that on the "WAY_SmithMade" event).
Function SetSmithing(int divisor, float improveRefund, float makeRefund, int madeLevel) global native

; 0.24.18: the game's own answer to "is the player over-encumbered?" (the lighter weights included).
bool Function PlayerReallyOver() global native

; 0.29.0 (Stage 5d): Conquered spiders. venom (vanilla Frostbite Venom) the player poisons with is mult times as
; strong; 1.0 = off.
Function SetVenomBoost(float mult, Potion venom) global native

; 0.37.0 (Stage 9): what the compatibility files (SKSE\Plugins\WhoAreYou\Compat) made WhoAreYou.dll recognize at
; game start, for the Testing page.
string Function CompatSummary() global native

; 0.37.0: the vanilla race a people's race counts as (NordRace for Dawnguard's DLC1NordRace, or a race a
; compatibility file names), or None.
Race Function PeopleRace(Race r) global native
