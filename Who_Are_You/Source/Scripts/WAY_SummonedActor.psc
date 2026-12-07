Scriptname WAY_SummonedActor extends Actor
{Who Are You? - on the actors the mod summons (Spider Call's spiders, Raise Bones' skeleton, Talos'
ghost warrior). WAY_PlayerAlias places them like vanilla Howl of the Pack places its wolves, so they
never count toward the summon limit. After Lifetime seconds, or when killed, they leave with the
summoning flash, like a normal summon. Docs/Stage2_Powers_Spec.md.}

Activator Property SummonFX Auto
{Vanilla SummonTargetFXActivator: the flash and sound of a summon (it removes itself).}
EffectShader Property GhostShader Auto
{Talos' ghost only: vanilla's blue ghost look (Ysgramor's Tomb's ghosts).}
float Property Lifetime = 30.0 Auto

bool gone = false

Event OnInit()
	RegisterForSingleUpdate(Lifetime)
EndEvent

; Bone Ship (0.17.1): a different time than the record's, e.g. after the player's duration perks.
; Setting Lifetime first covers OnInit running before or after this.
Function SetLifetime(float seconds)
	If gone || seconds <= 0.0
		return
	EndIf
	Lifetime = seconds
	RegisterForSingleUpdate(seconds)
EndFunction

Event OnLoad()
	SetPlayerTeammate(true, false)
	If GhostShader
		GhostShader.Play(self)
		SetAlpha(0.3)
	EndIf
EndEvent

Event OnUpdate()
	Banish()
EndEvent

Event OnDying(Actor akKiller)
	Banish()
EndEvent

Function Banish()
	If gone
		return
	EndIf
	gone = true
	UnregisterForUpdate()
	If Is3DLoaded() && !IsDead()
		PlaceAtMe(SummonFX)
		Utility.Wait(0.33)
	EndIf
	If GhostShader
		GhostShader.Stop(self)
	EndIf
	Disable(true)
	Delete()
EndFunction
