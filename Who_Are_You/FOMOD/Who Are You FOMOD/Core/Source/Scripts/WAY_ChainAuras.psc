Scriptname WAY_ChainAuras extends ReferenceAlias
{Who Are You? - Stage 4 step 3b build 2a: the Good chains' perks that run on a timer or on the player's
own events (a third script on the player alias, so it has its own timer and registrations). The auras
themselves are cloaks in the perks' abilities; this script does the rest:
- Fire and flame B: in a fight, every 2 s, heal 5 per enemy within 20 m that is on fire
- One with the snow B: a frost atronach when a fight starts
- Heart and soul healing: while casting Restoration, every 2 s, 50% to restore 5 Stamina or Magicka
- Reading the dragon tongue A: Speech experience for every Word of Power learned
- Born to sneak Masteries: a burst of speed / vanishing when you crouch
- The useful lockpick: harder to detect / invisible around picking a lock
- Bending the world B (+ Mastery for allies): thorns while an Alteration armor spell is on you
- Rage against the dead B / Mastery: WAY_UndeadNearGlobal = 1 while a hostile undead is within 5 m
  (the perks' all-around damage reduction checks it; 0.14.1)
WAY_GoodChains.UpdateReactions calls Refresh whenever a perk part is given or the story is reset.}

Actor Property PlayerRef Auto
Spell Property ChainThorns Auto
{15 damage to the attacker (Target Actor).}
Spell Property ChainQuickShadow Auto
{20% faster for 5 s (Self).}
Spell Property ChainVanish Auto
{Invisible for 5 s (Self).}
GlobalVariable Property LockpickingGlobal Auto
{1 while picking a lock and a few seconds after: the lockpick perk's detection entry checks it.}
Keyword Property MagicArmorSpell Auto
Keyword Property MagicDamageFire Auto
GlobalVariable Property UndeadNearGlobal Auto
{1 while a hostile undead is within AuraUndeadMeters (Rage against the dead: less damage of every kind).}
Keyword Property ActorTypeUndead Auto
int Property AuraUndeadMeters = 5 Auto
int Property AuraFireHeal = 5 Auto
int Property AuraFireEvery = 2 Auto
int Property AuraFireMeters = 20 Auto
int Property AuraSoulChance = 50 Auto
int Property AuraSoulRestore = 5 Auto
int Property AuraSoulEvery = 2 Auto
int Property AuraWordXpPct = 25 Auto
int Property AuraVanishEvery = 15 Auto
int Property AuraVanishMeters = 30 Auto
int Property AuraLockAfter = 5 Auto

bool bendB = false
bool bendBM = false
bool fireB = false
bool snowB = false
bool soulA = false
bool tongueA = false
bool sneakAM = false
bool sneakBM = false
bool lockA = false
bool lockAM = false
bool rageB = false
bool rageBM = false
bool ticking = false
bool wasFighting = false
int tick = 0
float lastVanish = -1000.0
Actor lastThornsFrom
float lastThornsTime = 0.0

WAY_GoodChains Function Chains()
	return (self as ReferenceAlias) as WAY_GoodChains
EndFunction

; Which of these perks the player has; (un)registers only what they need.
Function Refresh()
	WAY_GoodChains chains = Chains()
	bendB = chains.Reacts("bendB")
	bendBM = chains.Reacts("bendBM")
	fireB = chains.Reacts("fireB")
	snowB = chains.Reacts("snowB")
	soulA = chains.Reacts("soulA")
	tongueA = chains.Reacts("tongueA")
	sneakAM = chains.Reacts("sneakAM")
	sneakBM = chains.Reacts("sneakBM")
	lockA = chains.Reacts("lockA")
	lockAM = chains.Reacts("lockAM")
	rageB = chains.Reacts("rageB")
	rageBM = chains.Reacts("rageBM")
	If !rageB && !rageBM
		UndeadNearGlobal.SetValue(0.0)
	EndIf
	If tongueA
		RegisterForTrackedStatsEvent()
	Else
		UnregisterForTrackedStatsEvent()
	EndIf
	If lockA || lockAM
		RegisterForMenu("Lockpicking Menu")
	Else
		UnregisterForMenu("Lockpicking Menu")
		LockpickingGlobal.SetValue(0.0)
	EndIf
	If sneakAM || sneakBM
		RegisterForControl("Sneak")
	Else
		UnregisterForControl("Sneak")
	EndIf
	If (fireB || snowB || soulA || rageB || rageBM) && !ticking
		ticking = true
		wasFighting = PlayerRef.IsInCombat()
		RegisterForSingleUpdate(1.0)
	EndIf
EndFunction

; ============================================================ the timer (every second while needed)
Event OnUpdate()
	If !(fireB || snowB || soulA || rageB || rageBM)
		ticking = false
		return
	EndIf
	tick += 1
	bool fighting = PlayerRef.IsInCombat()
	If rageB || rageBM
		UndeadNearGlobal.SetValue(UndeadNear() as float)
	EndIf
	If snowB && fighting && !wasFighting
		WAY_GoodChains chains = Chains()
		chains.SpawnHelper(chains.HelperFrost, PlayerRef) ; One with the snow: a frost atronach joins the fight
	EndIf
	wasFighting = fighting
	If fireB && fighting && tick % AuraFireEvery == 0
		Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, AuraFireMeters * 70.0) ; 70 units = 1 m
		int burning = 0
		int i = 0
		While i < near.Length
			If near[i].HasMagicEffectWithKeyword(MagicDamageFire)
				burning += 1
			EndIf
			i += 1
		EndWhile
		If burning > 0
			PlayerRef.RestoreActorValue("Health", (AuraFireHeal * burning) as float)
		EndIf
	EndIf
	If soulA && tick % AuraSoulEvery == 0 && CastingRestoration() && Utility.RandomInt(1, 100) <= AuraSoulChance
		If PlayerRef.GetActorValuePercentage("Stamina") <= PlayerRef.GetActorValuePercentage("Magicka")
			PlayerRef.RestoreActorValue("Stamina", AuraSoulRestore as float)
		Else
			PlayerRef.RestoreActorValue("Magicka", AuraSoulRestore as float)
		EndIf
	EndIf
	RegisterForSingleUpdate(1.0)
EndEvent

bool Function UndeadNear()
	Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, AuraUndeadMeters * 70.0)
	int i = 0
	While i < near.Length
		If near[i].HasKeyword(ActorTypeUndead)
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

bool Function CastingRestoration()
	If PlayerRef.GetAnimationVariableBool("IsCastingRight") && IsRestoration(PlayerRef.GetEquippedSpell(1))
		return true
	EndIf
	return PlayerRef.GetAnimationVariableBool("IsCastingLeft") && IsRestoration(PlayerRef.GetEquippedSpell(0))
EndFunction

bool Function IsRestoration(Spell s)
	If !s
		return false
	EndIf
	MagicEffect main = s.GetNthEffectMagicEffect(s.GetCostliestEffectIndex())
	return main && main.GetAssociatedSkill() == "Restoration"
EndFunction

; ============================================================ word walls, crouching, lockpicking
Event OnTrackedStatsEvent(string arStatName, int aiStatValue)
	If tongueA && arStatName == "Words Of Power Learned"
		WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
		story.GiveSkillXP(ActorValueInfo.GetActorValueInfoByName("Speechcraft"), AuraWordXpPct as float)
	EndIf
EndEvent

Event OnControlDown(string control)
	If control != "Sneak" || !(sneakAM || sneakBM)
		return
	EndIf
	bool was = PlayerRef.IsSneaking()
	Utility.Wait(0.4)
	If was || !PlayerRef.IsSneaking()
		return ; standing up, or the crouch didn't happen
	EndIf
	If sneakAM
		ChainQuickShadow.Cast(PlayerRef, PlayerRef)
	EndIf
	float now = Utility.GetCurrentRealTime()
	If sneakBM && now - lastVanish >= AuraVanishEvery as float
		lastVanish = now
		ChainVanish.Cast(PlayerRef, PlayerRef)
		Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, AuraVanishMeters * 70.0)
		int i = 0
		While i < near.Length
			near[i].StopCombat() ; they lose track of you
			i += 1
		EndWhile
	EndIf
EndEvent

Event OnMenuOpen(string menuName)
	If lockA
		LockpickingGlobal.SetValue(1.0)
	EndIf
	If lockAM
		ChainVanish.Cast(PlayerRef, PlayerRef) ; time stands still while picking: the 5 s start when you finish
	EndIf
EndEvent

Event OnMenuClose(string menuName)
	If LockpickingGlobal.GetValue() > 0.0
		Utility.Wait(AuraLockAfter as float)
		LockpickingGlobal.SetValue(0.0)
	EndIf
EndEvent

; ============================================================ thorns
Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked)
	If bendB
		Thorns(akAggressor as Actor)
	EndIf
EndEvent

; From WAY_GoodChains.AllyHit (the watcher saw someone hit the player's follower or summon).
Function AllyHit(Actor ally, Actor attacker)
	If bendBM
		Thorns(attacker)
	EndIf
EndFunction

Function Thorns(Actor attacker)
	If !attacker || attacker == PlayerRef || attacker.IsPlayerTeammate() || attacker.IsDead()
		return
	EndIf
	If !PlayerRef.HasMagicEffectWithKeyword(MagicArmorSpell)
		return ; only while an Alteration armor spell (Oakflesh and the like) is on you
	EndIf
	float now = Utility.GetCurrentRealTime()
	If attacker == lastThornsFrom && now - lastThornsTime < 0.5
		return ; one swing can report more than one hit (weapon + enchantment)
	EndIf
	lastThornsFrom = attacker
	lastThornsTime = now
	ChainThorns.Cast(PlayerRef, attacker)
EndFunction
