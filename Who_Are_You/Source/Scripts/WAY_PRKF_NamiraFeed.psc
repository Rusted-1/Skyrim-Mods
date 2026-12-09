;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
;NEXT FRAGMENT INDEX 1
Scriptname WAY_PRKF_NamiraFeed Extends Perk Hidden
; Stage 6a (0.31.0): Namira's pact. The Feed button on a dead person (the perk's activate entry, like vanilla's
; DA11Cannibalism for the Ring of Namira): the game's own feeding, then Namira's Feast (+10 Health, Stamina and
; Magicka for 30 s; feeding again starts the 30 s over). The game marks the body as eaten, so it's once a body.
; 0.33.0: WAY_PlayerAlias.NamiraFeed does it (the feed key uses it too).

;BEGIN FRAGMENT Fragment_0
Function Fragment_0(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
WAY_PlayerAlias story = (Game.GetFormFromFile(0x000803, "WhoAreYou.esp") as Quest).GetAlias(0) as WAY_PlayerAlias ; WAY_CreatorQuest's player
If story
	story.NamiraFeed(akTargetRef as Actor) ; 0.33.0: the same feeding as the feed key
EndIf
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment
