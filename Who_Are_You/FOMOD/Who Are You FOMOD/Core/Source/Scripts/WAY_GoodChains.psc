Scriptname WAY_GoodChains extends ReferenceAlias
{Who Are You? - Stage 4 step 2: the Good moments' chains (a second script on the player alias, so it
has its own events and timers). It counts toward each chain's goals - kills (WAY_PlayerAlias passes them
on), spells cast, summons, healing, ingredients gathered, and Skyrim's own statistics (potions,
poisons, smithing, locks, Words of Power), base stats and days - announces a reached goal, and lets the
player pick the first or second perk: a pop-up the next time they're out of combat (MCM setting,
decision 1) or from the MCM. The perks themselves arrive in step 3.
WAY_PlayerAlias starts a chain (AddBonus "good_chain") and clears them all on a reset.}

Actor Property PlayerRef Auto
string[] Property ChainKey Auto
{Option id per chain (bonuses.GOOD_CHAINS order).}
string[] Property ChainTitle Auto
{"The dragon dreams " (ends in a space, like every displayed literal).}
int[] Property ChainCounter Auto
{Goal 1's counter (index into the Counter arrays).}
int[] Property ChainGoal Auto
int[] Property ChainCounterA Auto
{The first perk's Mastery goal counter; -1 = a one-goal chain (one perk, no choice).}
int[] Property ChainGoalA Auto
int[] Property ChainCounterB Auto
int[] Property ChainGoalB Auto
Message[] Property ChainChoice Auto
{The choice pop-up: Rusted-1's two perk texts, buttons First perk / Second perk / Later.}
string[] Property ChainTextA Auto
string[] Property ChainTextB Auto
string[] Property CounterKey Auto
string[] Property CounterRow Auto
string[] Property CounterKind Auto
{event = counted here; stat = Skyrim's statistic(s) since counting started; all_stat = the statistic as
it is; av = the base actor value; days = in-game days since counting started.}
string[] Property CounterStat Auto
string[] Property CounterStat2 Auto
string[] Property CounterAV Auto
int Property TestAddCount = 10 Auto
Keyword Property ActorTypeDragon Auto
Keyword Property ActorTypeUndead Auto
Keyword Property VampireKeyword Auto
Faction Property VampireFaction Auto
Keyword Property MagicDamageFire Auto
Keyword Property MagicDamageFrost Auto
Keyword Property MagicDamageShock Auto
Keyword Property MagicRestoreHealth Auto
Keyword Property SummonUndeadKeyword Auto
Keyword Property ActorTypeDaedra Auto
Keyword[] Property DaedraSummonKeywords Auto
MiscObject Property Gold001 Auto
{The inventory filter while nothing is gathered (so ingredient events don't come in for nothing).}
Spell[] Property ChainAbilityA Auto
{Step 3a: the first perk's ability per chain (one-goal chains: their perk). None = nothing built yet.}
Spell[] Property ChainAbilityAM Auto
Spell[] Property ChainAbilityB Auto
Spell[] Property ChainAbilityBM Auto
string[] Property ChainLaterA Auto
{What each part still lacks (shown in the MCM); "" = nothing.}
string[] Property ChainLaterAM Auto
string[] Property ChainLaterB Auto
string[] Property ChainLaterBM Auto
int[] Property ChainScriptPart Auto
{Script bonuses of the perks: chain * 4 + part (0 A, 1 A Mastery, 2 B, 3 B Mastery) -> WAY_PlayerAlias.AddBonus.}
string[] Property ChainScriptWhat Auto
int[] Property ChainScriptValue Auto
string[] Property ChainScriptWho Auto
; ---- step 3b build 1: what the perks do on a hit or a kill (bonuses.SCRIPT_SPELLS, CHAIN_HELPERS, CHAIN_HIT)
Spell Property ChainStun5 Auto
{Paralysis for 5 s (Target Actor delivery, like every spell here: cast by this script on the enemy).}
Spell Property ChainStun7 Auto
Spell Property ChainChill Auto
{Slowed 15% for 10 s.}
Spell Property ChainDeepFreeze Auto
{Slowed 60% and 10 Stamina lost per second, 10 s.}
Spell Property ChainShockBlast Auto
Spell Property ChainFrostBlast Auto
Spell Property ChainPureBurn Auto
Spell Property ChainRaise Auto
{Vanilla Dread Zombie's raise for 30 s, on a body.}
Spell Property ChainSunlight Auto
{Build 4b (0.18.0): Return to Rest burns bosses with it (WAY_PlayerAlias.ReturnToRest).}
Spell Property MagelightMark Auto
{0.24.0: Bending the world A Mastery's hidden 2 s mark on enemies near a landed Magelight.}
Spell Property VampireGift Auto
{0.24.1: A vampire friend B Mastery: on a vampire who gave up (WAY_VampireGiftEffect).}
Spell Property GoodBurn Auto
{Build 4c (0.19.0): Fire and flame's 15-second burn.}
Spell Property BanisherFire Auto
{The Banisher's fireball on enemies (150, then 15/s for 10 s).}
Spell Property BanisherFireDaedra Auto
{...and on daedra (double).}
Spell Property ChainStun15 Auto
{Down you go: knocked down for 15 s.}
MagicEffect[] Property BanishEffect Auto
{Vanilla's banishing effects: a daedra hit by one is banished.}
Keyword Property BanishKind Auto
{0.37.0 (Stage 9): WhoAreYou.dll gives this to every banishing effect, the DLC's and other mods' too.}
Explosion Property BanisherExplosion Auto
{Vanilla Fireball's blast: the look and sound of the Banisher's fireball.}
int Property HitShockTouchStun = 5 Auto
int Property HitShockTouchDrain = 5 Auto
int Property HitBanisherMeters = 7 Auto
int Property HitBanisherEvery = 60 Auto
int Property HitBanisherFinish = 25 Auto
int Property HitDownSeconds = 15 Auto
Spell Property ChainCourage Auto
{Build 2a, The ice cream prank Mastery: Confidence +1 for 30 s on an ally.}
Spell Property ChainDread Auto
{Confidence -1 for 30 s on an enemy (more likely to flee).}
ActorBase Property HelperFlame Auto
{The atronachs a kill leaves (WAY_SummonedActor: gone after 30 s).}
ActorBase Property HelperFrost Auto
ActorBase Property HelperStorm Auto
Activator Property SummonFX Auto
Keyword Property ActorTypeNPC Auto
EquipSlot Property VoiceEquip Auto
{Shouts' (and powers') equip slot: a hit from a spell in it is a shout.}
Spell Property WatcherAbility Auto
{The kill and hit watcher: a perk that reacts needs it, even if the story didn't give it.}
string[] Property ReactName Auto
{bonuses.CHAIN_REACTS: the reaction's name, its chain and part (0 A, 1 A Mastery, 2 B, 3 B Mastery).}
string[] Property ReactChain Auto
int[] Property ReactPart Auto
int Property HitShockStunA = 10 Auto
int Property HitShockStunAM = 20 Auto
int Property HitShockDrain = 15 Auto
int Property HitShockBlast = 15 Auto
int Property HitShockKill = 2 Auto
int Property HitShockRise = 5 Auto
int Property HitFlyChance = 5 Auto
int Property HitWhittleHits = 10 Auto
int Property HitWhittleSeconds = 5 Auto
int Property HitPrankStun = 15 Auto
int Property HitFrostExplode = 20 Auto
int Property HitUndeadHeal = 15 Auto
int Property HitBurnJumpMeters = 3 Auto
int Property HitBlastMeters = 5 Auto
int Property HitKnockdownMeters = 5 Auto
int Property HitHelperMax = 3 Auto
bool Property ChoicePopup = true Auto Hidden
{MCM setting (decision 1): the choice pop-up opens by itself the next time you're out of combat.}

; 0 not in the story, 1 counting toward goal 1, 2 goal 1 reached: choose a perk, 3 first perk (counting
; toward its Mastery), 4 second perk, 5 first perk's Mastery, 6 second perk's Mastery, 7 a one-goal
; chain's perk earned
int[] stage
bool[] askedLater    ; "Later" in the pop-up: choose from the MCM, no more pop-ups for this one
float[] counts       ; event counters
float[] base         ; stat counters: the statistic when counting started; days: the game time then
float[] testExtra    ; Testing page: added to a counter's value
bool[] counterOn     ; some chain in the story uses this counter
ObjectReference[] storedIn ; containers the player put ingredients into (taking them back isn't gathering)
int storedNext = 0
Actor[] summoned       ; summons already counted (the watcher cloak can reach the same one again)
int summonedNext = 0
bool healLoop = false
int[] granted          ; per chain, the perk parts given: 1 A, 2 A Mastery, 4 B, 8 B Mastery
Spell lastCast         ; a dual cast fires once from each hand: the second one is skipped
int lastCastSlot = -1
float lastCastTime = 0.0
; step 3b build 1: the reacting perks the player has (UpdateReactions), Whittled's count, the helpers
bool shockA = false
bool shockAM = false
bool snowA = false
bool snowAM = false
bool snowBM = false
bool prankBM = false
bool fightA = false
bool fightAM = false
bool fightBM = false
bool tongueB = false
bool rageAM = false
bool fireBM = false
bool starBM = false
bool prankAM = false
bool bendBM = false
bool argB = false   ; The freezing Argonian B / Mastery: poisons spread (0.15.0)
bool argBM = false
bool hitOn = false
bool shockTouch = false   ; build 4c (0.19.0): Struck by lightning's starting bonus
bool fireTouch = false    ; Fire and flame's
bool downOn = false       ; Throwing hands' Down you go
bool banisherOn = false   ; Banisher of daedra's fireball
float jumpAt = -100.0     ; real time of the player's last jump
float banisherAt = -1000.0
bool killOn = false
bool chainWatcher = false  ; this script added the watcher (Reset removes it)
Actor whittleTarget
float whittleStart = 0.0
int whittleCount = 0
Actor[] helpers

; ============================================================ start, reset, events
Function Init()
	If !stage
		stage = new int[32]
		askedLater = new bool[32]
		counts = new float[32]
		base = new float[32]
		testExtra = new float[32]
		counterOn = new bool[32]
		storedIn = new ObjectReference[64]
	EndIf
	If !summoned
		summoned = new Actor[32]
	EndIf
	If !granted
		granted = new int[32]
	EndIf
	If !helpers
		helpers = new Actor[8]
	EndIf
EndFunction

Event OnInit()
	Init()
	Register() ; the Gold filter, so ingredient events don't come in before any chain needs them
EndEvent

Event OnPlayerLoadGame()
	LoadBalance() ; 0.38.0: before CheckAll reads the goals
	Init()
	Register()
	CheckAll()
	GrantAll() ; a save from before 0.12.0 gets the perks its chains already earned
EndEvent

; 0.38.0: the balance numbers (Tools/balance.json) again on every load: a save keeps the property values it was
; made with, so an edited balance file would not reach it otherwise (Tools/build_plugins.LIVE_PROPS)
Function LoadBalance()
	ChainGoal = WAY_Balance.ChainGoal()
	ChainGoalA = WAY_Balance.ChainGoalA()
	ChainGoalB = WAY_Balance.ChainGoalB()
	ChainTextA = WAY_Balance.ChainTextA()
	ChainTextB = WAY_Balance.ChainTextB()
	ChainScriptValue = WAY_Balance.ChainScriptValue()
	HitBanisherFinish = WAY_Balance.HitBanisherFinish()
	HitShockStunA = WAY_Balance.HitShockStunA()
	HitShockStunAM = WAY_Balance.HitShockStunAM()
	HitShockBlast = WAY_Balance.HitShockBlast()
	HitShockKill = WAY_Balance.HitShockKill()
	HitShockRise = WAY_Balance.HitShockRise()
	HitFlyChance = WAY_Balance.HitFlyChance()
	HitPrankStun = WAY_Balance.HitPrankStun()
	HitFrostExplode = WAY_Balance.HitFrostExplode()
	HitShockTouchStun = WAY_Balance.HitShockTouchStun()
EndFunction

; WAY_PlayerAlias.AddBonus("good_chain", i): the story (or the Testing page) has this Good moment.
Function Start(int i)
	Init()
	If i < 0 || i >= ChainKey.Length || stage[i] != 0
		return
	EndIf
	StartCounter(ChainCounter[i])
	If ChainCounterA[i] >= 0
		StartCounter(ChainCounterA[i])
		StartCounter(ChainCounterB[i])
	EndIf
	stage[i] = 1
	askedLater[i] = false
	Register()
	If ChainKey[i] == "good_reading_the_dragon_tongue"
		Auras().Refresh() ; 1.0.2: its starting bonus listens for learned words from now on, not from the next load
	EndIf
	CheckChain(i) ; word walls and base stats may already be there
EndFunction

; 1.0.2: the story has this Good moment (it has a chain, at any stage; Reset sets the stage back to 0).
bool Function HasMoment(string momentKey)
	int i = ChainKey.Find(momentKey)
	return i >= 0 && stage && stage[i] > 0
EndFunction

Function StartCounter(int c)
	If c < 0 || counterOn[c]
		return
	EndIf
	counterOn[c] = true
	counts[c] = 0.0
	testExtra[c] = 0.0
	If CounterKind[c] == "stat"
		base[c] = StatNow(c)
	ElseIf CounterKind[c] == "days"
		base[c] = Utility.GetCurrentGameTime()
	EndIf
EndFunction

; Reset my story (WAY_PlayerAlias.ClearBonuses).
Function ClearAll()
	Init()
	int i = 0
	While i < stage.Length
		stage[i] = 0
		askedLater[i] = false
		counts[i] = 0.0
		base[i] = 0.0
		testExtra[i] = 0.0
		counterOn[i] = false
		granted[i] = 0
		i += 1
	EndWhile
	i = 0
	While i < ChainKey.Length ; the perks' abilities (WAY_PlayerAlias.ClearBonuses resets their script bonuses)
		int part = 0
		While part < 4
			Spell ab = PartAbility(i, part)
			If ab
				PlayerRef.RemoveSpell(ab)
			EndIf
			part += 1
		EndWhile
		i += 1
	EndWhile
	UpdateReactions()
	Register()
EndFunction

; Only what the story's chains need: spells (cast, summon, heal), ingredients, statistics.
Function Register()
	Init()
	bool any = stage.Find(1) >= 0 || stage.Find(2) >= 0 || stage.Find(3) >= 0 || stage.Find(4) >= 0
	If any
		RegisterForActorAction(2) ; a spell fired from a hand
		RegisterForTrackedStatsEvent()
		RegisterForMenu("Lockpicking Menu")
		RegisterForMenu("Crafting Menu")
		RegisterForSleep()
	Else
		UnregisterForActorAction(2)
		If !HasMoment("good_reading_the_dragon_tongue") ; WAY_ChainAuras still hears its words (same alias, shared event)
			UnregisterForTrackedStatsEvent()
		EndIf
		UnregisterForAllMenus()
		UnregisterForSleep()
	EndIf
	RemoveAllInventoryEventFilters()
	If !any || !IsOn("gather")
		AddInventoryEventFilter(Gold001)
	EndIf
	If ChoicePopup && WaitingChoice() >= 0
		RegisterForSingleUpdate(3.0)
	EndIf
EndFunction

Event OnTrackedStatsEvent(string arStatName, int aiStatValue)
	CheckAll() ; locks, potions, smithing, Words of Power, levels, skill increases, days
EndEvent

Event OnMenuClose(string menuName)
	CheckAll()
EndEvent

Event OnSleepStop(bool abInterrupted)
	CheckAll()
EndEvent

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	CheckAll()
EndEvent

; ============================================================ counters
int Function Counter(string ckey)
	return CounterKey.Find(ckey)
EndFunction

bool Function IsOn(string ckey)
	int c = Counter(ckey)
	return c >= 0 && counterOn && counterOn[c]
EndFunction

float Function StatNow(int c)
	float v = Game.QueryStat(CounterStat[c]) as float
	If CounterStat2[c] != ""
		v += Game.QueryStat(CounterStat2[c]) as float
	EndIf
	return v
EndFunction

float Function Value(int c)
	If c < 0
		return 0.0
	EndIf
	string kind = CounterKind[c]
	float v = counts[c]
	If kind == "stat"
		v = StatNow(c) - base[c]
	ElseIf kind == "all_stat"
		v = StatNow(c)
	ElseIf kind == "av"
		v = PlayerRef.GetBaseActorValue(CounterAV[c])
	ElseIf kind == "days"
		v = Utility.GetCurrentGameTime() - base[c]
	EndIf
	return v + testExtra[c]
EndFunction

Function Add(string ckey, float n)
	int c = Counter(ckey)
	If c < 0 || !counterOn || !counterOn[c]
		return
	EndIf
	counts[c] = counts[c] + n
	CheckCounter(c)
EndFunction

Function CheckCounter(int c)
	int i = 0
	While i < ChainKey.Length
		If ChainCounter[i] == c || ChainCounterA[i] == c || ChainCounterB[i] == c
			CheckChain(i)
		EndIf
		i += 1
	EndWhile
EndFunction

Function CheckAll()
	If !stage
		return
	EndIf
	int i = 0
	While i < ChainKey.Length
		CheckChain(i)
		i += 1
	EndWhile
EndFunction

; A goal reached: one-goal chains earn their perk, the others offer the choice, then their Mastery.
Function CheckChain(int i)
	int s = stage[i]
	If s == 1 && Value(ChainCounter[i]) >= ChainGoal[i]
		If ChainCounterA[i] < 0
			stage[i] = 7
			Debug.Notification("Perk earned: " + ChainTitle[i])
		Else
			stage[i] = 2
			If ChoicePopup
				Debug.Notification("You can choose a perk: " + ChainTitle[i])
				RegisterForSingleUpdate(2.0)
			Else
				Debug.Notification("You can choose a perk in the MCM (Good moments): " + ChainTitle[i])
			EndIf
		EndIf
	ElseIf s == 3 && Value(ChainCounterA[i]) >= ChainGoalA[i]
		stage[i] = 5
		Debug.Notification("Mastery earned: " + ChainTitle[i])
	ElseIf s == 4 && Value(ChainCounterB[i]) >= ChainGoalB[i]
		stage[i] = 6
		Debug.Notification("Mastery earned: " + ChainTitle[i])
	EndIf
	If stage[i] != s
		GrantForStage(i)
	EndIf
EndFunction

; ============================================================ the perks (step 3a)
; The parts a stage has earned: first perk (+ its Mastery), second perk (+ its Mastery), a one-goal perk.
Function GrantForStage(int i)
	int s = stage[i]
	If s == 3 || s == 5 || s == 7
		Grant(i, 0)
	EndIf
	If s == 5
		Grant(i, 1)
	EndIf
	If s == 4 || s == 6
		Grant(i, 2)
	EndIf
	If s == 6
		Grant(i, 3)
	EndIf
EndFunction

Function GrantAll()
	int i = 0
	While stage && i < ChainKey.Length
		GrantForStage(i)
		i += 1
	EndWhile
	UpdateReactions() ; a save from before 0.13.0 doesn't know its reacting perks yet
EndFunction

string Property ABILITY_PATH = "Data/SKSE/Plugins/WhoAreYou/chain_abilities.json" AutoReadOnly

; 0.24.14: a part built after the save was made is None in the save's ChainAbility arrays (a save keeps property
; values), so its ability comes from chain_abilities.json (Tools/build_plugins.py writes the permanent IDs).
Spell Function PartAbility(int i, int part)
	Spell ab
	If part == 0
		ab = ChainAbilityA[i]
	ElseIf part == 1
		ab = ChainAbilityAM[i]
	ElseIf part == 2
		ab = ChainAbilityB[i]
	Else
		ab = ChainAbilityBM[i]
	EndIf
	If ab
		return ab
	EndIf
	int abilities = JValue.readFromFile(ABILITY_PATH)
	If abilities && JValue.isMap(abilities) && ChainKey && i >= 0 && i < ChainKey.Length
		int row = JMap.getObj(abilities, ChainKey[i])
		If row && JValue.isArray(row) && part >= 0 && part < JArray.count(row)
			int id = JArray.getInt(row, part)
			If id > 0
				return Game.GetFormFromFile(id, "WhoAreYou.esp") as Spell
			EndIf
		EndIf
	EndIf
	return None
EndFunction

string Property LATER_PATH = "Data/SKSE/Plugins/WhoAreYou/chain_later.json" AutoReadOnly

; 0.24.12: what a part still lacks ("still to come"). Read fresh from chain_later.json (Tools/build_plugins.py
; writes it from bonuses.CHAIN_LATER), because a save keeps the ChainLater arrays from when it was made: a part
; built later kept saying it was still to come. The arrays are the fallback if the file can't be read.
string Function PartLater(int i, int part)
	int later = JValue.readFromFile(LATER_PATH)
	If later && JValue.isMap(later) && ChainKey && i >= 0 && i < ChainKey.Length
		int row = JMap.getObj(later, ChainKey[i])
		If row && JValue.isArray(row) && part >= 0 && part < JArray.count(row)
			return JArray.getStr(row, part)
		EndIf
	EndIf
	If part == 0
		return ChainLaterA[i]
	ElseIf part == 1
		return ChainLaterAM[i]
	ElseIf part == 2
		return ChainLaterB[i]
	EndIf
	return ChainLaterBM[i]
EndFunction

; Once per part: its ability (Magic > Active Effects) and its script bonuses.
int Function PartBit(int part)
	int bit = 1
	int k = 0
	While k < part
		bit *= 2
		k += 1
	EndWhile
	return bit
EndFunction

Function Grant(int i, int part)
	int bit = PartBit(part)
	int k = 0
	If Math.LogicalAnd(granted[i], bit) != 0
		return
	EndIf
	granted[i] = granted[i] + bit
	Spell ab = PartAbility(i, part)
	If ab
		PlayerRef.AddSpell(ab, false)
	EndIf
	WAY_PlayerAlias story = (self as ReferenceAlias) as WAY_PlayerAlias
	int code = i * 4 + part
	k = 0
	While k < ChainScriptPart.Length
		If ChainScriptPart[k] == code
			story.AddBonus(ChainScriptWhat[k], ChainScriptValue[k] as float, ChainScriptWho[k], 0)
		EndIf
		k += 1
	EndWhile
	story.SendCastSpeed() ; 0.24.14: the parts WhoAreYou.dll reads by ability ID (an older save's ChainScript arrays lack them)
	UpdateReactions()
EndFunction

; ============================================================ what counts
; From WAY_PlayerAlias.OnPlayerKill: the player's killing hit (decision 3). source = what the player
; last hit them with (a weapon, spell or scroll), None for fists and unknown sources.
Function CountKill(Actor victim, Form source)
	If !stage || !victim
		return
	EndIf
	If banisherOn && victim.HasKeyword(ActorTypeDaedra)
		Banisher(victim) ; Banisher of daedra (0.19.0)
	EndIf
	KillReact(victim, source)
	If victim.HasKeyword(ActorTypeDragon)
		Add("kill_dragon", 1.0)
	EndIf
	If victim.HasKeyword(ActorTypeUndead)
		Add("kill_undead", 1.0)
	EndIf
	If victim.HasKeyword(VampireKeyword) || victim.IsInFaction(VampireFaction)
		Add("kill_vampire", 1.0)
	EndIf
	Weapon w = source as Weapon
	If w
		int t = w.GetWeaponType() ; 0 fists, 1-4 one-handed, 5-6 two-handed, 7 bow, 8 staff, 9 crossbow
		If t == 0
			Add("kill_unarmed", 1.0)
		ElseIf t <= 4
			Add("kill_melee", 1.0)
			Add("kill_one_handed", 1.0)
		ElseIf t <= 6
			Add("kill_melee", 1.0)
			Add("kill_two_handed", 1.0)
		ElseIf t == 7 || t == 9
			Add("kill_bow", 1.0)
		EndIf
	ElseIf source
		If HasEffectKeyword(source, MagicDamageShock)
			Add("kill_shock", 1.0)
		EndIf
		If HasEffectKeyword(source, MagicDamageFrost)
			Add("kill_frost", 1.0)
		EndIf
		If HasEffectKeyword(source, MagicDamageFire)
			Add("kill_fire", 1.0)
		EndIf
	ElseIf PlayerRef.GetEquippedItemType(0) == 0 && PlayerRef.GetEquippedItemType(1) == 0
		Add("kill_unarmed", 1.0) ; fists (Khajiit claws too)
	EndIf
EndFunction

bool Function HasEffectKeyword(Form f, Keyword kw)
	Spell sp = f as Spell
	Scroll sc = f as Scroll
	int n = 0
	If sp
		n = sp.GetNumEffects()
	ElseIf sc
		n = sc.GetNumEffects()
	EndIf
	int i = 0
	While i < n
		MagicEffect fx
		If sp
			fx = sp.GetNthEffectMagicEffect(i)
		Else
			fx = sc.GetNthEffectMagicEffect(i)
		EndIf
		If fx && fx.HasKeyword(kw)
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

; Spells cast from a hand: Illusion / Alteration, undead and daedra summons, healing. A dual cast counts once.
Event OnActorAction(int actionType, Actor akActor, Form source, int slot)
	If actionType != 2 || akActor != PlayerRef
		return
	EndIf
	Spell s = source as Spell
	If !s
		CheckSummonsSoon() ; a staff or scroll may have summoned or raised something
		return
	EndIf
	float now = Utility.GetCurrentRealTime()
	If s == lastCast && slot != lastCastSlot && now - lastCastTime < 0.3
		return ; the other hand of the same dual cast: one cast counts once (Rusted-1, 2026-12-06)
	EndIf
	lastCast = s
	lastCastSlot = slot
	lastCastTime = now
	MagicEffect main = s.GetNthEffectMagicEffect(s.GetCostliestEffectIndex())
	If main
		string school = main.GetAssociatedSkill()
		If school == "Illusion"
			Add("cast_illusion", 1.0)
		ElseIf school == "Alteration"
			Add("cast_alteration", 1.0)
		EndIf
	EndIf
	If WAY_Native.Loaded()
		; summons are counted by what appears (NoteSummon), not here
	ElseIf HasEffectKeyword(s, SummonUndeadKeyword)
		Add("summon_undead", 1.0) ; without WhoAreYou.dll: by the spell (raised dead may be missed)
	Else
		int k = 0
		While k < DaedraSummonKeywords.Length
			If HasEffectKeyword(s, DaedraSummonKeywords[k])
				Add("summon_daedra", 1.0)
				k = DaedraSummonKeywords.Length
			EndIf
			k += 1
		EndWhile
	EndIf
	If IsOn("heal")
		CountHealing(s)
	EndIf
	CheckSummonsSoon()
EndEvent

; 0.11.3: a second after anything is cast, ask the game which actors the player commands. A raised
; corpse was already known to the watcher cloak while it was alive, so the cloak alone missed it.
Function CheckSummonsSoon()
	If !WantsSummons() || !WAY_Native.Loaded()
		return
	EndIf
	Utility.Wait(1.0)
	Actor[] list = WAY_Native.GetPlayerSummons()
	int i = 0
	While i < list.Length
		NoteSummon(list[i])
		i += 1
	EndWhile
EndFunction

; Kinship with the dead / Scamps for chores (0.11.2): counted by WHAT APPEARS, so raised dead and other
; mods' summons count too. WAY_PlayerAlias.NoteSummon calls this when the watcher cloak reaches an actor
; the player commands (WAY_Native.IsPlayerSummon). In or out of combat; each summon counts once.
bool Function WantsSummons()
	return IsOn("summon_undead") || IsOn("summon_daedra")
EndFunction

Function NoteSummon(Actor a)
	If !a || !WantsSummons() || summoned.Find(a) >= 0
		return
	EndIf
	summoned[summonedNext] = a
	summonedNext = (summonedNext + 1) % summoned.Length
	string kind = "neither undead nor daedra"
	If a.HasKeyword(ActorTypeUndead) || a.HasMagicEffectWithKeyword(SummonUndeadKeyword) || a.IsDead()
		kind = "undead"
		Add("summon_undead", 1.0) ; undead, or a corpse you raised (it carries the raising spell's effect)
	ElseIf a.HasKeyword(ActorTypeDaedra)
		kind = "daedra"
		Add("summon_daedra", 1.0)
	EndIf
	WAY_Native.Log("Summon seen: " + a.GetDisplayName() + " (" + kind + ")")
EndFunction

; Heart and soul healing (decision 7): the Health the spell's description says. A heal over time counts
; all of it; a concentration spell (Healing Hands...) counts its number for every second you hold it.
Function CountHealing(Spell s)
	float amount = 0.0
	bool held = false
	int n = s.GetNumEffects()
	int i = 0
	While i < n
		MagicEffect fx = s.GetNthEffectMagicEffect(i)
		If fx && fx.HasKeyword(MagicRestoreHealth)
			float m = s.GetNthEffectMagnitude(i)
			int d = s.GetNthEffectDuration(i)
			If fx.GetCastingType() == 2
				held = true
				amount += m
			ElseIf d > 1
				amount += m * d
			Else
				amount += m
			EndIf
		EndIf
		i += 1
	EndWhile
	If amount <= 0.0
		return
	EndIf
	If !held
		Add("heal", amount)
		return
	EndIf
	If healLoop
		return ; already counting this hold (the other hand's spell fires too)
	EndIf
	healLoop = true
	int seconds = 0
	Add("heal", amount)
	Utility.Wait(1.0)
	While StillHolding(s) && seconds < 600
		Add("heal", amount)
		Utility.Wait(1.0)
		seconds += 1
	EndWhile
	healLoop = false
EndFunction

; Is a hand that has spell s still casting? (Skyrim's own animation variables.)
bool Function StillHolding(Spell s)
	If PlayerRef.GetEquippedSpell(1) == s && PlayerRef.GetAnimationVariableBool("IsCastingRight")
		return true
	EndIf
	return PlayerRef.GetEquippedSpell(0) == s && PlayerRef.GetAnimationVariableBool("IsCastingLeft")
EndFunction

; The ingredient hunter: every ingredient that comes into your pack - harvested, picked up, taken from
; a container or a body - except bought ones, ones from living people, and your own stored ones.
Event OnItemAdded(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
	If aiItemCount <= 0 || !(akBaseItem as Ingredient) || !IsOn("gather")
		return
	EndIf
	Actor body = akSourceContainer as Actor
	If (body && !body.IsDead()) || UI.IsMenuOpen("BarterMenu")
		return
	EndIf
	If akSourceContainer && storedIn.Find(akSourceContainer) >= 0
		return
	EndIf
	Add("gather", aiItemCount as float)
EndEvent

Event OnItemRemoved(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer)
	If akDestContainer && akBaseItem as Ingredient && storedIn.Find(akDestContainer) < 0
		storedIn[storedNext] = akDestContainer
		storedNext = (storedNext + 1) % storedIn.Length
	EndIf
EndEvent

; ============================================================ the choice
int Function WaitingChoice()
	int i = 0
	While stage && i < ChainKey.Length
		If stage[i] == 2 && !askedLater[i]
			return i
		EndIf
		i += 1
	EndWhile
	return -1
EndFunction

; The pop-up waits until you're out of combat and out of menus and conversations.
Event OnUpdate()
	int i = WaitingChoice()
	If !ChoicePopup || i < 0
		return
	EndIf
	If PlayerRef.IsInCombat() || Utility.IsInMenuMode() || UI.IsMenuOpen("Dialogue Menu")
		RegisterForSingleUpdate(5.0)
		return
	EndIf
	int b = ChainChoice[i].Show()
	If b == 0
		Choose(i, 1)
	ElseIf b == 1
		Choose(i, 2)
	Else
		askedLater[i] = true
		Debug.Notification("You can choose it later in the MCM (Good moments).")
	EndIf
	If WaitingChoice() >= 0
		RegisterForSingleUpdate(5.0)
	EndIf
EndEvent

; which: 1 = the first perk, 2 = the second. Can't be changed afterwards (decision 1).
Function Choose(int i, int which)
	If i < 0 || i >= ChainKey.Length || stage[i] != 2
		return
	EndIf
	If which == 1
		stage[i] = 3
		Debug.Notification("First perk chosen: " + ChainTitle[i])
	Else
		stage[i] = 4
		Debug.Notification("Second perk chosen: " + ChainTitle[i])
	EndIf
	GrantForStage(i)
	CheckChain(i) ; a base stat may already be past the Mastery goal
EndFunction

; ============================================================ MCM
Function SetChoicePopup(bool on)
	ChoicePopup = on
	If on && WaitingChoice() >= 0
		RegisterForSingleUpdate(3.0)
	EndIf
EndFunction

int Function ChainCount()
	return ChainKey.Length
EndFunction

int Function StageOf(int i)
	If !stage || i < 0 || i >= ChainKey.Length
		return 0
	EndIf
	return stage[i]
EndFunction

; The counter that matters now (-1 when there is no goal left).
int Function CurrentCounter(int i)
	int s = StageOf(i)
	If s == 1
		return ChainCounter[i]
	ElseIf s == 3
		return ChainCounterA[i]
	ElseIf s == 4
		return ChainCounterB[i]
	EndIf
	return -1
EndFunction

int Function CurrentGoal(int i)
	int s = StageOf(i)
	If s == 1
		return ChainGoal[i]
	ElseIf s == 3
		return ChainGoalA[i]
	ElseIf s == 4
		return ChainGoalB[i]
	EndIf
	return 0
EndFunction

string Function RowValue(int i)
	int s = StageOf(i)
	int c = CurrentCounter(i)
	string progress = ""
	If c >= 0
		progress = (Value(c) as int) + " / " + CurrentGoal(i)
	EndIf
	If s == 1
		return progress
	ElseIf s == 2
		return "Choose a perk "
	ElseIf s == 3
		return "First perk, " + progress
	ElseIf s == 4
		return "Second perk, " + progress
	ElseIf s == 5
		return "First perk, Mastery "
	ElseIf s == 6
		return "Second perk, Mastery "
	ElseIf s == 7
		return "Perk earned "
	EndIf
	return ""
EndFunction

string Function RowInfo(int i)
	int c = CurrentCounter(i)
	string what = ""
	If c >= 0
		what = CounterRow[c] + "toward " + CurrentGoal(i) + ". "
	EndIf
	int s = StageOf(i)
	If s == 1
		return what + "Reach it to get this moment's perk."
	ElseIf s == 2
		return "Select the first or second perk below. Your pick can't be changed later."
	EndIf
	; the parts you have; what they still lack
	string later = ""
	If s == 3 || s == 5 || s == 7
		later = Join(later, PartLater(i, 0))
	EndIf
	If s == 5
		later = Join(later, PartLater(i, 1))
	EndIf
	If s == 4 || s == 6
		later = Join(later, PartLater(i, 2))
	EndIf
	If s == 6
		later = Join(later, PartLater(i, 3))
	EndIf
	string text = what + "Your perk is in Magic > Active Effects."
	If s >= 5
		text = "Every goal of this moment is reached: your perks are in Magic > Active Effects."
	EndIf
	If later != ""
		text += " Still to come in a later version: " + later + "."
	EndIf
	return text
EndFunction

string Function Join(string a, string b)
	If a == ""
		return b
	ElseIf b == ""
		return a
	EndIf
	return a + "; " + b
EndFunction

; ============================================================ Testing page
Function TestAddToCount(int i)
	int c = CurrentCounter(i)
	If c >= 0
		testExtra[c] = testExtra[c] + TestAddCount
		CheckChain(i)
	EndIf
EndFunction

Function TestJump(int i)
	int c = CurrentCounter(i)
	If c >= 0
		float missing = CurrentGoal(i) - Value(c)
		If missing > 0.0
			testExtra[c] = testExtra[c] + missing
		EndIf
		CheckChain(i)
	EndIf
EndFunction

; ============================================================ hits and kills (step 3b build 1)
; Which reacting perks the player has (bonuses.CHAIN_REACTS); called whenever a part is given or reset.
Function UpdateReactions()
	Init()
	shockA = Reacts("shockA")
	shockAM = Reacts("shockAM")
	snowA = Reacts("snowA")
	snowAM = Reacts("snowAM")
	snowBM = Reacts("snowBM")
	prankBM = Reacts("prankBM")
	fightA = Reacts("fightA")
	fightAM = Reacts("fightAM")
	fightBM = Reacts("fightBM")
	tongueB = Reacts("tongueB")
	rageAM = Reacts("rageAM")
	fireBM = Reacts("fireBM")
	starBM = Reacts("starBM")
	prankAM = Reacts("prankAM")
	bendBM = Reacts("bendBM")
	argB = Reacts("argB")
	argBM = Reacts("argBM")
	WAY_PlayerAlias story = Story()
	shockTouch = story.StartOn("shock_touch")
	fireTouch = story.StartOn("fire_touch")
	downOn = story.StartOn("down_you_go")
	banisherOn = story.StartOn("banisher_blast")
	If downOn
		RegisterForAnimationEvent(PlayerRef, "JumpUp")
	Else
		UnregisterForAnimationEvent(PlayerRef, "JumpUp")
	EndIf
	hitOn = shockA || shockAM || snowA || snowAM || prankBM || fightA || fightAM || fightBM || tongueB || fireBM \
		|| prankAM || bendBM || argB || argBM || shockTouch || fireTouch || downOn || banisherOn
	killOn = snowBM || rageAM || fireBM || starBM || argB || argBM || banisherOn
	If (hitOn || killOn) && WatcherAbility && !PlayerRef.HasSpell(WatcherAbility)
		PlayerRef.AddSpell(WatcherAbility, false) ; hits and kills are heard through the watcher
		chainWatcher = true
	ElseIf !hitOn && !killOn && chainWatcher
		chainWatcher = false
		PlayerRef.RemoveSpell(WatcherAbility)
	EndIf
	Auras().Refresh() ; build 2a: the timers and the player's own events
EndFunction

WAY_ChainAuras Function Auras()
	return (self as ReferenceAlias) as WAY_ChainAuras
EndFunction

; From WAY_WatchEffect: someone hit the player's follower or summon (Bending the world Mastery's thorns).
Function AllyHit(Actor ally, Actor attacker)
	If bendBM
		Auras().AllyHit(ally, attacker)
	EndIf
EndFunction

bool Function Reacts(string name)
	int k = ReactName.Find(name)
	If k < 0
		return false
	EndIf
	int i = ChainKey.Find(ReactChain[k])
	return i >= 0 && Math.LogicalAnd(granted[i], PartBit(ReactPart[k])) != 0
EndFunction

bool Function Chance(int pct)
	return Utility.RandomInt(1, 100) <= pct
EndFunction

; The spells this script casts: their own hits never set off another reaction.
bool Function IsOwnSpell(Form f)
	return f && (f == ChainStun5 || f == ChainStun7 || f == ChainChill || f == ChainDeepFreeze || f == ChainShockBlast \
		|| f == ChainFrostBlast || f == ChainPureBurn || f == ChainRaise || f == ChainCourage || f == ChainDread \
		|| f == ChainSunlight || f == GoodBurn || f == BanisherFire || f == BanisherFireDaedra || f == ChainStun15)
EndFunction

bool Function IsShout(Form f)
	If f as Shout
		return true
	EndIf
	Spell sp = f as Spell
	return sp && sp.GetEquipType() == VoiceEquip
EndFunction

; A spell or scroll with an effect of this school ("Illusion").
bool Function IsSchool(Form f, string school)
	Spell sp = f as Spell
	Scroll sc = f as Scroll
	int n = 0
	If sp
		n = sp.GetNumEffects()
	ElseIf sc
		n = sc.GetNumEffects()
	EndIf
	int i = 0
	While i < n
		MagicEffect fx
		If sp
			fx = sp.GetNthEffectMagicEffect(i)
		Else
			fx = sc.GetNthEffectMagicEffect(i)
		EndIf
		If fx && fx.GetAssociatedSkill() == school
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

; From WAY_WatchEffect.OnHit: the player hit target with source (a weapon, spell, scroll or shout).
; power = a power attack.
Function PlayerHit(Actor target, Form source, bool power)
	If !hitOn || !target || IsOwnSpell(source)
		return
	EndIf
	If banisherOn && IsBanish(source) && target.HasKeyword(ActorTypeDaedra)
		Banisher(target) ; Banisher of daedra: a banished daedra explodes too (0.19.0)
	EndIf
	If prankAM && (source as Spell || source as Scroll)
		PrankHit(target, source) ; Courage for your followers, Dread only for enemies
	EndIf
	bool alive = !target.IsDead()
	If alive && !target.IsHostileToActor(PlayerRef)
		return ; 0.15.1: never on a follower, summon or bystander your hit or spell reached (that made them hostile)
	EndIf
	If argB || argBM
		Auras().PoisonHit(target, source, argBM)
	EndIf
	If downOn && power && alive && Unarmed(source) && Jumping() ; Throwing hands: Down you go (0.19.0)
		PlayerRef.PushActorAway(target, 3.0)
		ChainStun15.Cast(PlayerRef, target) ; paralysis keeps them down for the rest of the 15 s
		WAY_Native.Log("Down you go: " + target.GetDisplayName())
	EndIf
	Weapon w = source as Weapon
	If w
		int t = w.GetWeaponType() ; 1-4 one-handed, 5-6 two-handed
		If t == 5 || t == 6
			If fightAM && power ; Fighters Mastery: knock down every enemy within 5 m
				Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, HitKnockdownMeters * 70.0) ; 70 units = 1 m
				int i = 0
				While i < near.Length
					PlayerRef.PushActorAway(near[i], 3.0)
					i += 1
				EndWhile
			ElseIf fightA && alive && Chance(HitFlyChance) ; Fighters: send them flying
				PlayerRef.PushActorAway(target, 12.0)
			EndIf
		ElseIf t >= 1 && t <= 4 && fightBM && alive
			Whittle(target)
		EndIf
		return
	EndIf
	If !alive
		return
	EndIf
	If tongueB && IsShout(source)
		ChainStun5.Cast(PlayerRef, target) ; knocked down: paralysis drops them for 5 s
		return
	EndIf
	If !(source as Spell) && !(source as Scroll)
		return
	EndIf
	If shockTouch && HasEffectKeyword(source, MagicDamageShock) ; Struck by lightning's starting bonus (0.19.0)
		ShockTouch(target)
	EndIf
	If fireTouch && HasEffectKeyword(source, MagicDamageFire) ; Fire and flame's 15-second burn (0.19.0)
		GoodBurn.Cast(PlayerRef, target)
	EndIf
	If (shockA || shockAM) && HasEffectKeyword(source, MagicDamageShock)
		ShockHit(target)
		If target.IsDead()
			return
		EndIf
	EndIf
	If (snowA || snowAM) && HasEffectKeyword(source, MagicDamageFrost)
		If snowAM
			ChainDeepFreeze.Cast(PlayerRef, target)
		Else
			ChainChill.Cast(PlayerRef, target)
		EndIf
	EndIf
	If fireBM && HasEffectKeyword(source, MagicDamageFire)
		ChainPureBurn.Cast(PlayerRef, target) ; Pure Burn, which jumps to enemies within 3 m
		Actor[] near = WAY_Native.GetHostilesNear(target, HitBurnJumpMeters * 70.0)
		int i = 0
		While i < near.Length
			If near[i] != target
				ChainPureBurn.Cast(PlayerRef, near[i])
			EndIf
			i += 1
		EndWhile
	EndIf
	If prankBM && Chance(HitPrankStun) && IsSchool(source, "Illusion")
		ChainStun5.Cast(PlayerRef, target)
	EndIf
EndFunction

; The ice cream prank Mastery: the player's Illusion spell reached someone (an ally too).
Function PrankHit(Actor target, Form source)
	If !prankAM || !target || target.IsDead() || IsOwnSpell(source) || !IsSchool(source, "Illusion")
		return
	EndIf
	If target.IsPlayerTeammate()
		ChainCourage.Cast(PlayerRef, target)
	ElseIf target.IsHostileToActor(PlayerRef)
		ChainDread.Cast(PlayerRef, target)
	EndIf
EndFunction

; Struck by lightning: the first perk's paralysis; its Mastery's drain, paralysis, blast and outright kill.
Function ShockHit(Actor target)
	int stun = HitShockStunA
	If shockAM
		stun = HitShockStunAM
		target.DamageActorValue("Magicka", HitShockDrain as float)
		If Chance(HitShockKill) && CanKillOutright(target)
			target.Kill(PlayerRef)
			If Chance(HitShockRise)
				RiseOrStorm(target)
			EndIf
			return
		EndIf
		If Chance(HitShockBlast)
			Blast(ChainShockBlast, target, HitBlastMeters)
		EndIf
	EndIf
	If Chance(stun)
		ChainStun5.Cast(PlayerRef, target)
	EndIf
EndFunction

; ============================================================ build 4c (0.19.0): starting bonuses
WAY_PlayerAlias Function Story()
	return (self as ReferenceAlias) as WAY_PlayerAlias
EndFunction

; Struck by lightning: a shock spell drains HitShockTouchDrain Magicka to the player and may paralyze.
Function ShockTouch(Actor target)
	float drain = HitShockTouchDrain as float
	float has = target.GetActorValue("Magicka")
	If has < drain
		drain = has
	EndIf
	If drain > 0.0
		target.DamageActorValue("Magicka", drain)
		PlayerRef.RestoreActorValue("Magicka", drain)
	EndIf
	If Chance(HitShockTouchStun)
		ChainStun5.Cast(PlayerRef, target)
	EndIf
EndFunction

bool Function IsBanish(Form f)
	Spell sp = f as Spell
	Scroll sc = f as Scroll
	Weapon w = f as Weapon
	Enchantment en = None
	If w
		en = w.GetEnchantment()
	EndIf
	int n = 0
	If sp
		n = sp.GetNumEffects()
	ElseIf sc
		n = sc.GetNumEffects()
	ElseIf en
		n = en.GetNumEffects()
	EndIf
	int i = 0
	While i < n
		MagicEffect fx
		If sp
			fx = sp.GetNthEffectMagicEffect(i)
		ElseIf sc
			fx = sc.GetNthEffectMagicEffect(i)
		Else
			fx = en.GetNthEffectMagicEffect(i)
		EndIf
		If fx && (BanishEffect.Find(fx) >= 0 || (BanishKind && fx.HasKeyword(BanishKind)))
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

; Banisher of daedra: the daedra explodes in a fireball (at most every HitBanisherEvery real seconds).
; Daedra left under HitBanisherFinish % Health are destroyed.
Function Banisher(Actor center)
	float now = Utility.GetCurrentRealTime()
	If now >= banisherAt && now - banisherAt < HitBanisherEvery as float
		return ; (the real-time clock starts again at 0 after a load, so a smaller "now" is always allowed)
	EndIf
	banisherAt = now
	If BanisherExplosion
		center.PlaceAtMe(BanisherExplosion)
	EndIf
	Actor[] near = WAY_Native.GetHostilesNear(center, HitBanisherMeters * 70.0)
	int i = 0
	While i < near.Length
		If near[i] != center && !near[i].IsDead()
			If near[i].HasKeyword(ActorTypeDaedra)
				BanisherFireDaedra.Cast(PlayerRef, near[i])
			Else
				BanisherFire.Cast(PlayerRef, near[i])
			EndIf
		EndIf
		i += 1
	EndWhile
	Utility.Wait(0.5)
	int destroyed = 0
	i = 0
	While i < near.Length
		Actor a = near[i]
		If a != center && !a.IsDead() && !a.IsEssential() && a.HasKeyword(ActorTypeDaedra) \
			&& a.GetActorValuePercentage("Health") < HitBanisherFinish / 100.0
			a.Kill(PlayerRef)
			destroyed += 1
		EndIf
		i += 1
	EndWhile
	WAY_Native.Log("Banisher's fireball: " + near.Length + " enemies hit, " + destroyed + " daedra destroyed")
EndFunction

; Fists (Khajiit claws too): the Unarmed weapon, or no source with nothing in either hand.
bool Function Unarmed(Form source)
	Weapon w = source as Weapon
	If w
		return w.GetWeaponType() == 0
	EndIf
	return !source && PlayerRef.GetEquippedItemType(0) == 0 && PlayerRef.GetEquippedItemType(1) == 0
EndFunction

; In the air, or landed within the last moment (a jump takes about a second).
bool Function Jumping()
	return PlayerRef.GetAnimationVariableBool("bInJumpState") || Utility.GetCurrentRealTime() - jumpAt < 1.5
EndFunction

Event OnAnimationEvent(ObjectReference akSource, string asEventName)
	If asEventName == "JumpUp"
		jumpAt = Utility.GetCurrentRealTime()
	EndIf
EndEvent

bool Function CanKillOutright(Actor a)
	return !a.IsEssential() && !a.HasKeyword(ActorTypeDragon) && a.IsHostileToActor(PlayerRef)
EndFunction

; A person rises as a zombie for 30 s; anything else leaves a storm atronach.
Function RiseOrStorm(Actor victim)
	If victim.HasKeyword(ActorTypeNPC)
		Utility.Wait(1.0) ; the body has to be down before it can rise
		ChainRaise.Cast(PlayerRef, victim)
	Else
		SpawnHelper(HelperStorm, victim)
	EndIf
EndFunction

; sp on every enemy within meters of center (center too, if they're alive).
Function Blast(Spell sp, Actor center, int meters)
	Actor[] near = WAY_Native.GetHostilesNear(center, meters * 70.0)
	int i = 0
	While i < near.Length
		sp.Cast(PlayerRef, near[i])
		i += 1
	EndWhile
EndFunction

; Fighters Mastery (one-handed): ten hits on the same enemy within 5 seconds.
Function Whittle(Actor target)
	float now = Utility.GetCurrentRealTime()
	If target != whittleTarget || now - whittleStart > HitWhittleSeconds as float
		whittleTarget = target
		whittleStart = now
		whittleCount = 0
	EndIf
	whittleCount += 1
	If whittleCount >= HitWhittleHits
		whittleTarget = None
		target.DamageActorValue("Stamina", target.GetActorValue("Stamina"))
		ChainStun7.Cast(PlayerRef, target) ; knocked down for 7 s
	EndIf
EndFunction

; From CountKill: what a kill sets off. source = what the player last hit them with.
Function KillReact(Actor victim, Form source)
	If !killOn
		return
	EndIf
	If rageAM && victim.HasKeyword(ActorTypeUndead)
		PlayerRef.RestoreActorValue("Health", HitUndeadHeal as float)
	EndIf
	If argB || argBM
		Auras().PoisonKill(victim, argBM)
	EndIf
	If !(source as Spell) && !(source as Scroll)
		return
	EndIf
	bool fire = HasEffectKeyword(source, MagicDamageFire)
	bool frost = HasEffectKeyword(source, MagicDamageFrost)
	bool shock = HasEffectKeyword(source, MagicDamageShock)
	ActorBase helper = None
	If snowBM && frost && !IsOwnSpell(source) && Chance(HitFrostExplode)
		Blast(ChainFrostBlast, victim, HitBlastMeters) ; One with the snow Mastery: the body explodes
		helper = HelperFrost
	ElseIf fireBM && fire
		helper = HelperFlame
	EndIf
	If !helper && starBM
		If fire
			helper = HelperFlame
		ElseIf frost
			helper = HelperFrost
		ElseIf shock
			helper = HelperStorm
		EndIf
	EndIf
	If helper
		SpawnHelper(helper, victim)
	EndIf
EndFunction

; 0.24.16: Kinship with the dead B. count helpers in a row in front of the player, each with the summoning flash
; (the mod's summons leave on their own; not counted against HitHelperMax).
Function SpawnBeside(ActorBase who, int count)
	If !who || count <= 0
		return
	EndIf
	If count > 4
		count = 4
	EndIf
	float a = PlayerRef.GetAngleZ()
	ObjectReference[] fx = new ObjectReference[4]
	int k = 0
	While k < count
		float side = 90.0 * k - 45.0 * (count - 1) ; side by side, 90 units apart
		fx[k] = PlayerRef.PlaceAtMe(SummonFX, 1, false, true)
		fx[k].MoveTo(PlayerRef, 150.0 * Math.Sin(a) + side * Math.Cos(a), 150.0 * Math.Cos(a) - side * Math.Sin(a), 0.0)
		fx[k].Enable()
		k += 1
	EndWhile
	Utility.Wait(0.33)
	k = 0
	While k < count
		Actor helper = fx[k].PlaceAtMe(who, 1, false, true) as Actor
		helper.SetAngle(0.0, 0.0, a)
		helper.Enable()
		k += 1
	EndWhile
EndFunction

; An atronach where the body lies, with the summoning flash; at most HitHelperMax at once.
Function SpawnHelper(ActorBase who, ObjectReference at)
	Init()
	int free = -1
	int alive = 0
	int i = 0
	While i < helpers.Length
		Actor a = helpers[i]
		If a && !a.IsDisabled() && !a.IsDead()
			alive += 1
		ElseIf free < 0
			free = i
		EndIf
		i += 1
	EndWhile
	If alive >= HitHelperMax || free < 0
		return
	EndIf
	helpers[free] = PlayerRef ; keeps the slot taken while we wait (another kill may come in)
	ObjectReference fx = at.PlaceAtMe(SummonFX, 1, false, true)
	If at == PlayerRef ; in front of the player, like the mod's summons
		float a = PlayerRef.GetAngleZ()
		fx.MoveTo(PlayerRef, 150.0 * Math.Sin(a), 150.0 * Math.Cos(a), 0.0)
	EndIf
	fx.Enable()
	Utility.Wait(0.33)
	Actor helper = fx.PlaceAtMe(who, 1, false, true) as Actor
	helper.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ())
	helper.Enable()
	helpers[free] = helper
EndFunction
