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

; Is WhoAreYou.dll loaded? (SKSE says -1 for a plugin it didn't load.)
bool Function Loaded() global
	return SKSE.GetPluginVersion("WhoAreYou") != -1
EndFunction
