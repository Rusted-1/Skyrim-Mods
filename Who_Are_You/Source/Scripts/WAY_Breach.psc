Scriptname WAY_Breach extends ObjectReference
{Who Are You? - build 4f (0.23.0): Breach of Oblivion (Scamps for chores B Mastery). An Oblivion gate (The
Cause's, s6o6t Lore's or Oblivion Gates Remade's when installed (0.23.1); otherwise the Minor Gate's
conjuration ball, bigger) that stays open for BreachHours in-game hours. Every second: a beam of fire from near its top burns the
nearest enemy within BreachBeamMeters, and its fire cloak burns enemies within BreachRingMeters. Every
BreachEvery seconds, while the player is within BreachSpawnMeters, a Dremora, a flame atronach or (rarely) a
Dremora Lord comes through, up to the MCM's maximum at once. When it closes, they all go back together.
Runs on its own timer. Placed (disabled) by WAY_ChainAuras.OpenBreach. Docs/Stage4_Good_Chains_Spec.md.}

WAY_PlayerAlias Property Story Auto
Actor Property PlayerRef Auto
Activator Property SummonFX Auto
{Vanilla SummonTargetFXActivator: the flash each daedra arrives with.}
ActorBase[] Property GateDremora Auto
{The Minor Gate's allied copies of vanilla Dremora, weakest first.}
int[] Property GateDremoraLevel Auto
ActorBase[] Property GateAtronach Auto
{The Minor Gate's allied copies of vanilla flame atronachs, weakest first.}
int[] Property GateAtronachLevel Auto
ActorBase Property BreachLord Auto
{An allied copy of vanilla Conjure Dremora Lord's Dremora Lord.}
Spell Property BeamSpell Auto
{A concentration fire spell along a dragon's fire stream.}
Spell Property RingSpell Auto
{The fire cloak's burn (Target Actor, one second).}
Activator Property BeamSource Auto
{An invisible activator the beam is cast from.}
Form Property FireRing Auto
{Vanilla Flame Cloak's fire on its own.}
Activator Property Portal Auto
{0.23.1: the Minor Gate's ball, placed in the opening of a gate model that is only a frame.}
int Property BreachHours = 5 Auto
int Property BreachEvery = 4 Auto
int Property BreachLordPct = 10 Auto
int Property BreachDremoraPct = 55 Auto
int Property BreachLevelPct = 60 Auto
int Property BreachSpawnMeters = 60 Auto
int Property BreachBeamMeters = 25 Auto
int Property BreachRingMeters = 4 Auto
; this look's numbers (game units; 70 = 1 m)
int Property LookIndex = 0 Auto
{Which look this is (WAY_ChainAuras.BreachLookName), for the log.}
int Property IsCause = 0 Auto
{1: The Cause's gate (its own opening and closing animation).}
int Property Solid = 0 Auto
{1: the model has collision, which the DLL turns off (The Cause's, s6o6t's and Gates Remade's gates).}
int Property ScalePct = 100 Auto
int Property Lift = 0 Auto
{How far above the ground the gate floats (the vanilla ball).}
int Property BeamHeight = 250 Auto
int Property RingHeight = 170 Auto
int Property RingScalePct = 300 Auto
int Property PortalHeight = 0 Auto
int Property PortalScalePct = 0 Auto
{0.23.1: the ball's size in a gate that is only a frame (0: no ball; the gate has its own portal or is the ball).}

bool closed = false
float endAt = 0.0
int most = 30
int ticks = 0
Actor[] daedra
ObjectReference beamFrom
ObjectReference ring
ObjectReference ball ; 0.23.1: the portal in a frame's opening
Actor beamAt
bool beamOff = false ; 0.23.2, Testing page: no beam
bool ringOff = false ; 0.23.2, Testing page: no fire ring
bool paused = false ; 0.23.2: a menu where the game can be saved is open
bool shown = false ; Open is done (OnLoad handles the gate's later loads only)

; Opens until hours in-game hours from now, with at most maxOut daedra out at once. The gate was placed
; disabled: its size and collision are set before it shows.
Function Open(int maxOut)
	most = maxOut
	If most < 1 || most > 30
		most = 30
	EndIf
	daedra = new Actor[30]
	endAt = Utility.GetCurrentGameTime() + BreachHours / 24.0
	SetScale(ScalePct / 100.0)
	If Lift != 0
		MoveTo(self, 0.0, 0.0, Lift as float)
	EndIf
	Enable(PortalScalePct > 0) ; a frame without its own animation fades in
	int n = 0
	While !Is3DLoaded() && n < 30
		Utility.Wait(0.1)
		n += 1
	EndWhile
	NoCollision()
	If IsCause
		PlayAnimation("Open")
	Else
		Debug.SendAnimationEvent(self, "MRh_SpellReady_Event") ; the charged, steadily spinning ball
	EndIf
	If PortalScalePct > 0
		ball = PlaceAtMe(Portal, 1, false, true)
		ball.MoveTo(self, 0.0, 0.0, PortalHeight as float)
		ball.SetScale(PortalScalePct / 100.0)
		ball.Enable(true)
		Debug.SendAnimationEvent(ball, "MRh_SpellReady_Event")
	EndIf
	ring = PlaceAtMe(FireRing, 1, false, true)
	ring.MoveTo(self, 0.0, 0.0, RingHeight as float)
	ring.SetScale(RingScalePct / 100.0)
	If !ringOff
		ring.Enable()
	EndIf
	beamFrom = PlaceAtMe(BeamSource, 1, false, true)
	beamFrom.MoveTo(self, 0.0, 0.0, BeamHeight as float)
	beamFrom.Enable()
	RegisterForMenu("Journal Menu") ; 0.23.2: where saves are made (see OnMenuOpen)
	RegisterForMenu("Sleep/Wait Menu") ; sleeping can save too
	Log("open for " + BreachHours + " in-game hours (" + Story.Auras().BreachLookName(LookIndex) + ", up to " + most + " daedra)")
	shown = true
	RegisterForSingleUpdate(1.0)
EndFunction

; The gate models have collision; the DLL turns it off (no model edits). Again after each load of its 3D,
; when The Cause's gate also opens again (its animation starts closed) or the ball spins up again.
Function NoCollision()
	If Solid && WAY_Native.Loaded()
		WAY_Native.SetNoCollision(self)
	EndIf
EndFunction

Event OnLoad()
	If shown && !closed
		NoCollision()
		If IsCause
			PlayAnimation("Open")
		ElseIf ball
			Debug.SendAnimationEvent(ball, "MRh_SpellReady_Event")
		Else
			Debug.SendAnimationEvent(self, "MRh_SpellReady_Event")
		EndIf
	EndIf
EndEvent

; 0.23.2 (Rusted-1: the game froze while saving with the gate open, right after the beam had first burned an
; enemy): the beam is a concentration spell kept going from an object, which the save may not handle. It stops
; as soon as a menu where the game can be saved opens, and starts again on the next tick after it closes.
Event OnMenuOpen(string menuName)
	If closed
		return
	EndIf
	paused = true
	StopBeam()
EndEvent

Event OnMenuClose(string menuName)
	paused = false
EndEvent

Function StopBeam()
	If beamFrom
		beamFrom.InterruptCast()
	EndIf
	beamAt = None
EndFunction

; 0.23.2, Testing page: no beam or no fire ring, to find what froze saving.
Function SetTest(bool noBeam, bool noRing)
	beamOff = noBeam
	ringOff = noRing
	If beamOff
		StopBeam()
	EndIf
	If ring ; the ring's fire goes with its burn (both could matter)
		If ringOff
			ring.Disable()
		Else
			ring.Enable()
		EndIf
	EndIf
EndFunction

bool Function IsOpen()
	return !closed && endAt > 0.0
EndFunction

; From the MCM: a new maximum for the gate that's open.
Function SetMost(int maxOut)
	If maxOut >= 1 && maxOut <= 30
		most = maxOut
	EndIf
EndFunction

Event OnUpdate()
	If closed
		return
	EndIf
	If Utility.GetCurrentGameTime() >= endAt
		Close("its time is up")
		return
	EndIf
	ticks += 1
	If Is3DLoaded()
		Burn()
		If ticks % BreachEvery == 0 && PlayerRef.GetDistance(self) <= BreachSpawnMeters * 70.0
			Spawn()
		EndIf
	ElseIf beamAt
		StopBeam()
	EndIf
	If !closed
		RegisterForSingleUpdate(1.0)
	EndIf
EndEvent

; The beam and the fire cloak, once a second. Needs WhoAreYou.dll (without it, the daedra still come).
Function Burn()
	If !WAY_Native.Loaded() || paused
		return
	EndIf
	If !ringOff
		Actor[] near = WAY_Native.GetHostilesNear(self, BreachRingMeters * 70.0)
		int i = 0
		While i < near.Length
			RingSpell.Cast(self, near[i])
			i += 1
		EndWhile
	EndIf
	If beamOff
		return
	EndIf
	Actor foe = WAY_Native.NearestHostile(self, BreachBeamMeters * 70.0)
	If foe != beamAt
		If foe
			Log("the beam burns " + foe.GetDisplayName())
		EndIf
		beamAt = foe
	EndIf
	beamFrom.InterruptCast() ; aimed again each second, at where the enemy is now
	If foe
		BeamSpell.Cast(beamFrom, foe)
	EndIf
EndFunction

; One more daedra, unless the maximum are out. One DLL call for everyone's state (each Papyrus call on an
; actor waits for a frame).
Function Spawn()
	int out = 0
	int free = -1
	int[] st
	If WAY_Native.Loaded()
		st = WAY_Native.ArmyStatus(daedra, 1000000.0)
	EndIf
	int i = 0
	While i < daedra.Length
		bool up = false
		If st
			up = st[i] % 4 == 1
		Else
			up = daedra[i] && !daedra[i].IsDead() && !daedra[i].IsDisabled()
		EndIf
		If up
			out += 1
		ElseIf free < 0
			free = i
		EndIf
		i += 1
	EndWhile
	If out >= most || free < 0
		return
	EndIf
	ActorBase who = Kind()
	If !who
		return
	EndIf
	; out of the portal, toward the player, a little to either side
	float a = GetHeadingAngle(PlayerRef) + GetAngleZ() + Utility.RandomFloat(-30.0, 30.0)
	float d = 140.0
	ObjectReference fx = PlaceAtMe(SummonFX, 1, false, true)
	fx.MoveTo(self, d * Math.Sin(a), d * Math.Cos(a), 0.0)
	fx.Enable()
	Utility.Wait(0.33)
	Actor s = fx.PlaceAtMe(who, 1, false, true) as Actor
	If !s
		return
	EndIf
	s.SetAngle(0.0, 0.0, a)
	s.Enable()
	s.SetActorValue("Confidence", 4.0) ; "reckless abandon": foolhardy, never flees
	WAY_SummonedActor w = s as WAY_SummonedActor
	If w
		w.SetLifetime(BreachHours * 3600.0) ; a safety net: they go back when the gate closes
	EndIf
	Story.BoostSummon(s) ; Scamps A / A Mastery and the like
	daedra[free] = s
	Log(s.GetDisplayName() + " comes through (" + (out + 1) + " out)")
EndFunction

; One roll of 100: a Dremora Lord (the first BreachLordPct), a Dremora (the next BreachDremoraPct) or a flame
; atronach (the rest): 10 / 55 / 35. Dremora and atronachs are "mid level": the strongest kind whose level is at
; most BreachLevelPct % of yours.
ActorBase Function Kind()
	int roll = Utility.RandomInt(1, 100)
	If roll <= BreachLordPct && BreachLord
		return BreachLord
	EndIf
	float top = PlayerRef.GetLevel() * BreachLevelPct / 100.0
	If roll <= BreachLordPct + BreachDremoraPct
		return PickByLevel(GateDremora, GateDremoraLevel, top)
	EndIf
	return PickByLevel(GateAtronach, GateAtronachLevel, top)
EndFunction

ActorBase Function PickByLevel(ActorBase[] kinds, int[] levels, float top)
	If !kinds || kinds.Length == 0
		return None
	EndIf
	int i = 0
	While i + 1 < kinds.Length && levels[i + 1] <= top
		i += 1
	EndWhile
	return kinds[i]
EndFunction

; The gate closes: its daedra go back together (each on its own timer), the fire goes out, the gate closes.
Function Close(string why)
	If closed
		return
	EndIf
	closed = true
	UnregisterForUpdate()
	UnregisterForAllMenus()
	int gone = 0
	int i = 0
	While daedra && i < daedra.Length
		WAY_SummonedActor w = daedra[i] as WAY_SummonedActor
		daedra[i] = None
		If w
			w.BanishSoon()
			gone += 1
		EndIf
		i += 1
	EndWhile
	If beamFrom
		beamFrom.InterruptCast()
		beamFrom.Disable()
		beamFrom.Delete()
		beamFrom = None
	EndIf
	If ring
		ring.Disable()
		ring.Delete()
		ring = None
	EndIf
	If ball ; the portal goes out first, then the frame fades
		ball.Disable()
		ball.Delete()
		ball = None
	EndIf
	Log("closed (" + why + "), " + gone + " daedra go back")
	If IsCause && Is3DLoaded()
		PlayAnimation("ForceClosed")
		Utility.Wait(2.0)
	EndIf
	Disable(true)
	Delete()
EndFunction

Function Log(string what)
	If WAY_Native.Loaded()
		WAY_Native.Log("Breach of Oblivion: " + what)
	EndIf
EndFunction
