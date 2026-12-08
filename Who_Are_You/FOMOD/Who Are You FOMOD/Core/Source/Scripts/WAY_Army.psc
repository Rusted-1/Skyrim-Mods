Scriptname WAY_Army extends Quest
{Who Are You? - build 4e-1 (0.21.0): Summon the Legion (Kinship with the dead A Mastery). A second script
on the creator quest with its own timer (a quest keeps running through doors and cell changes). It brings
the Legion in waves (warriors, archers, mages, then the commander and his guardians), keeps it in formation
around the player out of a fight, hands out targets in one (every LegionTickSeconds), and sends it back
after LegionHours in-game hours or when the power is used again. Rally the Legion switches where it fights:
with its commander (big groups and strong enemies, up to LegionSeekMeters away) or around the player (only
enemies within LegionDefendMeters). If the commander falls, the Legion stays close to the player.
0.21.2 (Rusted-1's first test): out of a fight each kind follows the player with its own follow package (a
loose group, no slots that turn with the player); soldiers get Health and skills from the player on arrival;
any enemy within LegionAlertMeters is attacked at once, without waiting to be hit.
Docs/Undead_Powers_Design.md.}

WAY_PlayerAlias Property Story Auto
Actor Property PlayerRef Auto
Activator Property SummonFX Auto
{Vanilla SummonTargetFXActivator: the flash each soldier arrives with.}
Spell Property RallyPower Auto
{Rally the Legion: given while the Legion is out (and its commander stands).}
Keyword Property ActorTypeDragon Auto
ActorBase[] Property LegionUnit Auto
{One entry per soldier, in wave order: copies of vanilla's skeleton in fitted armor.}
int[] Property LegionRole Auto
{0 warrior, 1 archer, 2 mage, 3 guardian, 4 commander.}
int[] Property LegionWave Auto
{0 warriors, 1 archers, 2 mages, 3 the commander and his guardians.}
int[] Property LegionX Auto
{Formation slot: units to the player's right (70 units = 1 m).}
int[] Property LegionY Auto
{Formation slot: units in front of the player.}
float Property LegionHours = 5.0 Auto
float Property LegionWaveSeconds = 1.5 Auto
float Property LegionTickSeconds = 2.0 Auto
int Property LegionSeekMeters = 40 Auto
int Property LegionDefendMeters = 20 Auto
int Property LegionFallenMeters = 12 Auto
int Property LegionAlertMeters = 25 Auto
int[] Property LegionHealthPct Auto
{0.21.2: a soldier's Health as % of the player's base Health, by role (warrior, archer, mage, guardian, commander).}
int Property LegionSkillPlus = 30 Auto
{0.21.2: fighting skills = the player's level + this (at least LegionSkillMin, at most 100).}
int Property LegionSkillMin = 40 Auto
int Property LegionGroupMeters = 6 Auto
int Property LegionLeashMeters = 50 Auto

Actor[] unit             ; the soldiers, same slots as LegionUnit
bool out = false
int wave = 0             ; the next wave to arrive (4 = all here)
float endAt = 0.0        ; game time the Legion goes back
float facing = 0.0       ; the player's facing when the Legion was called
bool rallyCommander = true
bool fallen = false      ; the commander has fallen
bool fighting = false
Actor target
int commanderAt = -1
int calmTicks = 0

bool Function LegionOut()
	return out
EndFunction

; From WAY_PlayerAlias.UsePower(11), after DailyReady: the first wave comes at once.
Function SummonLegion()
	If out
		return
	EndIf
	out = true
	unit = new Actor[24]
	wave = 0
	fallen = false
	fighting = false
	rallyCommander = true
	target = None
	commanderAt = -1
	calmTicks = 0
	facing = PlayerRef.GetAngleZ()
	endAt = Utility.GetCurrentGameTime() + LegionHours / 24.0
	Story.GivePower(RallyPower, true)
	WAY_Native.Log("Summon the Legion: called for " + (LegionHours as int) + " in-game hours")
	RegisterForSingleUpdate(0.1)
EndFunction

Event OnUpdate()
	If !out
		return
	EndIf
	If wave <= 3
		SpawnWave(wave)
		wave += 1
		If wave <= 3
			RegisterForSingleUpdate(LegionWaveSeconds)
			return
		EndIf
		FormUp()
	ElseIf Utility.GetCurrentGameTime() >= endAt
		Dismiss("its time is up")
		return
	Else
		Tick()
	EndIf
	If out
		RegisterForSingleUpdate(LegionTickSeconds)
	EndIf
EndEvent

; One wave: a summoning flash at each soldier's place in the formation, then the soldiers.
Function SpawnWave(int w)
	ObjectReference[] fx = new ObjectReference[8]
	int[] who = new int[8]
	int n = 0
	int i = 0
	While i < LegionUnit.Length && i < unit.Length
		If LegionWave[i] == w && n < 8
			ObjectReference f = PlayerRef.PlaceAtMe(SummonFX, 1, false, true)
			f.MoveTo(PlayerRef, SlotX(LegionX[i], LegionY[i], facing), SlotY(LegionX[i], LegionY[i], facing), 0.0)
			f.Enable()
			fx[n] = f
			who[n] = i
			n += 1
		EndIf
		i += 1
	EndWhile
	Utility.Wait(0.33)
	If !out
		return
	EndIf
	int k = 0
	While k < n
		i = who[k]
		Actor s = fx[k].PlaceAtMe(LegionUnit[i], 1, false, true) as Actor
		If s
			s.SetAngle(0.0, 0.0, facing)
			s.Enable()
			Strengthen(s, LegionRole[i])
			Story.BoostSummon(s) ; Kinship A and the like (after Strengthen: its Health boost is a % of the new Health)
			unit[i] = s
			If LegionRole[i] == 4
				commanderAt = i
			EndIf
		EndIf
		k += 1
	EndWhile
	WAY_Native.Log("Summon the Legion: wave " + (w + 1) + ", " + n + " soldiers")
EndFunction

; 0.21.2: vanilla's skeleton class gives 20 Health and skills near 20 at any level. A soldier gets Health as a
; share of the player's base Health (by role) and fighting skills of the player's level + LegionSkillPlus.
Function Strengthen(Actor s, int role)
	If LegionHealthPct && role < LegionHealthPct.Length
		s.SetActorValue("Health", PlayerRef.GetBaseActorValue("Health") * LegionHealthPct[role] / 100.0)
	EndIf
	float skill = (PlayerRef.GetLevel() + LegionSkillPlus) as float
	If skill < LegionSkillMin
		skill = LegionSkillMin as float
	ElseIf skill > 100.0
		skill = 100.0
	EndIf
	s.SetActorValue("OneHanded", skill)
	s.SetActorValue("TwoHanded", skill)
	s.SetActorValue("Marksman", skill)
	s.SetActorValue("Block", skill)
	s.SetActorValue("HeavyArmor", skill)
	s.SetActorValue("LightArmor", skill)
	s.SetActorValue("Destruction", skill)
EndFunction

; A formation slot (x to the right, y forward) turned to facing a.
float Function SlotX(float x, float y, float a)
	return x * Math.Cos(a) + y * Math.Sin(a)
EndFunction

float Function SlotY(float x, float y, float a)
	return y * Math.Cos(a) - x * Math.Sin(a)
EndFunction

bool Function Alive(Actor a)
	return a && !a.IsDead() && !a.IsDisabled()
EndFunction

Actor Function Commander()
	If commanderAt < 0 || !unit
		return None
	EndIf
	return unit[commanderAt]
EndFunction

int Function CountAlive()
	int n = 0
	int i = 0
	While unit && i < unit.Length
		If Alive(unit[i])
			n += 1
		EndIf
		i += 1
	EndWhile
	return n
EndFunction

bool Function AnyFighting()
	int i = 0
	While unit && i < unit.Length
		If Alive(unit[i]) && unit[i].IsInCombat()
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

; Every LegionTickSeconds once all the waves are here.
Function Tick()
	If !fallen && commanderAt >= 0 && !Alive(Commander())
		Fall()
	EndIf
	If CountAlive() == 0
		Dismiss("every soldier has fallen")
		return
	EndIf
	If PlayerRef.IsInCombat() || AnyFighting()
		If !fighting
			fighting = true
			Release()
			WAY_Native.Log("Summon the Legion: into battle")
		EndIf
		PickTarget()
	Else
		If fighting
			fighting = false
			target = None
			calmTicks = 0
			FormUp()
			WAY_Native.Log("Summon the Legion: the fight is over, forming up")
		EndIf
		calmTicks += 1
		If calmTicks % 10 == 0
			FormUp() ; now and then, in case a load or a door lost the guardians' places
		EndIf
		If !Alert()
			CatchUp()
		EndIf
	EndIf
EndFunction

; 0.21.2 (Rusted-1: "One typically has to die or get hit before they do anything"): out of a fight, the
; nearest enemy within LegionAlertMeters of the player is attacked at once by everyone but the guardians.
bool Function Alert()
	If !WAY_Native.Loaded()
		return false
	EndIf
	Actor[] foes = WAY_Native.GetHostilesNear(PlayerRef, LegionAlertMeters * 70.0)
	Actor foe = Pick(foes, true)
	If !foe
		return false
	EndIf
	If foe != target
		WAY_Native.Log("Summon the Legion: " + foe.GetDisplayName() + " is near, attack (" + foes.Length + " enemies within " + LegionAlertMeters + " m)")
	EndIf
	target = foe
	bool guards = !fallen && Alive(Commander())
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u) && !(LegionRole[i] == 3 && guards)
			u.StartCombat(foe)
		EndIf
		i += 1
	EndWhile
	return true
EndFunction

; Out of a fight (0.21.2): each soldier follows the player with his kind's own follow package, as a loose
; group (slots that turned with the player made them walk into each other). Only the guardians keep their
; places, by the commander; once he has fallen they follow the player like the rest.
Function FormUp()
	Actor cmd = Commander()
	bool guards = !fallen && Alive(cmd)
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u)
			If LegionRole[i] == 3 && guards
				u.KeepOffsetFromActor(cmd, (LegionX[i] - LegionX[commanderAt]) as float, (LegionY[i] - LegionY[commanderAt]) as float, 0.0, 0.0, 0.0, 0.0, 150.0, 50.0)
			Else
				u.ClearKeepOffsetFromActor()
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

; Into a fight: everyone leaves the formation, except the guardians, who stay by their commander.
Function Release()
	bool guards = !fallen && Alive(Commander())
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u) && !(LegionRole[i] == 3 && guards)
			u.ClearKeepOffsetFromActor()
		EndIf
		i += 1
	EndWhile
EndFunction

; In a fight: one target for the whole Legion (the guardians stay with the commander). A new target goes
; to everyone; otherwise only soldiers without a living target get it.
Function PickTarget()
	If !WAY_Native.Loaded()
		return ; without WhoAreYou.dll they fight on their own
	EndIf
	float meters = LegionDefendMeters as float
	If fallen
		meters = LegionFallenMeters as float
	ElseIf rallyCommander
		meters = LegionSeekMeters as float
	EndIf
	Actor[] foes = WAY_Native.GetHostilesNear(PlayerRef, meters * 70.0)
	Actor best = Pick(foes, fallen || !rallyCommander)
	If !best
		return
	EndIf
	bool changed = best != target
	If changed
		target = best
		WAY_Native.Log("Summon the Legion: target " + best.GetDisplayName() + " (level " + best.GetLevel() + ", " + foes.Length + " enemies within " + (meters as int) + " m)")
	EndIf
	bool guards = !fallen && Alive(Commander())
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u) && !(LegionRole[i] == 3 && guards)
			Actor now = u.GetCombatTarget()
			If changed || !now || now.IsDead()
				u.StartCombat(best)
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

; Around the player (or once the commander has fallen): the nearest enemy. With the commander: a strong
; enemy first (a boss, a dragon, or anyone at least the player's level; the highest level wins), otherwise
; the biggest group (the enemy with the most others within LegionGroupMeters); the nearer one on a tie.
Actor Function Pick(Actor[] foes, bool nearest)
	Actor best = None
	float bestScore = -1000000.0
	int mine = PlayerRef.GetLevel()
	int i = 0
	While foes && i < foes.Length
		Actor a = foes[i]
		If a && !a.IsDead()
			float score = 0.0 - a.GetDistance(PlayerRef)
			If !nearest
				If Story.IsBoss(a) || a.HasKeyword(ActorTypeDragon) || a.GetLevel() >= mine
					score += 1000000.0 + a.GetLevel() * 1000.0
				Else
					score += GroupSize(a, foes) * 10000.0
				EndIf
			EndIf
			If score > bestScore
				bestScore = score
				best = a
			EndIf
		EndIf
		i += 1
	EndWhile
	return best
EndFunction

int Function GroupSize(Actor a, Actor[] foes)
	float reach = LegionGroupMeters * 70.0
	int n = 0
	int i = 0
	While i < foes.Length
		If foes[i] && !foes[i].IsDead() && foes[i].GetDistance(a) <= reach
			n += 1
		EndIf
		i += 1
	EndWhile
	return n
EndFunction

; The commander has fallen: no more aura or rallying; the Legion stays close to the player.
Function Fall()
	fallen = true
	rallyCommander = false
	target = None
	Story.GivePower(RallyPower, false)
	Debug.Notification("The Legion's commander has fallen. The Legion falls back to you.")
	WAY_Native.Log("Summon the Legion: the commander has fallen; the Legion holds around you")
	Release() ; the guardians too
	If !fighting
		FormUp()
	EndIf
EndFunction

; Out of a fight: a soldier left behind (behind a door, or further than LegionLeashMeters) catches up.
Function CatchUp()
	float leash = LegionLeashMeters * 70.0
	float a = PlayerRef.GetAngleZ()
	int moved = 0
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u) && (!u.Is3DLoaded() || u.GetDistance(PlayerRef) > leash)
			u.MoveTo(PlayerRef, SlotX(LegionX[i], LegionY[i], a), SlotY(LegionX[i], LegionY[i], a), 0.0)
			moved += 1
		EndIf
		i += 1
	EndWhile
	If moved > 0
		WAY_Native.Log("Summon the Legion: " + moved + " soldiers caught up")
		FormUp()
	EndIf
EndFunction

; From WAY_PlayerAlias.UsePower(12): with the commander, or around the player.
Function ToggleRally()
	If !out
		Debug.Notification("The Legion is not here.")
		return
	EndIf
	If fallen
		Debug.Notification("The Legion's commander has fallen: the Legion stays with you.")
		return
	EndIf
	rallyCommander = !rallyCommander
	target = None
	If rallyCommander
		Debug.Notification("The Legion follows its commander into the fight.")
		WAY_Native.Log("Rally the Legion: with the commander")
	Else
		Debug.Notification("The Legion holds around you.")
		WAY_Native.Log("Rally the Legion: around you")
	EndIf
EndFunction

; The Legion goes back: its time is up, the power was used again, or Kinship Mastery is gone.
Function Dismiss(string why)
	If !out
		return
	EndIf
	out = false
	UnregisterForUpdate()
	Story.GivePower(RallyPower, false)
	int gone = 0
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		unit[i] = None
		If Alive(u)
			u.ClearKeepOffsetFromActor()
			gone += 1
		EndIf
		WAY_SummonedActor w = u as WAY_SummonedActor
		If w
			w.Banish()
		EndIf
		i += 1
	EndWhile
	WAY_Native.Log("Summon the Legion: the Legion goes back (" + why + "), " + gone + " soldiers")
EndFunction

; Testing page: the Legion without the daily limit, or send it back.
Function TestLegion()
	If out
		Dismiss("sent back from the Testing page")
	Else
		SummonLegion()
	EndIf
EndFunction

; Testing page: the commander falls.
Function TestCommanderFalls()
	Actor cmd = Commander()
	If out && Alive(cmd)
		cmd.Kill()
	Else
		Debug.Notification("Summon the Legion first (and wait for its commander).")
	EndIf
EndFunction
