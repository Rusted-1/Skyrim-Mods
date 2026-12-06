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

; Testing (0.9.1): writes `line` to Documents\My Games\Skyrim Special Edition\SKSE\WhoAreYou.log.
Function Log(string line) global native

; Is WhoAreYou.dll loaded? (SKSE says -1 for a plugin it didn't load.)
bool Function Loaded() global
	return SKSE.GetPluginVersion("WhoAreYou") != -1
EndFunction
