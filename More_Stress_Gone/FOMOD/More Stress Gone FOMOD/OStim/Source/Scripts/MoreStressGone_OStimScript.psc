Scriptname MoreStressGone_OStimScript extends ReferenceAlias
{More Stress Gone - OStim patch.
Lowers Stress and Fear's stress each time the player climaxes in an OStim scene, and again when
Fertility Mode Reloaded reports a conception involving the player.
Attached to the player alias of MoreStressGone_OStimQuest.}

Event OnInit()
	RegisterEvents()
EndEvent

Event OnPlayerLoadGame()
	RegisterEvents()
EndEvent

Function RegisterEvents()
	RegisterForModEvent("ostim_orgasm", "OnOStimOrgasm")
	RegisterForModEvent("FMR_Conception", "OnFMRConception")
EndFunction

; OStim sends ostim_orgasm on the player's thread (thread 0) whenever an actor in it climaxes.
; asSceneID is the scene playing at that moment, afIndex the climaxing actor's position in it.
Event OnOStimOrgasm(String asEventName, String asSceneID, Float afIndex, Form akSender)
	Actor player = Game.GetPlayer()
	If akSender != player
		Return
	EndIf

	; adults only: do nothing if anyone in the scene is a child
	Actor[] actors = OThread.GetActors(0)
	Int i = 0
	While i < actors.Length
		If IsUnderage(actors[i])
			Return
		EndIf
		i += 1
	EndWhile

	; base amount: the highest-value act the player takes part in, in the scene they finished in
	Int playerPos = afIndex as Int
	String pos = playerPos as String
	Int amount = 20                                                        ; vaginal
	Int found = OMetadata.FindActionSuperloadCSVv2(asSceneID, ParticipantPositionsAny = pos, AllActionTags = "intercourse,vaginalpenetration")
	If found < 0
		amount = 15                                                        ; anal
		found = OMetadata.FindActionSuperloadCSVv2(asSceneID, ParticipantPositionsAny = pos, AllActionTags = "intercourse,analpenetration")
	EndIf
	If found < 0
		amount = 10                                                        ; oral
		found = OMetadata.FindActionSuperloadCSVv2(asSceneID, ParticipantPositionsAny = pos, AnyActionTag = "oral", ActionTagBlacklist = "nipplestimulation")
	EndIf
	If found < 0
		amount = 5                                                         ; manual and everything else
		found = OMetadata.FindActionSuperloadCSVv2(asSceneID, ParticipantPositionsAny = pos, AnyActionTag = "sexual")
	EndIf

	; partner bonus: the other side of that act
	If found >= 0
		Int partnerPos = OMetadata.GetActionActor(asSceneID, found)
		If partnerPos == playerPos
			partnerPos = OMetadata.GetActionTarget(asSceneID, found)
		EndIf
		If partnerPos != playerPos
			Actor partner = OThread.GetActor(0, partnerPos)
			If partner == None && partnerPos >= 0 && partnerPos < actors.Length
				partner = actors[partnerPos]                               ; the scene ended in the meantime
			EndIf
			If partner != None
				Int rank = partner.GetRelationshipRank(player)
				If rank >= 4
					amount += 10                                           ; spouse / lover
				ElseIf rank >= 2
					amount += 5                                            ; good friend (confidant or ally)
				EndIf
			EndIf
		EndIf
	EndIf

	LowerStress(amount, "You feel the tension drain away.")
EndEvent

; Fertility Mode Reloaded sends FMR_Conception(mother, father, tracking index) when a pregnancy starts.
; The message doesn't mention pregnancy, so it doesn't spoil FMR's own discovery of it.
Event OnFMRConception(Form akMother, Form akFather, Int aiTrackingIndex)
	Actor player = Game.GetPlayer()
	If IsUnderage(akMother as Actor) || IsUnderage(akFather as Actor)
		Return
	EndIf
	If akMother == player || akFather == player || akFather == player.GetActorBase()
		LowerStress(40, "You feel a deep sense of contentment.")
	EndIf
EndEvent

; Some mods add children without the game's child flag, or on adult races, so IsChild() alone isn't enough.
; Anyone who might be a child counts as one. The worst a wrong guess can do is skip a stress reduction.
Bool Function IsUnderage(Actor akActor)
	If akActor == None
		Return False
	EndIf
	If akActor.IsChild()
		Return True
	EndIf
	Race actorRace = akActor.GetRace()
	If actorRace != None
		If actorRace.IsChildRace() || SoundsLikeChild(actorRace.GetName()) || SoundsLikeChild(MiscUtil.GetRaceEditorID(actorRace))
			Return True
		EndIf
	EndIf

	; the rest describes NPCs. The player's own name and height say nothing.
	ActorBase base = akActor.GetLeveledActorBase()
	If base == None || akActor == Game.GetPlayer()
		Return False
	EndIf
	Form voice = base.GetVoiceType()
	If voice != None && (voice == Game.GetFormFromFile(0x00013AE9, "Skyrim.esm") || voice == Game.GetFormFromFile(0x00013AE8, "Skyrim.esm"))
		Return True                                    ; FemaleChild, MaleChild
	EndIf
	String npcName = base.GetName()
	If SoundsLikeChild(npcName) || SoundsLikeChild(akActor.GetDisplayName())
		Return True
	EndIf
	If HasText(npcName, "daughter") || HasText(npcName, " son")
		Return True                                    ; Fertility Mode's grown children of the player
	EndIf
	; King of the Murkmire: two villagers' children on the adult Argonian race, with adult voices
	If base == Game.GetFormFromFile(0x00518B93, "King of the Murkmire.esp") || base == Game.GetFormFromFile(0x0084ABAD, "King of the Murkmire.esp")
		Return True                                    ; Tzul-Kai, Tatsjo
	EndIf
	; child-sized. Only this rule is lifted for characters known to be short adults.
	If base.GetHeight() < 0.88
		Return !(HasText(npcName, "Cute Riekling") || HasText(npcName, "J'zargo") || HasText(npcName, "Ma'randru-jo"))
	EndIf
	Return False
EndFunction

Bool Function SoundsLikeChild(String asText)
	Return HasText(asText, "child") || HasText(asText, "kid") || HasText(asText, "little") || HasText(asText, "teen") \
		|| HasText(asText, "loli") || HasText(asText, "baby") || HasText(asText, "kitten") || HasText(asText, "orphan") \
		|| HasText(asText, "babette") || HasText(asText, "youngling") || HasText(asText, "chick") || HasText(asText, "TKAA")
EndFunction

Bool Function HasText(String asText, String asPart)
	Return StringUtil.Find(asText, asPart) >= 0
EndFunction

Function LowerStress(Int aiAmount, String asMessage)
	GlobalVariable stressTotal = Game.GetFormFromFile(0x00000801, "Stress and Fear.esp") as GlobalVariable
	If stressTotal == None
		Return
	EndIf

	; Fights can push stress past 100, but Stress and Fear treats 100 as the maximum. Start from 100 at
	; most (its own potions do the same), or part of the reduction would be wasted.
	Float before = stressTotal.GetValue()
	If before > 100.0
		stressTotal.SetValue(100.0)
		before = 100.0
	EndIf
	; Mod() is the thread-safe way to change a global, so two rewards at the same moment both count.
	If stressTotal.Mod(-aiAmount) < 0.0
		stressTotal.SetValue(0.0)
	EndIf

	; no message if there was no stress to lose, or if stress is switched off in Stress and Fear's menu
	GlobalVariable stressEnabled = Game.GetFormFromFile(0x000008A5, "Stress and Fear.esp") as GlobalVariable
	If before > 0.0 && (stressEnabled == None || stressEnabled.GetValue() > 0.0)
		Debug.Notification(asMessage)
	EndIf
EndFunction
