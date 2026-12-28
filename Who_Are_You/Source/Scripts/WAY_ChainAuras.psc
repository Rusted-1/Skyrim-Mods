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
Build 2b (0.15.0):
- Kinship with the dead B: in a fight, WAY_UndeadAlliesGlobal = how many undead summons you have (the
  perk's Magicka regeneration checks it), and every 10 s a 10% chance a skeleton rises to help
- The freezing Argonian A / Mastery: drinking a potion you made restores 5 Health, Stamina and Magicka /
  your followers and summons within 10 m get the potion too
- The freezing Argonian B / Mastery: poisons spreading (PoisonHit / PoisonKill, called by WAY_GoodChains)
WAY_GoodChains.UpdateReactions calls Refresh whenever a perk part is given or the story is reset.}

Actor Property PlayerRef Auto
Spell Property ChainThorns Auto
{15 damage to the attacker (Target Actor).}
Spell Property ChainQuickShadow Auto
{20% faster for 5 s (Self).}
Spell Property ChainVanish Auto
{Invisible for 5 s (Self).}
Spell Property ChainHeartBlast Auto
{Build 4b (0.18.0): Second Heart's 500 damage (Target Actor).}
Spell Property ChainHeartSafe Auto
{Second Heart on the player: 5 s a ghost, Magicka regenerating 200% faster for 10 s.}
int Property AuraHeartPct = 10 Auto
int Property AuraMagelightMeters = 10 Auto
{0.24.0: Bending the world A Mastery: enemies this close to a landed Magelight are weakened.}
int Property AuraMagelightPct = 5 Auto
int Property AuraBreathPct = 5 Auto
{East Empire sailor: you hold your breath this much longer.}
int Property AuraLockBreakOpenPct = 5 Auto
{The useful lockpick B: chance a breaking lockpick opens the lock.}
int Property AuraVampireTurnChance = 25 Auto
{0.24.1: A vampire friend B Mastery: the chance a vampire gives up.}
int Property AuraVampireTurnHealth = 50 Auto
int Property AuraVampireTurnMeters = 30 Auto
int Property AuraVampirePersuadePct = 10 Auto
bool Property VampireTestAlways = false Auto
{Testing page: every vampire who can give up does.}
int Property AuraHeartMeters = 10 Auto
Spell Property ChainComeback Auto
{Build 4c (0.19.0): Shocking Comeback on each enemy (stun 5 s, 20 shock/s for 10 s).}
Race[] Property FoxyRaces Auto
{Foxy's small animals (foxes, hares, chickens, goats).}
Keyword Property FleeingAnimalKind Auto
{0.37.0 (Stage 9): WhoAreYou.dll gives this to the DLC's and other mods' animals of Foxy's kinds too.}
Faction Property HelperFaction Auto
{WAY_SummonFaction: allied to the player, like the mod's summons.}
Faction Property ProvokedFaction Auto
{WAY_ProvokedFaction: Foxy's calm leaves a helping animal alone.}
Keyword Property MagicRestoreHealth Auto
EffectShader Property HealShader Auto
{HealFXS: the healing glow on allies the pulse heals (0.19.1).}
Spell Property GateSpell Auto
{Build 4d (0.20.0): Minor Oblivion Gate (Scamps for chores B), given and taken here; its duration perks.}
Activator Property GateActivator Auto
{WAY_MinorGate (0.20.1): the floating ball of conjuration light; its script sends out the daedra.}
int Property GateSeconds = 120 Auto
int Property GateMeters = 3 Auto
int Property GateHeight = 100 Auto
Spell Property LegionPower Auto
{Build 4e-1 (0.21.0): Summon the Legion (Kinship with the dead A Mastery), given and taken here; WAY_Army runs it.}
Spell Property SwarmPower Auto
{Build 4e-2 (0.22.0): Summon the Swarm (Kinship with the dead B Mastery), the same way.}
Spell Property BreachPower Auto
{Build 4f (0.23.0): Breach of Oblivion (Scamps for chores B Mastery), given and taken here.}
int Property BREACH_LOOKS = 5 AutoReadOnly
{The number of gate looks (BreachGate), in the order Automatic tries them: The Cause's Oblivion gate with See
Through Portals' portal (0.23.2), The Cause's, s6o6t Lore's, Oblivion Gates Remade's (each used only when its
plugins are loaded; see LookPlugin) and the Minor Gate's conjuration ball, bigger (always there, last).}
int Property BreachMeters = 8 Auto
int Property BreachMax = 30 Auto
{The MCM setting: the most daedra out at once (the design: 30).}
int[] Property BreachMaxChoices Auto
int Property BreachLook = 0 Auto
{0.23.1, the MCM setting: 0 Automatic (the first installed look), otherwise look BreachLook - 1 while it's installed.}
bool Property BreachLookPicked = false Auto
{0.23.2: the player picked the look in the MCM; until then the installer's choice (InstallLook) counts.}
bool Property BreachTestNoBeam = false Auto
bool Property BreachTestNoRing = false Auto
{0.23.2, Testing page: the Breach without its beam or its fire ring (to find what froze saving).}
int Property AuraFoxyHelp = 10 Auto
int Property AuraFoxyMeters = 20 Auto
int Property AuraFoxyEvery = 10 Auto
int Property AuraComebackPct = 25 Auto
int Property AuraComebackMeters = 10 Auto
int Property AuraComebackEvery = 30 Auto
int Property AuraFireStartHeal = 1 Auto
int Property AuraPulseHeal = 5 Auto
int Property AuraPulseEvery = 5 Auto
int Property AuraPulseMeters = 15 Auto
GlobalVariable Property LockpickingGlobal Auto
{1 while picking a lock and a few seconds after: the lockpick perk's detection entry checks it.}
Keyword Property MagicArmorSpell Auto
Keyword Property MagicDamageFire Auto
GlobalVariable Property UndeadNearGlobal Auto
{1 while a hostile undead is within AuraUndeadMeters (Rage against the dead: less damage of every kind).}
Keyword Property ActorTypeUndead Auto
int Property AuraUndeadMeters = 5 Auto
GlobalVariable Property VampireNearGlobal Auto
{1 while a hostile vampire is within AuraVampireMeters (A vampire friend Mastery: moving faster; 0.16.0).}
Keyword Property VampireKeyword Auto
Faction Property VampireFaction Auto
int Property AuraVampireMeters = 5 Auto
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
ActorBase Property SummonSkeleton Auto
{Kinship with the dead B's skeleton (the mod's summoned skeleton: lasts 30 s).}
GlobalVariable Property UndeadAlliesGlobal Auto
{How many undead summons the player has in a fight (Kinship with the dead B's Magicka regeneration).}
int Property AuraSkeletonEvery = 10 Auto
int Property AuraSkeletonChance = 10 Auto
int Property AuraPotionAllyMeters = 10 Auto
int Property AuraPotionRestore = 5 Auto
int Property AuraPoisonSpreadKill = 5 Auto
int Property AuraPoisonSpreadHit = 10 Auto
int Property AuraPoisonSpreadDeath = 20 Auto
int Property AuraPoisonTimes = 3 Auto
int Property AuraPoisonSeconds = 30 Auto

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
bool lockB = false     ; 0.24.0 (step 5a): a breaking lockpick may open the lock (WhoAreYou.dll)
bool bendAM = false    ; Magelight weakens enemies near where it lands
bool breath = false    ; East Empire sailor: holding your breath longer
bool research = false  ; the Testing page's step 5 research log
bool vampBM = false    ; 0.24.1: A vampire friend B Mastery (vampires giving up)
bool beastsOn = false ; 0.28.0: Conquered wolves, bears or werewolves (the "beside you" globals)
bool sheoOn = false ; 0.32.0: Sheogorath's pact (its random trips and bursts)
float sheoTripAt = 0.0
float sheoBurstAt = 0.0
bool falmerOn = false ; 0.30.0: Conquered Falmer, the 5 s after you hit one (WAY_FalmerHiddenGlobal is up)
float falmerUntil = 0.0
bool pocketsRun = false ; 0.24.18: Pockets and pouches A: running over your limit is slower (WAY_OverLimitGlobal)
Actor[] vampRolled     ; vampires that had their roll this fight
bool rageB = false
bool rageBM = false
bool kinB = false
bool rageA = false    ; 0.16.0: attacking faster while a hostile undead is near (WhoAreYou.dll)
bool rageAM = false   ; ...and moving faster (WAY_UndeadNearGlobal)
bool vampAM = false   ; the same against vampires (WAY_VampireNearGlobal)
bool argA = false
bool argAM = false
bool argPoison = false   ; The freezing Argonian B or its Mastery (poisons spread)
bool starHeart = false   ; 0.18.0: The shooting star A or B Mastery (Second Heart)
float heartAt = -10.0    ; when the Second Heart last beat (game days)
bool foxyHelp = false    ; build 4c (0.19.0): Foxy's small animals may fight beside you
bool healPulse = false   ; Heart and soul healing's pulse
bool comeback = false    ; Struck by lightning's Shocking Comeback
bool fireTouch = false   ; Fire and flame: burning enemies heal you
float comebackAt = -1000.0
float lastHealing = -1000.0
float pulseAt = -1000.0  ; 0.19.1: when the healing pulse last went out
bool scampsB = false     ; build 4d (0.20.0): Minor Oblivion Gate
bool scampsBM = false    ; ...two at once
ObjectReference[] gateRef ; the open gates (WAY_MinorGate), 2 at most
bool kinAM = false       ; build 4e-1 (0.21.0): Summon the Legion
bool kinBM = false       ; build 4e-2 (0.22.0): Summon the Swarm
ObjectReference breachRef ; build 4f (0.23.0): the open Breach of Oblivion (WAY_Breach)
Actor[] foxyRolled       ; animals that had their roll this fight
bool[] foxyHelping
float[] foxyOld          ; their Aggression, Confidence, Assistance before (3 per animal)
Potion[] armed           ; the poison on the left (0) / right (1) weapon, as last seen (0.15.2)
bool ticking = false
bool wasFighting = false
int tick = 0
float lastVanish = -1000.0
Actor lastThornsFrom
float lastThornsTime = 0.0
; who was last poisoned by the player, with what and when (a small ring: The freezing Argonian B)
Actor[] poisonedWho
Potion[] poisonedWith
float[] poisonedAt
int poisonedNext = 0

; 0.38.0: the balance numbers (Tools/balance.json) again on every load (WAY_PlayerAlias.OnPlayerLoadGame): a save
; keeps the property values it was made with (Tools/build_plugins.LIVE_PROPS)
Function LoadBalance()
	AuraHeartPct = WAY_Balance.AuraHeartPct()
	AuraMagelightPct = WAY_Balance.AuraMagelightPct()
	AuraBreathPct = WAY_Balance.AuraBreathPct()
	AuraLockBreakOpenPct = WAY_Balance.AuraLockBreakOpenPct()
	AuraVampirePersuadePct = WAY_Balance.AuraVampirePersuadePct()
	AuraFoxyHelp = WAY_Balance.AuraFoxyHelp()
	AuraComebackPct = WAY_Balance.AuraComebackPct()
	AuraSoulChance = WAY_Balance.AuraSoulChance()
	AuraSkeletonChance = WAY_Balance.AuraSkeletonChance()
	AuraWordXpPct = WAY_Balance.AuraWordXpPct()
EndFunction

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
	lockB = chains.Reacts("lockB")
	bendAM = chains.Reacts("bendAM")
	vampBM = chains.Reacts("vampBM")
	If lockB
		WAY_Native.SetLockBreakOpen(AuraLockBreakOpenPct as float)
	Else
		WAY_Native.SetLockBreakOpen(0.0)
	EndIf
	If lockB
		RegisterForModEvent("WAY_LockLucky", "OnLockLucky")
	EndIf
	WAY_Native.SetResearchLog(research) ; the Testing page's switch, sent again after a load
	rageB = chains.Reacts("rageB")
	rageBM = chains.Reacts("rageBM")
	kinB = chains.Reacts("kinB")
	rageA = chains.Reacts("rageA")
	rageAM = chains.Reacts("rageAM")
	vampAM = chains.Reacts("vampAM")
	argA = chains.Reacts("argA")
	argAM = chains.Reacts("argAM")
	argPoison = chains.Reacts("argB") || chains.Reacts("argBM")
	starHeart = chains.Reacts("starAM") || chains.Reacts("starBM")
	If !starHeart
		heartAt = -10.0 ; a Reset (or no part) starts the day fresh
	EndIf
	WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
	pocketsRun = story.PocketsOverMode() == 2
	beastsOn = story.BeastsOn()
	sheoOn = story.StartOn("sheogorath")
	If !beastsOn
		BeastsBeside(false)
	EndIf
	If !pocketsRun
		SetOverLimit(false)
	EndIf
	foxyHelp = story.StartOn("small_animals_help")
	healPulse = story.StartOn("heal_pulse")
	comeback = story.StartOn("shocking_comeback")
	fireTouch = story.StartOn("fire_touch")
	breath = story.StartOn("hold_breath")
	If !foxyHelp
		FoxyRelease()
	EndIf
	scampsB = chains.Reacts("scampsB")
	scampsBM = chains.Reacts("scampsBM")
	story.GivePower(GateSpell, scampsB)
	If !scampsB
		CloseGate(0)
		CloseGate(1)
	ElseIf !scampsBM
		CloseGate(1)
	EndIf
	story.GivePower(BreachPower, scampsBM)
	If !scampsBM
		CloseBreach("Scamps Mastery is gone")
	EndIf
	kinAM = chains.Reacts("kinAM")
	story.GivePower(LegionPower, kinAM)
	If !kinAM
		(GetOwningQuest() as WAY_Army).DismissArmy(0, "Kinship Mastery is gone")
	EndIf
	kinBM = chains.Reacts("kinBM")
	story.GivePower(SwarmPower, kinBM)
	If !kinBM
		(GetOwningQuest() as WAY_Army).DismissArmy(1, "Kinship Mastery is gone")
	EndIf
	((self as ReferenceAlias) as WAY_PlayerAlias).SetChainPowers(chains.Reacts("ghostA"), chains.Reacts("snowBM"), chains.Reacts("tongueBM"))
	If !WatchUndead()
		UndeadNearGlobal.SetValue(0.0)
		WAY_Native.SetFoeNear("undead", false)
	EndIf
	If !vampAM
		VampireNearGlobal.SetValue(0.0)
		WAY_Native.SetFoeNear("vampire", false)
	EndIf
	If !kinB
		UndeadAlliesGlobal.SetValue(0.0)
	EndIf
	If tongueA || chains.HasMoment("good_reading_the_dragon_tongue") ; 1.0.2: the starting bonus too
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
	If (fireB || snowB || soulA || WatchUndead() || vampAM || kinB || starHeart || foxyHelp || healPulse || comeback || fireTouch || bendAM || breath || vampBM || pocketsRun || beastsOn || falmerOn || sheoOn) && !ticking
		ticking = true
		wasFighting = PlayerRef.IsInCombat()
		RegisterForSingleUpdate(1.0)
	EndIf
EndFunction

; ============================================================ the timer (every second while needed)
Event OnUpdate()
	If !(fireB || snowB || soulA || WatchUndead() || vampAM || kinB || starHeart || foxyHelp || healPulse || comeback || fireTouch || bendAM || breath || vampBM || pocketsRun || beastsOn || falmerOn || sheoOn)
		ticking = false
		return
	EndIf
	tick += 1
	bool fighting = PlayerRef.IsInCombat()
	If pocketsRun
		SetOverLimit(WAY_Native.PlayerReallyOver())
	EndIf
	If beastsOn
		BeastsBeside(fighting)
	EndIf
	If falmerOn
		FalmerTick()
	EndIf
	If sheoOn
		SheoTick()
	EndIf
	If WatchUndead()
		bool undeadNear = UndeadNear()
		UndeadNearGlobal.SetValue(undeadNear as float)
		WAY_Native.SetFoeNear("undead", undeadNear)
	EndIf
	If vampAM
		bool vampireNear = VampireNear()
		VampireNearGlobal.SetValue(vampireNear as float)
		WAY_Native.SetFoeNear("vampire", vampireNear)
	EndIf
	If snowB && fighting && !wasFighting
		WAY_GoodChains chains = Chains()
		chains.SpawnHelper(chains.HelperFrost, PlayerRef) ; One with the snow: a frost atronach joins the fight
	EndIf
	If foxyHelp
		If fighting && (!wasFighting || tick % AuraFoxyEvery == 0)
			FoxyRoll() ; Foxy: small animals may join the fight
		ElseIf !fighting && wasFighting
			FoxyRelease()
		EndIf
	EndIf
	wasFighting = fighting
	If kinB
		int undead = 0
		If fighting
			undead = UndeadAllies()
		EndIf
		UndeadAlliesGlobal.SetValue(undead as float)
		If fighting && tick % AuraSkeletonEvery == 0 && Utility.RandomInt(1, 100) <= AuraSkeletonChance
			Chains().SpawnHelper(SummonSkeleton, PlayerRef) ; Kinship with the dead: a skeleton rises to help
		EndIf
	EndIf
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
	If fireTouch && fighting
		int burningNow = BurningNear()
		If burningNow > 0
			PlayerRef.RestoreActorValue("Health", (AuraFireStartHeal * burningNow) as float) ; Fire and flame (0.19.0)
		EndIf
	EndIf
	If healPulse
		HealPulse()
	EndIf
	If comeback
		CheckComeback()
	EndIf
	If starHeart
		CheckHeart() ; damage over time doesn't send a hit
	EndIf
	If bendAM
		MarkMagelightFoes()
	EndIf
	If vampBM
		If fighting
			VampireTurn()
		ElseIf vampRolled && vampRolled[0]
			vampRolled = new Actor[16] ; the fight is over: new rolls next fight
		EndIf
	EndIf
	If breath && PlayerRef.IsSwimming()
		WAY_Native.StretchBreath(AuraBreathPct as float)
	EndIf
	RegisterForSingleUpdate(1.0)
EndEvent

; 0.24.0: Bending the world A Mastery. Every second, enemies near one of your landed Magelights get a 2 s mark;
; the perk makes marked enemies deal you less damage and take more from you.
Function MarkMagelightFoes()
	If !WAY_Native.Loaded()
		return
	EndIf
	Actor[] foes = WAY_Native.MagelightFoes(AuraMagelightMeters * 70.0) ; 70 units = 1 m
	Spell mark = Chains().MagelightMark
	int i = 0
	While i < foes.Length
		mark.Cast(PlayerRef, foes[i])
		i += 1
	EndWhile
	If foes.Length > 0 && research
		WAY_Native.Log("Magelight: " + foes.Length + " enemies weakened")
	EndIf
EndFunction

; 0.24.1: A vampire friend B Mastery. Each hostile vampire of the opposite sex within reach (not a boss, not
; essential) gets one roll when it first falls below AuraVampireTurnHealth % Health: it may give up
; (WAY_VampireGiftEffect does the rest: stop fighting, walk up after the fight, a gift, leave).
Function VampireTurn()
	If !WAY_Native.Loaded()
		return
	EndIf
	If !vampRolled
		vampRolled = new Actor[16]
	EndIf
	Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, AuraVampireTurnMeters * 70.0)
	int sex = PlayerRef.GetActorBase().GetSex()
	WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
	int i = 0
	While i < near.Length
		Actor v = near[i]
		If (v.HasKeyword(VampireKeyword) || v.IsInFaction(VampireFaction)) && vampRolled.Find(v) < 0 && v.GetActorValuePercentage("Health") < AuraVampireTurnHealth / 100.0
			int slot = vampRolled.Find(None)
			If slot >= 0
				vampRolled[slot] = v
			EndIf
			If v.GetLeveledActorBase().GetSex() != sex && !v.IsEssential() && !story.IsBoss(v)
				int roll = Utility.RandomInt(1, 100)
				If VampireTestAlways || roll <= AuraVampireTurnChance
					Chains().VampireGift.Cast(PlayerRef, v)
				EndIf
				WAY_Native.Log("A vampire friend: " + v.GetDisplayName() + " rolled " + roll + " (gives up at " + AuraVampireTurnChance + " or less)")
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

; 0.24.18: Pockets and pouches A / A Mastery. WAY_OverLimitGlobal (by its permanent ID) switches the hidden
; slowdown on the parts' abilities while the player is really over their limit (the game's own answer).
Function SetOverLimit(bool over)
	GlobalVariable g = Game.GetFormFromFile(0x000C47, "WhoAreYou.esp") as GlobalVariable
	If g && (g.GetValue() >= 1.0) != over
		g.SetValue(over as float)
		If research
			WAY_Native.Log("Pockets: really over your limit: " + over)
		EndIf
	EndIf
EndFunction

; The useful lockpick B: WhoAreYou.dll opened the lock when a lockpick broke.
Event OnLockLucky(string eventName, string strArg, float numArg, Form sender)
	Debug.Notification("The pick snapped, and the lock gave way with it.")
EndEvent

; The Testing page's step 5 research log.
Function SetResearch(bool on)
	research = on
	WAY_Native.SetResearchLog(on)
	If on
		WAY_Native.Log("Research: log on (step 5)")
	EndIf
EndFunction

bool Function ResearchOn()
	return research
EndFunction

; Research: does shooting a crossbow count as a bow shot? (Arrow through the window, step 5d)
Event OnPlayerBowShot(Weapon akWeapon, Ammo akAmmo, float afPower, bool abSunGazing)
	If research
		WAY_Native.Log("Research: bow shot with " + akWeapon.GetName() + " (weapon type " + akWeapon.GetWeaponType() + "), " + akAmmo.GetName() + ", power " + afPower)
	EndIf
EndEvent

; Rage against the dead: every part but the first Mastery's heal needs to know if a hostile undead is near.
bool Function WatchUndead()
	return rageA || rageAM || rageB || rageBM
EndFunction

bool Function VampireNear()
	Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, AuraVampireMeters * 70.0)
	int i = 0
	While i < near.Length
		If near[i].HasKeyword(VampireKeyword) || near[i].IsInFaction(VampireFaction)
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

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

; The player's undead summons and raised dead (Kinship with the dead B).
int Function UndeadAllies()
	Actor[] mine = WAY_Native.GetPlayerSummons()
	int n = 0
	int i = 0
	While i < mine.Length
		If mine[i] && (mine[i].HasKeyword(ActorTypeUndead) || mine[i].IsDead()) ; IsDead: a raised corpse
			n += 1
		EndIf
		i += 1
	EndWhile
	return n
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
	If arStatName == "Words Of Power Learned"
		LearnedWord()
	EndIf
EndEvent

; Reading the dragon tongue: Speech experience for a Word of Power, in % of a level. The first perk's number
; replaces the starting bonus's (the design: 5x), it isn't added to it. (1.0.2: the starting bonus)
Function LearnedWord()
	int pct = 0
	If Chains().Reacts("tongueA")
		pct = AuraWordXpPct
	ElseIf Chains().HasMoment("good_reading_the_dragon_tongue")
		pct = WAY_Balance.good_reading_the_dragon_tongue__word_xp()
	EndIf
	If pct > 0
		WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
		story.GiveSkillXP(ActorValueInfo.GetActorValueInfoByName("Speechcraft"), pct as float)
		WAY_Native.Log("Word of Power learned: Speech experience, " + pct + "% of a level")
	EndIf
EndFunction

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

; ============================================================ potions (The freezing Argonian A)
Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
	Potion p = akBaseObject as Potion
	If p && p.IsPoison() && argPoison
		Utility.Wait(0.1) ; the poison is on the weapon once you're back in the game
		ArmedNow()
		WAY_Native.Log("Poison applied: " + p.GetName() + " (right: " + armed[1] + ", left: " + armed[0] + ")")
		return
	EndIf
	If !(argA || argAM) || !p || p.IsFood() || p.IsPoison()
		return
	EndIf
	If Math.LogicalAnd(p.GetFormID(), -16777216) != -16777216
		return ; only potions you made (the game gives those FormIDs starting with FF)
	EndIf
	If argA
		PlayerRef.RestoreActorValue("Health", AuraPotionRestore as float)
		PlayerRef.RestoreActorValue("Stamina", AuraPotionRestore as float)
		PlayerRef.RestoreActorValue("Magicka", AuraPotionRestore as float)
	EndIf
	If argAM
		Actor[] allies = WAY_Native.GetAlliesNear(PlayerRef, AuraPotionAllyMeters * 70.0)
		int i = 0
		While i < allies.Length
			WAY_Native.CastPotion(p, PlayerRef, allies[i], 1.0)
			i += 1
		EndWhile
	EndIf
EndEvent

; ============================================================ poisons (The freezing Argonian B / Mastery)
; From WAY_GoodChains.PlayerHit: the player hit target with source. A poison hit is either the poison
; itself as the source, or a weapon that still has a poison on it. plague = the Mastery.
Function PoisonHit(Actor target, Form source, bool plague)
	Potion p = source as Potion
	string how = "source"
	If p && !p.IsPoison()
		p = None
	EndIf
	Weapon w = source as Weapon
	If !p && w
		If !armed
			ArmedNow()
		EndIf
		int hand = 1
		If PlayerRef.GetEquippedWeapon(false) != w && PlayerRef.GetEquippedWeapon(true) == w
			hand = 0
		EndIf
		p = WornObject.GetPoison(PlayerRef, hand, 0)
		how = "still on the weapon"
		If !p && armed[hand]
			p = armed[hand] ; it was on the weapon before this hit: this hit used it up
			how = "used up by this hit"
		EndIf
		If !p
			p = WAY_Native.GetPlayerPoisonOn(target, 1.5) ; its effect just landed on them
			how = "on the target"
		EndIf
		armed[hand] = WornObject.GetPoison(PlayerRef, hand, 0)
	EndIf
	If !p || !target || target.IsDead()
		return
	EndIf
	WAY_Native.Log("Poisoned hit (" + how + "): " + p.GetName() + " on " + target.GetDisplayName())
	float now = Utility.GetCurrentRealTime()
	bool echo = JustPoisoned(target, now) ; the same hit seen twice, or our own spread coming back
	NotePoisoned(target, p, now)
	If !plague || echo
		return
	EndIf
	WAY_Native.Log("The Plague: " + p.GetName() + " on " + target.GetDisplayName())
	If AuraPoisonTimes > 1
		WAY_Native.CastPotion(p, PlayerRef, target, (AuraPoisonTimes - 1) as float) ; three times as hard in all
	EndIf
	Spread(p, target, AuraPoisonSpreadHit, AuraPoisonTimes as float)
EndFunction

; From WAY_GoodChains.KillReact: victim died; if the player poisoned them lately, the poison spreads.
Function PoisonKill(Actor victim, bool plague)
	Potion p = None
	int k = -1
	If poisonedWho
		k = poisonedWho.Find(victim)
	EndIf
	If k >= 0 && Utility.GetCurrentRealTime() - poisonedAt[k] <= AuraPoisonSeconds as float
		p = poisonedWith[k]
		poisonedWho[k] = None
	Else
		p = WAY_Native.GetPlayerPoisonOn(victim, AuraPoisonSeconds as float) ; still working on them as they die
	EndIf
	If !p
		return
	EndIf
	WAY_Native.Log("Poison spreads from " + victim.GetDisplayName() + ": " + p.GetName())
	If plague
		Spread(p, victim, AuraPoisonSpreadDeath, AuraPoisonTimes as float)
	Else
		Spread(p, victim, AuraPoisonSpreadKill, 1.0)
	EndIf
EndFunction

Function Spread(Potion p, Actor from, int meters, float strength)
	Actor[] near = WAY_Native.GetHostilesNear(from, meters * 70.0)
	float now = Utility.GetCurrentRealTime()
	int i = 0
	While i < near.Length
		If near[i] != from && !near[i].IsDead()
			NotePoisoned(near[i], p, now) ; also marks the hit this cast makes as ours (no spreading again)
			WAY_Native.CastPotion(p, PlayerRef, near[i], strength)
		EndIf
		i += 1
	EndWhile
EndFunction

bool Function JustPoisoned(Actor a, float now)
	int k = -1
	If poisonedWho
		k = poisonedWho.Find(a)
	EndIf
	return k >= 0 && now - poisonedAt[k] < 1.5
EndFunction

; What poison each weapon has on it right now.
Function ArmedNow()
	If !armed
		armed = new Potion[2]
	EndIf
	armed[0] = WornObject.GetPoison(PlayerRef, 0, 0)
	armed[1] = WornObject.GetPoison(PlayerRef, 1, 0)
EndFunction

Function NotePoisoned(Actor a, Potion p, float now)
	If !poisonedWho
		poisonedWho = new Actor[16]
		poisonedWith = new Potion[16]
		poisonedAt = new float[16]
	EndIf
	int k = poisonedWho.Find(a)
	If k < 0
		k = poisonedNext
		poisonedNext = (poisonedNext + 1) % 16
	EndIf
	poisonedWho[k] = a
	poisonedWith[k] = p
	poisonedAt[k] = now
EndFunction

; ============================================================ thorns
Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked)
	If bendB
		Thorns(akAggressor as Actor)
	EndIf
	If comeback
		CheckComeback()
	EndIf
	If starHeart
		CheckHeart()
	EndIf
EndEvent

; ============================================================ Second Heart (0.18.0)
; The shooting star's Masteries: at AuraHeartPct % Health or less, once a day (the Testing page's
; once-a-day switch counts here too): ChainHeartBlast on every enemy within AuraHeartMeters, and
; ChainHeartSafe on the player (WAY_SecondHeartEffect: a ghost for 5 s; Magicka regenerating faster).
Function CheckHeart()
	If PlayerRef.IsDead() || PlayerRef.GetActorValuePercentage("Health") > AuraHeartPct / 100.0
		return
	EndIf
	float now = Utility.GetCurrentGameTime()
	If now - heartAt < 1.0 && !((self as ReferenceAlias) as WAY_PlayerAlias).TestNoDaily()
		return
	EndIf
	heartAt = now
	ChainHeartSafe.Cast(PlayerRef, PlayerRef)
	int hit = 0
	If WAY_Native.Loaded()
		Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, AuraHeartMeters * 70.0)
		int i = 0
		While i < near.Length
			If near[i] && !near[i].IsDead()
				ChainHeartBlast.Cast(PlayerRef, near[i])
				hit += 1
			EndIf
			i += 1
		EndWhile
		WAY_Native.Log("Second Heart: " + hit + " enemies hit")
	EndIf
	Debug.Notification("Your second heart beats.")
EndFunction

; ============================================================ build 4c (0.19.0)
int Function BurningNear()
	Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, AuraFireMeters * 70.0)
	int burning = 0
	int i = 0
	While i < near.Length
		If near[i].HasMagicEffectWithKeyword(MagicDamageFire)
			burning += 1
		EndIf
		i += 1
	EndWhile
	return burning
EndFunction

; Heart and soul healing: while the player casts a healing spell and AuraPulseEvery s after, every
; AuraPulseEvery s, followers and summons within AuraPulseMeters heal AuraPulseHeal.
Function HealPulse()
	float now = Utility.GetCurrentRealTime()
	If now < lastHealing || now < pulseAt
		lastHealing = -1000.0 ; the real-time clock starts again at 0 after a load
		pulseAt = -1000.0
	EndIf
	If CastingHealing()
		lastHealing = now
	EndIf
	; 0.19.1: the first pulse goes out as soon as you heal, then every AuraPulseEvery s (the timer ticks about
	; once a second, hence the half-second slack)
	If now - lastHealing > AuraPulseEvery as float || now - pulseAt < AuraPulseEvery as float - 0.5
		return
	EndIf
	pulseAt = now
	Actor[] allies = WAY_Native.GetAlliesNear(PlayerRef, AuraPulseMeters * 70.0)
	int healed = 0
	int i = 0
	While i < allies.Length
		If allies[i] && !allies[i].IsDead()
			allies[i].RestoreActorValue("Health", AuraPulseHeal as float)
			If HealShader
				HealShader.Play(allies[i], 1.5)
			EndIf
			healed += 1
		EndIf
		i += 1
	EndWhile
	WAY_Native.Log("Healing pulse: allies healed: " + healed + " (" + AuraPulseHeal + " Health each)")
EndFunction

; 0.19.1: a quick healing spell (Fast Healing, Heal Other) is often over before the next tick looks at
; the casting animation, so the cast itself starts the pulse too.
Event OnSpellCast(Form akSpell)
	If healPulse && IsHealing(akSpell as Spell)
		lastHealing = Utility.GetCurrentRealTime()
	EndIf
EndEvent

bool Function CastingHealing()
	If PlayerRef.GetAnimationVariableBool("IsCastingRight") && IsHealing(PlayerRef.GetEquippedSpell(1))
		return true
	EndIf
	return PlayerRef.GetAnimationVariableBool("IsCastingLeft") && IsHealing(PlayerRef.GetEquippedSpell(0))
EndFunction

bool Function IsHealing(Spell s)
	If !s
		return false
	EndIf
	MagicEffect main = s.GetNthEffectMagicEffect(s.GetCostliestEffectIndex())
	return main && main.HasKeyword(MagicRestoreHealth)
EndFunction

; Struck by lightning: below AuraComebackPct % Health, with enemies within AuraComebackMeters, at most
; every AuraComebackEvery real seconds.
Function CheckComeback()
	If PlayerRef.IsDead() || PlayerRef.GetActorValuePercentage("Health") >= AuraComebackPct / 100.0 || !WAY_Native.Loaded()
		return
	EndIf
	float now = Utility.GetCurrentRealTime()
	If now >= comebackAt && now - comebackAt < AuraComebackEvery as float
		return
	EndIf
	Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, AuraComebackMeters * 70.0)
	If near.Length == 0
		return
	EndIf
	comebackAt = now
	int i = 0
	While i < near.Length
		ChainComeback.Cast(PlayerRef, near[i])
		i += 1
	EndWhile
	Debug.Notification("Shocking Comeback!")
	WAY_Native.Log("Shocking Comeback: " + near.Length + " enemies")
EndFunction

Function TestComeback()
	float target = PlayerRef.GetActorValue("Health") / PlayerRef.GetActorValuePercentage("Health") * 0.2
	float now = PlayerRef.GetActorValue("Health")
	If now > target
		PlayerRef.DamageActorValue("Health", now - target)
	EndIf
	If comeback
		CheckComeback()
	Else
		Debug.Notification("Shocking Comeback needs the Good moment Struck by lightning.")
	EndIf
EndFunction

; Foxy: each small animal within AuraFoxyMeters gets one roll per fight; AuraFoxyHelp % join it.
; ============================================================ Stage 6c (0.32.0)
; Sheogorath's pact: a trip about every 1 to 3 days (it waits until it's safe) and a burst about once a day, at
; random game times. The first ones are picked when the pact starts.
Function SheoTick()
	WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
	float now = Utility.GetCurrentGameTime()
	If sheoTripAt <= 0.0 || sheoTripAt > now + 3.0
		sheoTripAt = now + Utility.RandomFloat(1.0, 3.0)
	EndIf
	If sheoBurstAt <= 0.0 || sheoBurstAt > now + 1.5
		sheoBurstAt = now + Utility.RandomFloat(0.5, 1.5)
	EndIf
	If now >= sheoBurstAt && !Utility.IsInMenuMode()
		sheoBurstAt = now + Utility.RandomFloat(0.5, 1.5)
		story.SheogorathBurst()
	EndIf
	If now >= sheoTripAt && story.SheogorathSafe()
		sheoTripAt = now + Utility.RandomFloat(1.0, 3.0)
		story.SheogorathTeleport()
	EndIf
EndFunction

; ============================================================ Stage 5 build 5e (0.30.0)
; Conquered Falmer: for 5 seconds after you hit a Falmer (each hit starts them again), the Falmer can't detect you
; while you sneak (the perk reads WAY_FalmerHiddenGlobal). The timer takes it down again.
GlobalVariable Function FalmerHidden()
	return Game.GetFormFromFile(0x000C6E, "WhoAreYou.esp") as GlobalVariable ; WAY_FalmerHiddenGlobal
EndFunction

Function FalmerHit()
	GlobalVariable hidden = FalmerHidden()
	If !hidden
		return
	EndIf
	If !falmerOn
		WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
		story.ConquerLog("Falmer: they lose track of you for 5 s")
	EndIf
	falmerUntil = Utility.GetCurrentRealTime() + 5.0
	falmerOn = true
	hidden.SetValue(1.0)
	If !ticking
		ticking = true
		wasFighting = PlayerRef.IsInCombat()
		RegisterForSingleUpdate(1.0)
	EndIf
EndFunction

; Every second while it's up. A load restarts the real-time clock, so a time far ahead also ends it.
Function FalmerTick()
	float left = falmerUntil - Utility.GetCurrentRealTime()
	If left <= 0.0 || left > 5.0
		falmerOn = false
		falmerUntil = 0.0
		GlobalVariable hidden = FalmerHidden()
		If hidden
			hidden.SetValue(0.0)
		EndIf
		WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
		story.ConquerLog("Falmer: they can find you again")
	EndIf
EndFunction

; ============================================================ Stage 5 build 5c (0.28.0)
; While you fight: is a friendly wolf, bear or werewolf (tamed, your summon or Call Pack's) fighting within 20 m?
; The Conquered perks read the three globals.
GlobalVariable wolvesBeside
GlobalVariable bearsBeside
GlobalVariable werewolvesBeside

Function BeastsBeside(bool fighting)
	If !wolvesBeside
		wolvesBeside = Game.GetFormFromFile(0x000C67, "WhoAreYou.esp") as GlobalVariable     ; WAY_WolvesBesideGlobal
		bearsBeside = Game.GetFormFromFile(0x000C68, "WhoAreYou.esp") as GlobalVariable      ; WAY_BearsBesideGlobal
		werewolvesBeside = Game.GetFormFromFile(0x000C69, "WhoAreYou.esp") as GlobalVariable ; WAY_WerewolvesBesideGlobal
	EndIf
	bool wolf = false
	bool bear = false
	bool were = false
	If fighting
		WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
		Faction tamed = story.TamedFaction()
		Actor[] near = WAY_Native.GetActorsNear(PlayerRef, 20.0 * 70.0)
		int i = 0
		While i < near.Length
			Actor a = near[i]
			If a && a.IsInCombat() && !a.IsHostileToActor(PlayerRef) \
					&& ((tamed && a.IsInFaction(tamed)) || a.IsPlayerTeammate() || WAY_Native.IsPlayerSummon(a))
				int f = story.BeastFear(a)
				If f >= 0
					string kind = story.FearKeys[f]
					wolf = wolf || kind == "wolves"
					bear = bear || kind == "bears"
					were = were || kind == "werewolves"
				EndIf
			EndIf
			i += 1
		EndWhile
	EndIf
	If wolvesBeside
		wolvesBeside.SetValue(wolf as float)
		bearsBeside.SetValue(bear as float)
		werewolvesBeside.SetValue(were as float)
	EndIf
EndFunction

Function FoxyRoll()
	If !WAY_Native.Loaded()
		return
	EndIf
	If !foxyRolled
		foxyRolled = new Actor[16]
		foxyHelping = new bool[16]
		foxyOld = new float[48]
	EndIf
	Actor[] near = WAY_Native.GetActorsNear(PlayerRef, AuraFoxyMeters * 70.0)
	int i = 0
	While i < near.Length
		Actor a = near[i]
		If a && (FoxyRaces.Find(a.GetRace()) >= 0 || (FleeingAnimalKind && a.HasKeyword(FleeingAnimalKind))) && foxyRolled.Find(a) < 0 && !a.IsHostileToActor(PlayerRef)
			int k = foxyRolled.Find(None)
			If k >= 0
				foxyRolled[k] = a
				If Utility.RandomInt(1, 100) <= AuraFoxyHelp
					FoxyJoin(a, k)
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

Function FoxyJoin(Actor a, int k)
	foxyHelping[k] = true
	foxyOld[3 * k] = a.GetBaseActorValue("Aggression")
	foxyOld[3 * k + 1] = a.GetBaseActorValue("Confidence")
	foxyOld[3 * k + 2] = a.GetBaseActorValue("Assistance")
	a.AddToFaction(ProvokedFaction) ; Foxy's calm leaves it alone while it helps
	a.AddToFaction(HelperFaction)
	a.SetPlayerTeammate(true, false)
	a.SetActorValue("Aggression", 1.0)
	a.SetActorValue("Confidence", 3.0)
	a.SetActorValue("Assistance", 2.0)
	Actor[] foes = WAY_Native.GetHostilesNear(a, AuraFoxyMeters * 70.0)
	If foes.Length > 0
		a.StartCombat(foes[0])
	EndIf
	Debug.Notification(a.GetDisplayName() + " fights beside you.")
	WAY_Native.Log("Foxy: " + a.GetDisplayName() + " joins the fight")
EndFunction

; The fight is over: helpers go back to being animals, and every animal may roll again next fight.
Function FoxyRelease()
	If !foxyRolled
		return
	EndIf
	int k = 0
	While k < foxyRolled.Length
		Actor a = foxyRolled[k]
		If a && foxyHelping[k]
			a.StopCombat()
			a.SetPlayerTeammate(false, false)
			a.RemoveFromFaction(HelperFaction)
			a.RemoveFromFaction(ProvokedFaction)
			a.SetActorValue("Aggression", foxyOld[3 * k])
			a.SetActorValue("Confidence", foxyOld[3 * k + 1])
			a.SetActorValue("Assistance", foxyOld[3 * k + 2])
		EndIf
		foxyRolled[k] = None
		foxyHelping[k] = false
		k += 1
	EndWhile
EndFunction

; ============================================================ Minor Oblivion Gate (build 4d)
; 0.20.1: each gate is its own object (WAY_MinorGate) with its own timer; this only places and closes them.
bool Function GateOpenAt(int k)
	WAY_MinorGate g = gateRef[k] as WAY_MinorGate
	return g && g.IsOpen()
EndFunction

; From WAY_PlayerAlias.UsePower(10): a gate GateMeters in front of the player, floating GateHeight units up.
; One gate at a time (two with the B Mastery); casting another closes the one with the least time left.
Function OpenGate()
	If !gateRef
		gateRef = new ObjectReference[2]
	EndIf
	int k = 0
	If scampsBM && GateOpenAt(0)
		If !GateOpenAt(1)
			k = 1
		ElseIf (gateRef[1] as WAY_MinorGate).SecondsLeft() < (gateRef[0] as WAY_MinorGate).SecondsLeft()
			k = 1
		EndIf
	EndIf
	CloseGate(k)
	float a = PlayerRef.GetAngleZ()
	float d = GateMeters * 70.0 ; 70 units = 1 m
	ObjectReference g = PlayerRef.PlaceAtMe(GateActivator, 1, false, true)
	g.MoveTo(PlayerRef, d * Math.Sin(a), d * Math.Cos(a), GateHeight as float)
	g.Enable()
	gateRef[k] = g
	float life = GateSeconds as float
	If WAY_Native.Loaded() && GateSpell
		life = WAY_Native.GetPerkSpellDuration(GateSpell, life) ; Conjuration duration perks (Scamps A Mastery, overhauls)
	EndIf
	WAY_MinorGate gate = g as WAY_MinorGate
	If gate
		gate.Open(life as int)
	Else
		WAY_Native.Log("Minor Oblivion Gate: the gate has no WAY_MinorGate script")
	EndIf
EndFunction

; Gate k closes: whatever came through goes back.
Function CloseGate(int k)
	If !gateRef
		return
	EndIf
	WAY_MinorGate g = gateRef[k] as WAY_MinorGate
	gateRef[k] = None
	If g
		g.Close()
	EndIf
EndFunction

; ============================================================ Breach of Oblivion (build 4f, 0.23.0)
; The gate (WAY_Breach) runs on its own timer; this places and closes it. One at a time.
bool Function BreachOpen()
	WAY_Breach b = breachRef as WAY_Breach
	return b && b.IsOpen()
EndFunction

; 0.23.3: look i's gate (an activator with WAY_Breach), from WhoAreYou.esp by its permanent ID. Not an array
; property: a save keeps the values its scripts' properties had when it was made, so the 0.23.1 list (The Cause
; first) stayed in saves after 0.23.2 put the see-through gate first, and every look got the one before it
; (Rusted-1: the see-through look opened The Cause's plain gate).
Activator Function BreachGate(int i)
	int id = 0
	If i == 0
		id = 0xC35 ; WAY_BreachGateCauseSeeThrough
	ElseIf i == 1
		id = 0xC30 ; WAY_BreachGateCause
	ElseIf i == 2
		id = 0xC33 ; WAY_BreachGateS6o6t
	ElseIf i == 3
		id = 0xC34 ; WAY_BreachGateRemade
	ElseIf i == 4
		id = 0xC31 ; WAY_BreachGateVanilla
	EndIf
	If id == 0
		return None
	EndIf
	return Game.GetFormFromFile(id, "WhoAreYou.esp") as Activator
EndFunction

; 0.23.1: the plugins each look's model comes from ("" for the ball, always there). Their models are only pointed
; at while they're loaded; none of their files are shipped and none is required.
string Function LookPlugin(int i)
	If i == 0
		return "ccBGSSSE067-DaedInv.esm" ; The Cause (Creation Club): See Through Portals uses its textures
	ElseIf i == 1
		return "ccBGSSSE067-DaedInv.esm" ; The Cause (Creation Club)
	ElseIf i == 2
		return "s6o6t Lore - Oblivion Gates.esp"
	ElseIf i == 3
		return "Oblivion Gates Remade.esp"
	EndIf
	return ""
EndFunction

; 0.23.2: a second plugin a look needs ("" for none).
string Function LookPlugin2(int i)
	If i == 0
		return "Creation Club better cubemaps.esp" ; See Through Portals and Oblivion Gates
	EndIf
	return ""
EndFunction

string Function BreachLookName(int i)
	If i == 0
		return "The Cause, see-through"
	ElseIf i == 1
		return "The Cause"
	ElseIf i == 2
		return "s6o6t Lore"
	ElseIf i == 3
		return "Gates Remade"
	EndIf
	return "Conjuration ball"
EndFunction

; 0.23.2: the name of the small file the installer (FOMOD) puts in SKSE\Plugins\WhoAreYou for each look.
string Function LookFile(int i)
	If i == 0
		return "breach_look_cause_see_through.json"
	ElseIf i == 1
		return "breach_look_cause.json"
	ElseIf i == 2
		return "breach_look_s6o6t.json"
	ElseIf i == 3
		return "breach_look_remade.json"
	EndIf
	return "breach_look_ball.json"
EndFunction

bool Function PluginLoaded(string p)
	return p == "" || Game.GetModByName(p) != 255 || Game.GetLightModByName(p) != 65535
EndFunction

; The look can be used: its plugins are loaded (as full or light plugins).
bool Function LookInstalled(int i)
	If i < 0 || i >= BREACH_LOOKS
		return false
	EndIf
	return PluginLoaded(LookPlugin(i)) && PluginLoaded(LookPlugin2(i))
EndFunction

; 0.23.2: the look picked in the installer (its file is there), or -1 (Automatic, or an older install).
int Function InstallLook()
	int i = 0
	While i < BREACH_LOOKS
		If JContainers.fileExistsAtPath("Data/SKSE/Plugins/WhoAreYou/" + LookFile(i))
			return i
		EndIf
		i += 1
	EndWhile
	return -1
EndFunction

; The look chosen: in the MCM once the player has picked one there, otherwise in the installer; -1 for Automatic.
int Function ChosenLook()
	If BreachLookPicked
		return BreachLook - 1
	EndIf
	return InstallLook()
EndFunction

; The look the next gate uses: the chosen one while it's installed, otherwise the first installed one.
int Function BreachLookNow()
	int pick = ChosenLook()
	If pick >= 0 && LookInstalled(pick)
		return pick
	EndIf
	int i = 0
	While i < BREACH_LOOKS - 1 && !LookInstalled(i)
		i += 1
	EndWhile
	return i
EndFunction

; The MCM setting's text: the chosen look, or "Automatic (the look it picks)".
string Function BreachLookText()
	int pick = ChosenLook()
	If pick >= 0 && LookInstalled(pick)
		return BreachLookName(pick)
	EndIf
	return "Automatic (" + BreachLookName(BreachLookNow()) + ")"
EndFunction

; The MCM setting: the next installed look after the one shown (Automatic, then each installed look, then
; Automatic again). It applies to the next gate. From then on the MCM's choice counts, not the installer's.
Function NextBreachLook()
	int pick = ChosenLook()
	If pick < 0 || !LookInstalled(pick)
		pick = -1
	EndIf
	BreachLookPicked = true
	int i = pick + 2
	While i <= BREACH_LOOKS
		If LookInstalled(i - 1)
			BreachLook = i
			return
		EndIf
		i += 1
	EndWhile
	BreachLook = 0
EndFunction

; 0.23.2, Testing page: switch the Breach's beam or fire ring off (for the gate that's open and the next ones).
Function SetBreachTest(bool noBeam, bool noRing)
	BreachTestNoBeam = noBeam
	BreachTestNoRing = noRing
	WAY_Breach b = breachRef as WAY_Breach
	If b
		b.SetTest(noBeam, noRing)
	EndIf
EndFunction

; From WAY_PlayerAlias.UsePower(14): the gate opens BreachMeters in front of the player, facing them.
Function OpenBreach()
	CloseBreach("a new one opened")
	Activator kind = BreachGate(BreachLookNow())
	If !kind
		WAY_Native.Log("Breach of Oblivion: no gate for look " + BreachLookNow())
		return
	EndIf
	float a = PlayerRef.GetAngleZ()
	float d = BreachMeters * 70.0 ; 70 units = 1 m
	ObjectReference g = PlayerRef.PlaceAtMe(kind, 1, false, true) ; disabled: WAY_Breach.Open shows it
	g.MoveTo(PlayerRef, d * Math.Sin(a), d * Math.Cos(a), 0.0)
	g.SetAngle(0.0, 0.0, a + 180.0)
	breachRef = g
	WAY_Breach b = g as WAY_Breach
	If b
		b.SetTest(BreachTestNoBeam, BreachTestNoRing)
		b.Open(BreachMax)
	Else
		WAY_Native.Log("Breach of Oblivion: the gate has no WAY_Breach script")
	EndIf
EndFunction

Function CloseBreach(string why)
	WAY_Breach b = breachRef as WAY_Breach
	breachRef = None
	If b
		b.Close(why)
	EndIf
EndFunction

; The MCM setting: the next choice for the most daedra at once (30, 25, ... 5, then 30 again).
Function NextBreachMax()
	int i = BreachMaxChoices.Find(BreachMax) + 1
	If i <= 0 || i >= BreachMaxChoices.Length
		i = 0
	EndIf
	BreachMax = BreachMaxChoices[i]
	WAY_Breach b = breachRef as WAY_Breach
	If b
		b.SetMost(BreachMax)
	EndIf
EndFunction

; Testing page: open (or close) the Breach without the daily limit.
Function TestBreach()
	If BreachOpen()
		CloseBreach("closed from the Testing page")
	ElseIf scampsBM
		OpenBreach()
	Else
		Debug.Notification("Breach of Oblivion needs Scamps for chores B Mastery.")
	EndIf
EndFunction

; Testing page: a gate without the spell's cost.
Function TestGate()
	If scampsB
		OpenGate()
	Else
		Debug.Notification("Minor Oblivion Gate needs Scamps for chores B.")
	EndIf
EndFunction

Function TestSecondHeart()
	float target = PlayerRef.GetActorValue("Health") / PlayerRef.GetActorValuePercentage("Health") * 0.09
	float now = PlayerRef.GetActorValue("Health")
	If now > target
		PlayerRef.DamageActorValue("Health", now - target)
	EndIf
	If starHeart
		CheckHeart()
	Else
		Debug.Notification("Second Heart needs The shooting star's A or B Mastery.")
	EndIf
EndFunction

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
	If !attacker.IsHostileToActor(PlayerRef)
		return ; 0.15.1: a stray hit from a summon, guard or bystander doesn't earn thorns (that made them hostile)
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
