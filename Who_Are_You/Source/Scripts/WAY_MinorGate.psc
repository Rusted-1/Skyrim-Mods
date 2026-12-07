Scriptname WAY_MinorGate extends ObjectReference
{Who Are You? - build 4d (0.20.1): a Minor Oblivion Gate. A floating ball of conjuration light (vanilla's
summoning hand effect, made bigger) that sends out a Dremora or a flame atronach every GateEvery seconds,
up to GateMax at a time, until it closes; then they go back. It runs on its own timer. Placed by
WAY_ChainAuras.OpenGate. Docs/Stage4_Good_Chains_Spec.md.}

WAY_PlayerAlias Property Story Auto
Actor Property PlayerRef Auto
Activator Property SummonFX Auto
{Vanilla SummonTargetFXActivator: the flash each daedra arrives with.}
ActorBase[] Property GateDremora Auto
{Allied copies of vanilla Dremora, weakest first.}
int[] Property GateDremoraLevel Auto
ActorBase[] Property GateAtronach Auto
{Allied copies of vanilla flame atronachs, weakest first.}
int[] Property GateAtronachLevel Auto
int Property GateEvery = 5 Auto
int Property GateMax = 5 Auto
int Property GateLevelPct = 60 Auto
int Property GateDremoraPct = 50 Auto
int Property GateScalePct = 300 Auto

int left = 0
bool closed = false
Actor[] daedra

; Opens for seconds: the first daedra comes through at once.
Function Open(int seconds)
	left = seconds
	daedra = new Actor[5]
	SetScale(GateScalePct / 100.0)
	Debug.SendAnimationEvent(self, "MRh_SpellReady_Event") ; the charged, steadily spinning ball
	WAY_Native.Log("Minor Oblivion Gate: open for " + left + " s")
	Spawn()
	RegisterForSingleUpdate(1.0)
EndFunction

bool Function IsOpen()
	return !closed
EndFunction

int Function SecondsLeft()
	return left
EndFunction

Event OnUpdate()
	If closed
		return
	EndIf
	left -= 1
	If left <= 0
		Close()
		return
	EndIf
	If left % GateEvery == 0
		Spawn()
	EndIf
	RegisterForSingleUpdate(1.0)
EndEvent

; One more daedra, unless GateMax of this gate's are still out.
Function Spawn()
	int free = -1
	int out = 0
	int i = 0
	While i < GateMax && i < daedra.Length
		Actor d = daedra[i]
		If !d || d.IsDead() || d.IsDisabled()
			If free < 0
				free = i
			EndIf
		Else
			out += 1
		EndIf
		i += 1
	EndWhile
	If free < 0
		return
	EndIf
	ActorBase who = Kind()
	If !who
		return
	EndIf
	float a = Utility.RandomFloat(0.0, 360.0)
	ObjectReference fx = PlaceAtMe(SummonFX, 1, false, true)
	fx.MoveTo(self, 60.0 * Math.Sin(a), 60.0 * Math.Cos(a), 0.0)
	fx.Enable()
	Utility.Wait(0.33)
	Actor s = fx.PlaceAtMe(who, 1, false, true) as Actor ; it drops to the ground under the ball
	s.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ())
	s.Enable()
	WAY_SummonedActor w = s as WAY_SummonedActor
	If w
		w.SetLifetime(left as float) ; back through the gate when it closes
	EndIf
	Story.BoostSummon(s) ; Scamps A / A Mastery and the like
	daedra[free] = s
	WAY_Native.Log("Minor Oblivion Gate: " + s.GetDisplayName() + " comes through (" + (out + 1) + " out)")
EndFunction

; "Medium powered": the strongest Dremora / flame atronach whose level is at most GateLevelPct % of yours.
ActorBase Function Kind()
	float most = PlayerRef.GetLevel() * GateLevelPct / 100.0
	If Utility.RandomInt(1, 100) <= GateDremoraPct
		return PickByLevel(GateDremora, GateDremoraLevel, most)
	EndIf
	return PickByLevel(GateAtronach, GateAtronachLevel, most)
EndFunction

ActorBase Function PickByLevel(ActorBase[] kinds, int[] levels, float most)
	If !kinds || kinds.Length == 0
		return None
	EndIf
	int i = 0
	While i + 1 < kinds.Length && levels[i + 1] <= most
		i += 1
	EndWhile
	return kinds[i]
EndFunction

; The gate closes: whatever came through goes back, and the light goes out.
Function Close()
	If closed
		return
	EndIf
	closed = true
	left = 0
	UnregisterForUpdate()
	int i = 0
	While daedra && i < daedra.Length
		WAY_SummonedActor w = daedra[i] as WAY_SummonedActor
		daedra[i] = None
		If w
			w.Banish()
		EndIf
		i += 1
	EndWhile
	WAY_Native.Log("Minor Oblivion Gate: closed")
	Disable(true)
	Delete()
EndFunction
