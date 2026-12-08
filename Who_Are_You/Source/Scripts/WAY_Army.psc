Scriptname WAY_Army extends Quest
{Who Are You? - builds 4e-1 (0.21.0) and 4e-2 (0.22.0): Summon the Legion (Kinship with the dead A Mastery)
and Summon the Swarm (B Mastery). A second script on the creator quest with its own timer (a quest keeps
running through doors and cell changes). One army is out at a time (a story has one Kinship Mastery); the
working lists (u...) point at its properties. It brings the army in waves, has each kind follow the player
with its own follow package out of a fight, hands out targets (every TickSeconds), and sends it back after
Hours in-game hours or when the power is used again.
The Legion fights as one: Rally the Legion switches where, with its commander (big groups and strong enemies,
up to LegionSeekMeters away) or around the player (only enemies within LegionDefendMeters). If the commander
falls, the Legion stays close to the player.
The Swarm hunts in squads of 4 (SwarmSquad), each after its own enemy, the weakest first; bosses and dragons
only when nothing else is left. Its commander stays near the player with his guardians; his aura (a cloak for
movement speed, the DLL for attack speed) lasts while he stands. A fallen soldier (not the commander) has
SwarmRisePct % to rise once more with SwarmRiseHealthPct % of its Health.
0.21.2 (Rusted-1's first Legion test): follow packages instead of slots that turned with the player; Health and
skills from the player on arrival; enemies within AlertMeters of the player are attacked at once.
Docs/Undead_Powers_Design.md.}

WAY_PlayerAlias Property Story Auto
Actor Property PlayerRef Auto
Activator Property SummonFX Auto
{Vanilla SummonTargetFXActivator: the flash each soldier arrives with.}
Spell Property RallyPower Auto
{Rally the Legion: given while the Legion is out (and its commander stands).}
Keyword Property ActorTypeDragon Auto

; ---- the Legion (4e-1)
ActorBase[] Property LegionUnit Auto
{One entry per soldier, in wave order: copies of vanilla's skeleton in fitted armor.}
int[] Property LegionRole Auto
{0 warrior, 1 archer, 2 mage, 3 guardian, 4 commander (the Swarm's too).}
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

; ---- the Swarm (4e-2, 0.22.0)
ActorBase[] Property SwarmUnit Auto
int[] Property SwarmRole Auto
int[] Property SwarmWave Auto
{0 and 1 warriors, 2 archers, 3 mages, 4 the commander and his guardians.}
int[] Property SwarmX Auto
int[] Property SwarmY Auto
int[] Property SwarmSquad Auto
{The squad each soldier hunts with (0-3 warriors, 4-5 archers, 6 mages); -1 the commander and his guardians.}
float Property SwarmHours = 5.0 Auto
float Property SwarmWaveSeconds = 1.5 Auto
float Property SwarmTickSeconds = 2.0 Auto
int Property SwarmSeekMeters = 40 Auto
int Property SwarmDefendMeters = 15 Auto
{The commander (and his guardians once he falls) fight enemies within this of the player.}
int Property SwarmAlertMeters = 25 Auto
int Property SwarmLeashMeters = 60 Auto
int Property SwarmRisePct = 30 Auto
int Property SwarmRiseHealthPct = 50 Auto
int[] Property SwarmHealthPct Auto
int Property SwarmSkillPlus = 15 Auto
int Property SwarmSkillMin = 30 Auto
int Property SwarmAuraMeters = 35 Auto
int Property SwarmAuraPct = 10 Auto

Actor[] unit             ; the soldiers, same slots as the army's Unit list
bool out = false
int wave = 0             ; the next wave to arrive
float endAt = 0.0        ; game time the army goes back
float facing = 0.0       ; the player's facing when the army was called
bool rallyCommander = true
bool fallen = false      ; the commander has fallen
bool fighting = false
Actor target
int commanderAt = -1
int calmTicks = 0
; 0.22.0
int army = 0             ; the army out (or last out): 0 the Legion, 1 the Swarm
string armyName = "Summon the Legion"
string armyNoun = "the Legion"
ActorBase[] uBase
int[] uRole
int[] uWave
int[] uX
int[] uY
int[] uSquad
int[] uHealthPct
float uWaveSeconds = 1.5
float uTickSeconds = 2.0
int uAlert = 25
int uLeash = 50
int uSkillPlus = 30
int uSkillMin = 40
int waves = 4
int squads = 0
bool[] risen             ; the Swarm: this soldier's fall has been dealt with (it rose, or it didn't)
Actor[] squadTarget      ; the Swarm: each squad's enemy

bool Function LegionOut()
	return out && army == 0
EndFunction

bool Function SwarmOut()
	return out && army == 1
EndFunction

; From WAY_PlayerAlias.UsePower(11) / (13), after DailyReady: the first wave comes at once.
Function SummonLegion()
	Summon(0)
EndFunction

Function SummonSwarm()
	Summon(1)
EndFunction

; The working lists point at one army's properties.
Function Load(int which)
	army = which
	If which == 1
		armyName = "Summon the Swarm"
		armyNoun = "the Swarm"
		uBase = SwarmUnit
		uRole = SwarmRole
		uWave = SwarmWave
		uX = SwarmX
		uY = SwarmY
		uSquad = SwarmSquad
		uHealthPct = SwarmHealthPct
		uWaveSeconds = SwarmWaveSeconds
		uTickSeconds = SwarmTickSeconds
		uAlert = SwarmAlertMeters
		uLeash = SwarmLeashMeters
		uSkillPlus = SwarmSkillPlus
		uSkillMin = SwarmSkillMin
	Else
		armyName = "Summon the Legion"
		armyNoun = "the Legion"
		uBase = LegionUnit
		uRole = LegionRole
		uWave = LegionWave
		uX = LegionX
		uY = LegionY
		uSquad = None
		uHealthPct = LegionHealthPct
		uWaveSeconds = LegionWaveSeconds
		uTickSeconds = LegionTickSeconds
		uAlert = LegionAlertMeters
		uLeash = LegionLeashMeters
		uSkillPlus = LegionSkillPlus
		uSkillMin = LegionSkillMin
	EndIf
	waves = 0
	squads = 0
	int i = 0
	While uWave && i < uWave.Length
		If uWave[i] >= waves
			waves = uWave[i] + 1
		EndIf
		If uSquad && i < uSquad.Length && uSquad[i] >= squads
			squads = uSquad[i] + 1
		EndIf
		i += 1
	EndWhile
EndFunction

Function Summon(int which)
	If out
		If army == which
			return
		EndIf
		Dismiss("the other army was called") ; only from the Testing page: a story has one Kinship Mastery
	EndIf
	Load(which)
	out = true
	unit = new Actor[32]
	risen = new bool[32]
	squadTarget = new Actor[16]
	wave = 0
	fallen = false
	fighting = false
	rallyCommander = true
	target = None
	commanderAt = -1
	calmTicks = 0
	facing = PlayerRef.GetAngleZ()
	float hours = LegionHours
	If which == 1
		hours = SwarmHours
	EndIf
	endAt = Utility.GetCurrentGameTime() + hours / 24.0
	If which == 0
		Story.GivePower(RallyPower, true)
	EndIf
	Log("called for " + (hours as int) + " in-game hours")
	RegisterForSingleUpdate(0.1)
EndFunction

Function Log(string s)
	WAY_Native.Log(armyName + ": " + s)
EndFunction

Event OnUpdate()
	If !out
		return
	EndIf
	If !uBase
		Load(army) ; a save from 0.21.x with the Legion out
	EndIf
	If wave < waves
		SpawnWave(wave)
		wave += 1
		If wave < waves
			RegisterForSingleUpdate(uWaveSeconds)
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
		RegisterForSingleUpdate(uTickSeconds)
	EndIf
EndEvent

; One wave: a summoning flash at each soldier's place in the formation, then the soldiers.
Function SpawnWave(int w)
	ObjectReference[] fx = new ObjectReference[16]
	int[] who = new int[16]
	int n = 0
	int i = 0
	While i < uBase.Length && i < unit.Length
		If uWave[i] == w && n < 16
			ObjectReference f = PlayerRef.PlaceAtMe(SummonFX, 1, false, true)
			f.MoveTo(PlayerRef, SlotX(uX[i], uY[i], facing), SlotY(uX[i], uY[i], facing), 0.0)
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
		Actor s = fx[k].PlaceAtMe(uBase[i], 1, false, true) as Actor
		If s
			s.SetAngle(0.0, 0.0, facing)
			s.Enable()
			Strengthen(s, uRole[i], 100)
			Story.BoostSummon(s) ; Kinship A and the like (after Strengthen: its Health boost is a % of the new Health)
			unit[i] = s
			If uRole[i] == 4
				commanderAt = i
				Haste()
			EndIf
		EndIf
		k += 1
	EndWhile
	Log("wave " + (w + 1) + ", " + n + " soldiers")
EndFunction

; 0.21.2: vanilla's skeleton class gives 20 Health and skills near 20 at any level. A soldier gets Health as a
; share of the player's base Health (by role; share % of that for a risen Swarm soldier) and fighting skills
; of the player's level + SkillPlus.
Function Strengthen(Actor s, int role, int share)
	If uHealthPct && role < uHealthPct.Length
		s.SetActorValue("Health", PlayerRef.GetBaseActorValue("Health") * uHealthPct[role] * share / 10000.0)
	EndIf
	float skill = (PlayerRef.GetLevel() + uSkillPlus) as float
	If skill < uSkillMin
		skill = uSkillMin as float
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

; The Swarm commander's attack-speed aura (the DLL; a load resets it, so every tick sends it again).
Function Haste()
	If army == 1 && WAY_Native.Loaded()
		Actor cmd = Commander()
		If !fallen && Alive(cmd)
			WAY_Native.SetArmyHaste(cmd, SwarmAuraMeters as float, SwarmAuraPct as float)
		Else
			WAY_Native.SetArmyHaste(None, 0.0, 0.0)
		EndIf
	EndIf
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

; Every TickSeconds once all the waves are here.
Function Tick()
	If !fallen && commanderAt >= 0 && !Alive(Commander())
		Fall()
	EndIf
	If army == 1
		Rise()
		Haste()
	EndIf
	If CountAlive() == 0
		Dismiss("every soldier has fallen")
		return
	EndIf
	If PlayerRef.IsInCombat() || AnyFighting()
		If !fighting
			fighting = true
			Release()
			Log("into battle")
		EndIf
		If army == 1
			Hunt(SwarmSeekMeters)
		Else
			PickTarget()
		EndIf
	Else
		If fighting
			fighting = false
			target = None
			calmTicks = 0
			FormUp()
			Log("the fight is over, forming up")
		EndIf
		calmTicks += 1
		If calmTicks % 10 == 0
			FormUp() ; now and then, in case a load or a door lost the guardians' places
		EndIf
		bool seen
		If army == 1
			seen = Hunt(uAlert)
		Else
			seen = Alert()
		EndIf
		If !seen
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
	Actor[] foes = WAY_Native.GetHostilesNear(PlayerRef, uAlert * 70.0)
	Actor foe = Pick(foes, true)
	If !foe
		return false
	EndIf
	If foe != target
		Log(foe.GetDisplayName() + " is near, attack (" + foes.Length + " enemies within " + uAlert + " m)")
	EndIf
	target = foe
	bool guards = !fallen && Alive(Commander())
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u) && !(uRole[i] == 3 && guards)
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
			If uRole[i] == 3 && guards
				u.KeepOffsetFromActor(cmd, (uX[i] - uX[commanderAt]) as float, (uY[i] - uY[commanderAt]) as float, 0.0, 0.0, 0.0, 0.0, 150.0, 50.0)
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
		If Alive(u) && !(uRole[i] == 3 && guards)
			u.ClearKeepOffsetFromActor()
		EndIf
		i += 1
	EndWhile
EndFunction

; The Legion in a fight: one target for the whole Legion (the guardians stay with the commander). A new
; target goes to everyone; otherwise only soldiers without a living target get it.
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
		Log("target " + best.GetDisplayName() + " (level " + best.GetLevel() + ", " + foes.Length + " enemies within " + (meters as int) + " m)")
	EndIf
	bool guards = !fallen && Alive(Commander())
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u) && !(uRole[i] == 3 && guards)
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

; The Swarm (0.22.0), in or out of a fight: each squad keeps its enemy while it lives (and stays within half
; as far again); a squad without one takes the enemy the fewest squads hunt, the weakest (lowest Health)
; first, bosses and dragons last, so the squads spread over the enemies before they gang up. The commander
; (and his guardians once he has fallen) fight the nearest enemy within SwarmDefendMeters of the player.
; Returns false when no enemy is within meters.
bool Function Hunt(int meters)
	If !WAY_Native.Loaded()
		return false ; without WhoAreYou.dll they fight on their own
	EndIf
	float reach = meters * 70.0
	Actor[] foes = WAY_Native.GetHostilesNear(PlayerRef, reach)
	If !foes || foes.Length == 0
		return false
	EndIf
	int n = foes.Length
	If n > 64
		n = 64
	EndIf
	int[] load = new int[64]
	bool[] fresh = new bool[16]
	int s = 0
	While s < squads
		Actor t = squadTarget[s]
		If t && (t.IsDead() || t.GetDistance(PlayerRef) > reach * 1.5)
			squadTarget[s] = None
		ElseIf t
			int at = foes.Find(t)
			If at >= 0 && at < n
				load[at] = load[at] + 1
			EndIf
		EndIf
		s += 1
	EndWhile
	s = 0
	While s < squads
		If !squadTarget[s] && SquadAlive(s)
			int k = Weakest(foes, n, load)
			If k >= 0
				squadTarget[s] = foes[k]
				load[k] = load[k] + 1
				fresh[s] = true
				Log("squad " + (s + 1) + " hunts " + foes[k].GetDisplayName() + " (Health " + (foes[k].GetActorValue("Health") as int) + ", " + foes.Length + " enemies within " + meters + " m)")
			EndIf
		EndIf
		s += 1
	EndWhile
	Actor near = Pick(foes, true)
	If near && near.GetDistance(PlayerRef) > SwarmDefendMeters * 70.0
		near = None
	EndIf
	bool guards = !fallen && Alive(Commander())
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u)
			int sq = -1
			If uSquad && i < uSquad.Length
				sq = uSquad[i]
			EndIf
			Actor want = near
			If sq >= 0
				want = squadTarget[sq]
			ElseIf uRole[i] == 3 && guards
				want = None ; the guardians stay by the commander
			EndIf
			If want
				Actor now = u.GetCombatTarget()
				If (sq >= 0 && fresh[sq]) || !now || now.IsDead()
					u.StartCombat(want)
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	return true
EndFunction

bool Function SquadAlive(int s)
	int i = 0
	While unit && uSquad && i < unit.Length && i < uSquad.Length
		If uSquad[i] == s && Alive(unit[i])
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

; The enemy for a squad: the fewest squads on it, then not a boss or dragon, then the lowest Health.
int Function Weakest(Actor[] foes, int n, int[] load)
	int best = -1
	float bestScore = 0.0
	int i = 0
	While i < n
		Actor a = foes[i]
		If a && !a.IsDead()
			float score = load[i] * 100000000.0 + a.GetActorValue("Health")
			If Story.IsBoss(a) || a.HasKeyword(ActorTypeDragon)
				score += 10000000.0
			EndIf
			If best < 0 || score < bestScore
				bestScore = score
				best = i
			EndIf
		EndIf
		i += 1
	EndWhile
	return best
EndFunction

; The Swarm (0.22.0): each fallen soldier but the commander gets one roll to rise once more, weaker, where
; he fell (his body goes).
Function Rise()
	int i = 0
	While unit && risen && i < unit.Length
		Actor u = unit[i]
		If u && u.IsDead() && !risen[i] && uRole[i] != 4
			risen[i] = true
			If Utility.RandomInt(1, 100) <= SwarmRisePct
				u.PlaceAtMe(SummonFX)
				Utility.Wait(0.33)
				Actor s = u.PlaceAtMe(uBase[i], 1, false, true) as Actor
				If s
					s.SetAngle(0.0, 0.0, u.GetAngleZ())
					s.Enable()
					Strengthen(s, uRole[i], SwarmRiseHealthPct)
					Story.BoostSummon(s)
					unit[i] = s
					WAY_SummonedActor w = u as WAY_SummonedActor
					If w
						w.Banish()
					EndIf
					Log(s.GetDisplayName() + " rises again (" + SwarmRiseHealthPct + "% Health)")
				EndIf
			Else
				Log(u.GetDisplayName() + " stays down")
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

; The commander has fallen. The Legion: no more aura or rallying, it stays close to the player. The Swarm:
; his aura ends and his guardians join the fight; the squads hunt on.
Function Fall()
	fallen = true
	target = None
	If army == 1
		Haste()
		Debug.Notification("The Swarm's commander has fallen. His aura is gone.")
		Log("the commander has fallen; his aura is gone")
	Else
		rallyCommander = false
		Story.GivePower(RallyPower, false)
		Debug.Notification("The Legion's commander has fallen. The Legion falls back to you.")
		Log("the commander has fallen; the Legion holds around you")
	EndIf
	Release() ; the guardians too
	If !fighting
		FormUp()
	EndIf
EndFunction

; Out of a fight: a soldier left behind (behind a door, or further than LeashMeters) catches up.
Function CatchUp()
	float leash = uLeash * 70.0
	float a = PlayerRef.GetAngleZ()
	int moved = 0
	int i = 0
	While unit && i < unit.Length
		Actor u = unit[i]
		If Alive(u) && (!u.Is3DLoaded() || u.GetDistance(PlayerRef) > leash)
			u.MoveTo(PlayerRef, SlotX(uX[i], uY[i], a), SlotY(uX[i], uY[i], a), 0.0)
			moved += 1
		EndIf
		i += 1
	EndWhile
	If moved > 0
		Log(moved + " soldiers caught up")
		FormUp()
	EndIf
EndFunction

; From WAY_PlayerAlias.UsePower(12): with the commander, or around the player.
Function ToggleRally()
	If !LegionOut()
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

; The army goes back: its time is up, the power was used again, or Kinship Mastery is gone.
Function Dismiss(string why)
	If !out
		return
	EndIf
	out = false
	UnregisterForUpdate()
	Story.GivePower(RallyPower, false)
	If army == 1 && WAY_Native.Loaded()
		WAY_Native.SetArmyHaste(None, 0.0, 0.0)
	EndIf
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
	Log(armyNoun + " goes back (" + why + "), " + gone + " soldiers")
EndFunction

; From WAY_ChainAuras when a Kinship Mastery is gone: send that army back if it's the one out.
Function DismissArmy(int which, string why)
	If out && army == which
		Dismiss(why)
	EndIf
EndFunction

; Testing page: an army without the daily limit, or send it back.
Function TestLegion()
	If LegionOut()
		Dismiss("sent back from the Testing page")
	Else
		SummonLegion()
	EndIf
EndFunction

Function TestSwarm()
	If SwarmOut()
		Dismiss("sent back from the Testing page")
	Else
		SummonSwarm()
	EndIf
EndFunction

; Testing page: the commander (of the army out) falls.
Function TestCommanderFalls()
	Actor cmd = Commander()
	If out && Alive(cmd)
		cmd.Kill()
	Else
		Debug.Notification("Summon the Legion or the Swarm first (and wait for its commander).")
	EndIf
EndFunction

; Testing page: six Swarm warriors fall, to watch some rise again.
Function TestSwarmFall()
	If !SwarmOut() || wave < waves
		Debug.Notification("Summon the Swarm first (and wait for all its waves).")
		return
	EndIf
	int n = 0
	int i = 0
	While i < unit.Length && n < 6
		If uRole[i] == 0 && Alive(unit[i])
			unit[i].Kill()
			n += 1
		EndIf
		i += 1
	EndWhile
	Log(n + " warriors felled from the Testing page")
EndFunction
