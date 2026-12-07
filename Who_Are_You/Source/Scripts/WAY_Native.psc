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
