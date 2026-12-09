;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
;NEXT FRAGMENT INDEX 1
Scriptname WAY_PRKF_NamiraFeed Extends Perk Hidden
; Stage 6a (0.31.0): Namira's pact. The Feed button on a dead person (the perk's activate entry, like vanilla's
; DA11Cannibalism for the Ring of Namira): the game's own feeding, then Namira's Feast (+10 Health, Stamina and
; Magicka for 30 s; feeding again starts the 30 s over). The game marks the body as eaten, so it's once a body.

;BEGIN FRAGMENT Fragment_0
Function Fragment_0(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
Actor player = Game.GetPlayer()
player.StartCannibal(akTargetRef as Actor)
Spell feast = Game.GetFormFromFile(0x000C72, "WhoAreYou.esp") as Spell ; WAY_SpNamiraFeast
If feast
	player.DispelSpell(feast)
	feast.Cast(player, player)
EndIf
If WAY_Native.ResearchLogOn()
	WAY_Native.Log("Namira: fed on " + akTargetRef.GetDisplayName())
EndIf
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment
