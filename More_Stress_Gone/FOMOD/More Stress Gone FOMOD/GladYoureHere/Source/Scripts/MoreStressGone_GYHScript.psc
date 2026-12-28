Scriptname MoreStressGone_GYHScript extends ReferenceAlias
{More Stress Gone - Glad You're Here patch.
Lowers Stress and Fear's stress every time you hug someone with Glad You're Here.
Attached to the player alias of MoreStressGone_GYHQuest.}

Event OnInit()
	RegisterForModEvent("GYH_OnHugActor", "OnGYHHug")
EndEvent

Event OnPlayerLoadGame()
	RegisterForModEvent("GYH_OnHugActor", "OnGYHHug")
EndEvent

; Glad You're Here sends GYH_OnHugActor at the end of every hug, with (hug quest, actor hugged).
; Its WW42HugFamily quest handles your spouse and children; WW42HugFollower handles everyone else.
Event OnGYHHug(Form akSender, Form akTarget)
	Actor target = akTarget as Actor
	GlobalVariable stressTotal = Game.GetFormFromFile(0x00000801, "Stress and Fear.esp") as GlobalVariable
	If target == None || stressTotal == None
		Return
	EndIf

	; Glad You're Here also sends the event when there was no hug: the actor is busy in a scene, or turned you
	; down. It sets RetPerformedAnimation to -2 for those, just after sending. (-1: its animations are off.)
	Utility.Wait(0.1)
	WW42HugFollowerScript hugScript = akSender as WW42HugFollowerScript
	If hugScript != None && hugScript.RetPerformedAnimation < -1
		Return
	EndIf

	Int amount = 5                                     ; followers, strangers, animals
	Form familyQuest = Game.GetFormFromFile(0x0021AF77, "ImGladYoureHere.esp") ; WW42HugFamily
	If akSender == familyQuest && target.IsChild()
		amount = 25                                    ; your children
	ElseIf akSender == familyQuest || target.GetRelationshipRank(Game.GetPlayer()) >= 4
		amount = 18                                    ; spouse / lover
	ElseIf target.GetRelationshipRank(Game.GetPlayer()) >= 2
		amount = 10                                    ; good friend (confidant or ally)
	EndIf

	; Fights can push stress past 100, but Stress and Fear treats 100 as the maximum. Start from 100 at
	; most (its own potions do the same), or part of the reduction would be wasted.
	Float before = stressTotal.GetValue()
	If before > 100.0
		stressTotal.SetValue(100.0)
		before = 100.0
	EndIf
	; Mod() is the thread-safe way to change a global, so two rewards at the same moment both count.
	If stressTotal.Mod(-amount) < 0.0
		stressTotal.SetValue(0.0)
	EndIf

	; no message if there was no stress to lose, or if stress is switched off in Stress and Fear's menu
	GlobalVariable stressEnabled = Game.GetFormFromFile(0x000008A5, "Stress and Fear.esp") as GlobalVariable
	If before > 0.0 && (stressEnabled == None || stressEnabled.GetValue() > 0.0)
		Debug.Notification("The hug eases your stress.")
	EndIf
EndEvent
