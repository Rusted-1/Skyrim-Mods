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
float Property IdleLeave = 0.0 Auto
{0.27.0 (Stage 5b, Conquered daedra's Dremora warrior): more than 0 = no Lifetime; it stays until it dies, but
leaves after this many seconds out of combat (checked every 5 seconds).}

bool gone = false
int idleTicks = 0

Event OnInit()
	If IdleLeave > 0.0
		RegisterForSingleUpdate(5.0)
	Else
		RegisterForSingleUpdate(Lifetime)
	EndIf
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
	If IdleLeave > 0.0 && !gone && !IsDead()
		If IsInCombat()
			idleTicks = 0
		Else
			idleTicks += 1
		EndIf
		If idleTicks * 5.0 < IdleLeave
			RegisterForSingleUpdate(5.0)
			return
		EndIf
	EndIf
	Banish()
EndEvent

Event OnDying(Actor akKiller)
	Banish()
EndEvent

; 0.22.2 (Rusted-1: the armies "go away super slow and one at a time"): leave in a moment, on this actor's
; own timer, so a caller sending many away doesn't wait for each one's flash and fade-out in turn; they
; all leave together. One that isn't loaded (in another cell) goes at once, with no flash to show.
Function BanishSoon()
	If gone
		return
	EndIf
	If Is3DLoaded()
		RegisterForSingleUpdate(0.1)
	Else
		Banish()
	EndIf
EndFunction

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
