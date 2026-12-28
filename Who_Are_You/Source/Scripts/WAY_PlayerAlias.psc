Scriptname WAY_PlayerAlias extends ReferenceAlias
{Who Are You? - the player alias on WAY_CreatorQuest. Runs the bonuses a perk can't do (Stage 2
step 3); WAY_Creator hands it the numbers when the story is written (AddBonus) and takes them back
on a reset (ClearBonuses).
- Persuasion: while you talk to someone it matches, the four speech-check difficulties (the globals
  vanilla's Persuasion perk lowers by 30%) are lowered by the total %, then put back.
- Gold, ingredients, scrolls found in containers and bodies: that % more (never while trading).
- Skill books: the first read also gives a share of a level.
- Kills (seen through WAY_WatchEffect): XP to the skill used (Boethiah), weapon recharge on animal
  kills (Azura), soul trap (Molag Bal).
- Drinks work twice (Sanguine).
- Faster spellcasting (Hagraven, Inspired by a Wizard): passed on to the SKSE plugin (WAY_Native).
- Summons (0.6.0): the powers Spider Call and Raise Bones (WAY_PowerEffect calls UsePower) and
  Talos' ghost warrior (a chance on every shout) are placed here, like vanilla Howl of the Pack's
  wolves, so they never count toward the summon limit. Drain Knowledge's skill XP (DrainKnowledgeTick).
- Fears (Stage 3): counts the player's kills of each feared kind (and dungeons cleared), removes a
  fear's penalty when it's overcome, tells the fear abilities when "they" are fighting the player and
  when the player is underground, and runs the penalties a perk can't (bandit loot, bear parts,
  summoning daedra, soul gems).
Also: on every save load it asks the creator to re-apply the family-tree numbers, and on every
location change to mark the targets of running bounty quests (Jyggalag).}

Actor Property PlayerRef Auto
MiscObject Property Gold001 Auto
GlobalVariable Property SpeechEasy Auto
GlobalVariable Property SpeechAverage Auto
GlobalVariable Property SpeechHard Auto
GlobalVariable Property SpeechVeryHard Auto
SoundDescriptor Property ITMPotionUse Auto
{The drinking sound: a food that uses it is a drink (ale, mead, wine...).}
Spell Property SoulTrap Auto
{Vanilla Soul Trap: Molag Bal's trap gives Conjuration XP like casting it.}
Sound Property SoulCaptureSound Auto
Keyword Property ActorTypeAnimal Auto
Keyword Property ActorTypeNPC Auto
ActorBase Property SummonSpider Auto
ActorBase Property SummonSkeleton Auto
ActorBase Property TalosGhost Auto
Activator Property SummonFX Auto
; Stage 4 step 4a (0.17.0): the Good moments' summoning spells and once-a-day powers (UsePower 3-7)
ActorBase Property BoneShipSkeleton Auto
Spell Property BoneShipSpell Auto
{The Bone Ship spell: its skeletons get the player's Conjuration perks as if it had summoned them (0.17.1).}
Spell Property FoxySpell Auto
{Summon Foxy: Foxy gets the player's Conjuration perks too (0.17.2).}
Spell Property FriendOnachSpell Auto
{Friend-onach: the atronach gets the player's Conjuration perks too (0.17.2).}
Spell Property ReturnToRestPower Auto
{Build 4b (0.18.0): The lonely Khajiit ghost A's power (power 8). WAY_ChainAuras gives and takes it.}
Spell Property WinterPower Auto
{One with the snow B Mastery's Call of Winter (power 9).}
ActorBase Property WinterAtronach Auto
ActorBase Property WinterWraith Auto
ActorBase Property DragonPriestActor Auto
{Reading the dragon tongue B Mastery: comes when you shout (one at a time).}
LocationRefType Property BossRefType Auto
{Vanilla's Boss: a dungeon's boss. Return to Rest burns bosses instead of killing them.}
Race Property DragonPriestRace Auto
int Property RestMeters = 15 Auto
int[] Property GoodPowerHours Auto
{How many in-game hours each power (3, 4, 5...) waits before it works again.}
ActorBase Property FoxyActor Auto
ActorBase Property FriendOnachActor Auto
ActorBase Property VigilantActor Auto
ActorBase[] Property DefenderActor Auto
{Mechanical Defenders: spider worker, spider, spider guardian, sphere, sphere guardian, sphere master.}
int[] Property DefenderBandLevel Auto
{From this level on, the three constructs are DefenderActor[DefenderBandA/B/C].}
int[] Property DefenderBandA Auto
int[] Property DefenderBandB Auto
int[] Property DefenderBandC Auto
string[] Property GoodPowerName Auto
{Powers 3-7 (index = power - 3): Bone Ship, Summon Foxy, Friend-onach, Mechanical Defenders, Vigilants.}
int[] Property GoodPowerCost Auto
{Their Magicka cost (given back when a once-a-day spell is used too soon).}
int Property FriendOnachStamina = 15 Auto
int Property FriendOnachPerDamage = 5 Auto
int Property FoxyHealth = 15 Auto
{Vanilla SummonTargetFXActivator: the flash and sound of a summon.}

; ---- Stage 3: fears. One slot per Tools/bonuses.py FEARS entry, in that order.
; 0.36.0 (Stage 8, the 13th fear): the per-fear lists were renamed (FearKey -> FearKeys and so on), so a save made
; before it picks up the new 13-fear lists from the plugin (a save keeps an existing property's old value).
Spell[] Property FearAbilities Auto
{The fear's ability (penalty + its Active Effects text): removed when the fear is overcome.}
string[] Property FearKeys Auto
string[] Property FearNames Auto
{For the notification: "You have overcome your fear of " + this (ends with a period).}
string[] Property FearRows Auto
{MCM progress row, e.g. "Bandits killed ".}
int[] Property FearOvercomeAt Auto
int[] Property FearConquerAt Auto
GlobalVariable[] Property FightGlobals Auto
{1 while one of "them" is fighting the player (None for fears without "while fighting them").}
GlobalVariable Property UndergroundGlobal Auto
Keyword[] Property UndergroundTypes Auto
Keyword Property BanditCamp Auto
Keyword Property GemKeyword Auto
int Property BanditLootCut = 50 Auto
Form[] Property MatchForms Auto
{What a kill counts as: a Faction (in it), Race (is it) or Keyword (has it) ...}
int[] Property MatchFears Auto
{... for which fear ...}
int[] Property MatchWeights Auto
{... and how many kills it is (necromancers: 2).}
string[] Property DlcFile Auto
int[] Property DlcId Auto
int[] Property DlcFear Auto
int[] Property DlcWeight Auto
string[] Property MagicSchools Auto
Race Property HagravenRace Auto
; MCM testing tools (0.7.2), one slot per fear like the arrays above
string[] Property TestLabels Auto
Form[] Property TestSpawns Auto
int[] Property TestSpawnCounts Auto
int Property TestAdd = 5 Auto
string[] Property TestCell Auto
{[0] = the cell "Go to" uses for the cave fear (Swindler's Den: a bandit camp and a cave).}
ActorBase Property TestWeakUndead Auto
{Testing: Good chains (0.16.0): weak foes to try the speed perks on (3 skeletons, 1 fledgling vampire).}
ActorBase Property TestWeakVampire Auto
ActorBase Property TestWeakDaedra Auto
{Testing page (0.19.0): a weak flame atronach, for the Banisher's fireball.}
ActorBase Property TestFox Auto
{Testing page (0.19.0): a fox, for Foxy's helpers.}
Keyword[] Property CastKeywords Auto
{0.16.0: the spell keywords a casting-speed bonus can name (keyword_cast), with their editor ids. 0.37.0: renamed
(was CastKeywords) because the 4th is now WAY_SummonDaedra (it was MagicSummonFire, -Frost, -Shock).}
string[] Property CastKeywordNames Auto
Race[] Property KindRaces Auto
{0.37.0 (Stage 9): vanilla races and the kind keyword WhoAreYou.dll gives to every race of their kind (KindKeywords),
so Matches() also counts the DLC's and other mods' spiders, wolves, bears, Falmer, werewolves, frost atronachs.}
Keyword[] Property KindKeywords Auto
Keyword Property SummonDaedraKind Auto
{0.37.0: magic effects that summon a daedra (WhoAreYou.dll decides by the summoned creature's race).}
Spell Property TestSoulTrap Auto
SoulGem Property TestSoulGem Auto
Spell Property TestAtronach Auto
Form[] Property BearParts Auto
Keyword[] Property DaedraSummonKeywords Auto
; ---- Stage 3 step 2 (0.8.0): the Conquered perks
Spell[] Property ConquerAbilities Auto
{The fear's Conquered ability, added at its Conquered number (None: its perk comes later).}
string[] Property SummonBoostFear Auto
{Fears whose Conquered perk makes your summons stronger...}
Spell[] Property SummonBoost Auto
{...and the ability each puts on them (see NoteSummon).}
int[] Property SummonBoostHealthPct Auto
{Per SummonBoostFear slot: % more Health the summon gets with its boost (0.15.0; 0 = none).}
int[] Property SummonBoostStaminaPct Auto
{Per SummonBoostFear slot: % more Stamina the summon gets with its boost (0.15.0; 0 = none).}
int Property ConquerBanditBonus = 50 Auto
{Bandits conquered: % more gold and gems in bandit-camp containers (WhoAreYou.dll).}
int Property ConquerUndeadCast = 100 Auto
{The undead conquered: % faster casting of undead summoning spells (WhoAreYou.dll).}
Keyword Property SummonUndeadKeyword Auto
; ---- MCM Testing page (0.8.1)
string[] Property FearTitles Auto
{Each fear's name on the Testing page ("Fear: Bandits ").}
Spell Property WatcherAbility Auto
{WAY_AbWatcher (counts kills): a fear added for testing needs it even if the story didn't give it.}
; ---- Stage 3 step 3 (0.9.0): injuries and losses
GlobalVariable Property DwemerGlobal Auto
{WAY_InDwemerRuin: 1 while the player's location is a Dwemer ruin (the Dwemer trap's conditions read it).}
Keyword Property DwemerRuin Auto
Spell[] Property InjuryAbility Auto
{Testing page: each injury or loss that has an ability so far (Tools/bonuses.py INJURIES order)...}
string[] Property InjuryTitle Auto
string[] Property InjuryScript Auto
{...and its script bonus, if any ("" = none), with InjuryScriptValue.}
int[] Property InjuryScriptValue Auto
; ---- injuries part 2 (0.9.2): the moment parts (Tools/bonuses.py INJURY_MOMENTS)
string[] Property InjuryKey Auto
{Option id of each InjuryAbility (Hurt() looks injuries up by id).}
Spell[] Property AlchShopSpells Auto
{Ate the alchemist's shop: one spell per ingredient effect (no Frenzy), at its weakest, 5 seconds.}
float Property AlchShopEvery Auto
Form[] Property RawFoods Auto
{A weak stomach: raw meat and fish.}
Spell Property WeakStomachSpell Auto
Form[] Property FusCreatures Auto
{The Fus mishap: leveled mudcrabs and small frostbite spiders.}
int Property FusChance Auto
int Property FusCount Auto
Form Property IronDagger Auto
int Property ForgeDaggerChance Auto
int Property ForgeFireChance Auto
Spell Property ForgeFireSpell Auto
float Property ArrowSpreadDeg = 3.0 Auto
{0.24.2: Arrow through the window: degrees between neighbouring arrows of one shot (bonuses.ARROW_SPREAD).}
float Property JumpStamina Auto
int Property MagicFireChance Auto
Spell Property MagicFireSpell Auto
float Property CastSlow Auto
{Magic makes you sick: spells take this many times as long to charge (WhoAreYou.dll).}
float Property HarvestLoss Auto
int Property AlchemyMishapChance Auto
Spell Property AlchemyMishapSpell Auto
Form Property TestRawFood Auto
; ---- Stage 4 step 1: the Good moments' starting bonuses
Form[] Property SummonBoostKind Auto
{Per SummonBoostFear slot: only summons of this kind (a keyword or race) get the boost; None = all.}
Keyword Property ActorTypeUndead Auto
Faction Property DwarvenAutomatonFaction Auto
Faction Property PlayerFaction Auto
Keyword Property VampireKeyword Auto
Faction Property VampireFaction Auto
Ingredient Property VampireDust Auto
MiscObject Property Lockpick Auto
string[] Property GoodTestId Auto
{Testing page (0.10.0): the Good moments whose starting bonus is built (option ids)...}
string[] Property GoodTestTitle Auto
{...and their names ("Good: Foxy ").}

; ============================================================ the story's script bonuses
float persuadeAll = 0.0       ; % easier with anyone
float persuadeOpposite = 0.0  ; % easier with the opposite sex
Race[] persuadeRaces          ; attraction (+) and prejudice (-) per race
float[] persuadeRaceValue
int persuadeRaceCount = 0
float goldPct = 0.0
float ingredientPct = 0.0
float scrollPct = 0.0
float bookPct = 0.0           ; % of a level per new skill book
float killXpPct = 0.0         ; % of a level per person killed
float rechargePct = 0.0       ; % of a full charge per animal killed
bool soulTrapOn = false
bool drinksOn = false
float castSpeedPct = 0.0      ; % faster spellcasting (the SKSE plugin does it)
Actor dragonPriestRef         ; Reading the dragon tongue B Mastery's priest (0.18.0)
bool priestOn = false         ; ...while the player has that part
string[] startWhats          ; build 4c (0.19.0): the starting bonuses WAY_GoodChains / WAY_ChainAuras run
float talosChance = 0.0       ; % chance per shout of Talos' ghost warrior
; Good moments (Stage 4)
bool[] summonGood             ; per SummonBoostFear slot: a Good moment gives this summon boost
bool dwemerFriends = false    ; Lost in a Dwemer factory: the constructs are allies
int vampireDustExtra = 0      ; A vampire friend: extra vampire dust on each vampire you kill
float lockpickPct = 0.0       ; The useful lockpick: % more lockpicks found
float[] schoolCast            ; % faster casting per school (Alteration, Conjuration, Destruction, Illusion, Restoration)
float harvestDouble = 0.0     ; The ingredient hunter: % chance a harvested plant gives double
float harvestMore3 = 0.0      ; The ingredient hunter (second perk, Mastery): % chance of 3x / 4x / 5x (0.15.0)
float harvestMore4 = 0.0
float harvestMore5 = 0.0
; 0.16.0 (WhoAreYou.dll): % faster attacks per kind (all, melee, bow, unarmed, spell_hand, vs_undead, vs_vampire),
; undead attacking slower (two distances), % faster casting per CastKeywords (one at a time / both hands),
; with a weapon in the other hand; the Testing page's switch for the attack hook
float[] attackPct
float[] slowMeters
float[] slowPct
float[] keywordCast
float[] dualKeywordCast
float weaponHandCast = 0.0
bool attackHookOff = false

; fears: 0 = not in the story, 1 = afraid (penalty on), 2 = overcome, 3 = conquered (its perk on)
int[] fearStage
int[] fearKills
int cavesBase = 0        ; Skyrim's "Dungeons Cleared" when the story was written
Form[] dlcForm           ; DlcFile/DlcId looked up on every load
Actor[] foes             ; enemies fighting the player that a "while fighting them" fear cares about
bool summonBoostOn = false ; a conquered fear makes the player's summons stronger (NoteSummon)
bool testWatcher = false   ; the Testing page added the kill watcher (Reset removes it)
bool[] testInjury          ; injuries the Testing page added (Reset removes them)
bool testAlways = false    ; Testing page: every injury chance happens (100%)
float nextShopAt = 0.0     ; real time of the next alchemist's shop effect
bool foePolling = false    ; UpdateFoes is checking every 2 seconds (OnUpdate is shared)
bool craftFire = false     ; set on fire when the crafting menu closes (Melted the forge)
bool craftMishap = false   ; paralyzed and shocked when it closes (Alchemy disaster)
Actor[] fusSpawned         ; the last Fus mishap creatures (deleted once dead or left behind)
; Kidnapped by necromancers, script-based soul trap mods (GIST): a soul gem leaving with no destination
; and a filled one arriving with no source at the same moment = a soul was trapped (see FearItemCheck)
Form gemGone
int gemGoneCount = 0
float gemGoneAt = -100.0
SoulGem gemCame
int gemCameCount = 0
float gemCameAt = -100.0
Form selfRemoved         ; the filled gem we just took back (its own remove event is ignored)
Location[] campsSeen     ; bandit camps the "raid comes back to you" message was shown in
int selfRemovedCount = 0
float soulMsgAt = -100.0

; summons: one pair of spiders, one skeleton and one ghost at a time
Actor spiderA
Actor spiderB
Actor lichSkeleton
Actor talosGhostRef
Actor foxyRef               ; 0.17.0: one Foxy and one Friend-onach at a time (casting again replaces them)
Actor friendOnachRef
float[] powerUsedAt         ; game time each once-a-day power (3, 6, 7) was last used
bool testNoDaily = false    ; Testing page: once-a-day powers can be used again right away

; persuasion: the difficulties as they were before the conversation
bool speechChanged = false
float savedEasy
float savedAverage
float savedHard
float savedVeryHard

; containers the player put gold/ingredients/scrolls into never give a bonus (no put-back-and-take-again)
ObjectReference[] storedIn
int storedNext = 0

; skill books
Book openedBook
Book equippedBook
int skillBooksRead = 0

; drinks: the extra copy the player is made to drink must not be doubled again
int drinksToSkip = 0

; kills: what the player last hit each recent target with
Actor[] hitActor
Form[] hitSource
int hitNext = 0

; ============================================================ start-up
Event OnInit()
	Setup()
EndEvent

Event OnPlayerLoadGame()
	LoadBalance() ; 0.38.0: before anything reads the goals
	Auras().LoadBalance()
	(GetOwningQuest() as WAY_Army).LoadBalance()
	Setup()
	ConquerCatchUp() ; 0.28.0
	RestoreSpeech() ; a save can't be made mid-conversation, but never leave them lowered
	(GetOwningQuest() as WAY_Creator).OnGameLoaded()
EndEvent

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	UpdateJumpWatch()
	(GetOwningQuest() as WAY_Creator).MarkBountyTargets()
	UpdateUnderground()
	CheckCaves()
	If akNewLoc && Afraid("bandits") && akNewLoc.HasKeyword(BanditCamp) && campsSeen.Find(akNewLoc) < 0
		int slot = campsSeen.Find(None)
		If slot >= 0
			campsSeen[slot] = akNewLoc
		EndIf
		Debug.Notification("The raid comes back to you. You can't bring yourself to take it all.")
	EndIf
EndEvent

; 0.38.0: the balance numbers (Tools/balance.json) again on every load: a save keeps the property values it was
; made with, so an edited balance file would not reach it otherwise (Tools/build_plugins.LIVE_PROPS)
Function LoadBalance()
	FearOvercomeAt = WAY_Balance.FearOvercomeAt()
	FearConquerAt = WAY_Balance.FearConquerAt()
	SummonBoostHealthPct = WAY_Balance.SummonBoostHealthPct()
	SummonBoostStaminaPct = WAY_Balance.SummonBoostStaminaPct()
	ConquerBanditBonus = WAY_Balance.ConquerBanditBonus()
	FusChance = WAY_Balance.FusChance()
	ForgeDaggerChance = WAY_Balance.ForgeDaggerChance()
	ForgeFireChance = WAY_Balance.ForgeFireChance()
	MagicFireChance = WAY_Balance.MagicFireChance()
	HarvestLoss = WAY_Balance.HarvestLoss()
	AlchemyMishapChance = WAY_Balance.AlchemyMishapChance()
	InjuryScriptValue = WAY_Balance.InjuryScriptValue()
EndFunction

Function Setup()
	UpdateNamiraKey() ; 0.33.0
	If !persuadeRaces
		persuadeRaces = new Race[32]
		persuadeRaceValue = new float[32]
	EndIf
	If !storedIn
		storedIn = new ObjectReference[128]
	EndIf
	If !hitActor
		hitActor = new Actor[16]
		hitSource = new Form[16]
	EndIf
	If !campsSeen
		campsSeen = new Location[128]
	EndIf
	If !fearStage
		fearStage = new int[16]
		fearKills = new int[16]
		foes = new Actor[16]
	EndIf
	If !summonGood
		summonGood = new bool[16]
		schoolCast = new float[5]
	EndIf
	If !attackPct
		attackPct = new float[7]
		slowMeters = new float[2]
		slowPct = new float[2]
		keywordCast = new float[8]
		dualKeywordCast = new float[8]
	EndIf
	dlcForm = new Form[8]
	int d = 0
	While d < DlcId.Length && d < dlcForm.Length
		If Game.GetModByName(DlcFile[d]) != 255
			dlcForm[d] = Game.GetFormFromFile(DlcId[d], DlcFile[d])
		EndIf
		d += 1
	EndWhile
	UpdateUnderground()
	CheckCaves()
	UpdateFoes()
	RegisterForMenu("Dialogue Menu")
	RegisterForMenu("Book Menu")
	skillBooksRead = Game.QueryStat("Skill Books Read")
	UpdateItemFilter()
	SendCastSpeed()
	gemGoneAt = -100.0
	gemCameAt = -100.0
	SendFearsToPlugin()
	UpdateSummonBoost()
	RegisterForModEvent("WAY_SoulTrapBlocked", "OnSoulTrapBlocked")
	RegisterForMenu("Crafting Menu")
	RegisterForModEvent("WAY_Crafted", "OnCrafted")
	RegisterForModEvent("WAY_HarvestLost", "OnHarvestLost")
	RegisterForModEvent("WAY_IngredientKept", "OnIngredientKept") ; 0.24.13
	RegisterForModEvent("WAY_LockHit", "OnLockHit") ; 0.24.14
	RegisterForModEvent("WAY_UndeadRaised", "OnUndeadRaised") ; 0.24.16
	RegisterForModEvent("WAY_SmithRefund", "OnSmithRefund") ; 0.25.0
	RegisterForModEvent("WAY_SmithMade", "OnSmithMade") ; 0.25.0
	UpdateInjuryWatch()
EndFunction

; Talos: SKSE reports every shout (actor action 4, "voice fire") only while the story has the ghost.
Function UpdateShoutWatch()
	If talosChance > 0.0 || Hurt("bad_the_fus_mishap") || priestOn
		RegisterForActorAction(4)
	Else
		UnregisterForActorAction(4)
	EndIf
EndFunction

; The plugin keeps the casting-speed bonus only until the next save load, so it's sent on every
; load (Setup) and whenever it changes. Without WhoAreYou.dll nothing is sent (see CastSpeedMissing).
Function SendCastSpeed()
	If WAY_Native.Loaded()
		WAY_Native.SetCastSpeed(castSpeedPct)
		If schoolCast
			int i = 0
			While i < 5
				WAY_Native.SetSchoolCastSpeed(SchoolName(i), schoolCast[i])
				i += 1
			EndWhile
		EndIf
		WAY_Native.SetHarvestDouble(harvestDouble)
		WAY_Native.SetHarvestMore(3, harvestMore3)
		WAY_Native.SetHarvestMore(4, harvestMore4)
		WAY_Native.SetHarvestMore(5, harvestMore5)
		SendSpeed()
	EndIf
EndFunction

; 0.24.2: extra arrows per bow shot: 1 with Arrow through the window A, 3 more with its Mastery. Read from the
; abilities the player has, looked up by their permanent IDs (Tools/formids.json), so a save made before
; 0.24.2 (whose WAY_GoodChains lists lack "extra_arrows") gets them too.
int Function ExtraArrows()
	int n = 0
	Spell a = Game.GetFormFromFile(0x000AF0, "WhoAreYou.esp") as Spell  ; WAY_Ab_chain_arrow_through_the_window_a
	Spell am = Game.GetFormFromFile(0x000B6F, "WhoAreYou.esp") as Spell ; WAY_Ab_chain_arrow_through_the_window_am
	If a && PlayerRef.HasSpell(a)
		n += 1
	EndIf
	If am && PlayerRef.HasSpell(am)
		n += 3
	EndIf
	return n
EndFunction

; 0.24.9: Bending the world B Mastery: the percent of the Health lost to hostile magic that comes back as
; Magicka (bonuses.MAGIC_TO_MAGICKA_PCT). Read from the ability by its permanent ID, so older saves get it too.
int Function MagicToMagickaPct()
	Spell bm = Game.GetFormFromFile(0x000B24, "WhoAreYou.esp") as Spell ; WAY_Ab_chain_bending_the_world_bm
	If bm && PlayerRef.HasSpell(bm)
		return WAY_Balance.good_bending_the_world__bm_to_magicka()
	EndIf
	return 0
EndFunction

; 0.24.13 (5c): alchemy. Read from the abilities the player has, by their permanent IDs (Tools/formids.json),
; so older saves get them too. Numbers: bonuses.ALCHEMY_LONGER_START, POTION_LONGER_AM, POISON_LONGER_B,
; INGREDIENT_KEEP_START and INGREDIENT_KEEP_AM.
bool Function HasAbilityId(int id)
	Spell s = Game.GetFormFromFile(id, "WhoAreYou.esp") as Spell
	return s && PlayerRef.HasSpell(s)
EndFunction

; how much longer potions you make last, in percent
int Function PotionLongerPct()
	int n = 0
	If HasAbilityId(0x0009EC) ; WAY_Ab_good_the_freezing_argonian
		n += WAY_Balance.good_the_freezing_argonian__duration()
	EndIf
	If HasAbilityId(0x000AF4) ; WAY_Ab_chain_the_freezing_argonian_am
		n += WAY_Balance.good_the_freezing_argonian__am_duration()
	EndIf
	return n
EndFunction

; how much longer poisons you make last, in percent
int Function PoisonLongerPct()
	int n = 0
	If HasAbilityId(0x0009EC) ; WAY_Ab_good_the_freezing_argonian
		n += WAY_Balance.good_the_freezing_argonian__duration()
	EndIf
	If HasAbilityId(0x000AF5) ; WAY_Ab_chain_the_freezing_argonian_b
		n += WAY_Balance.good_the_freezing_argonian__b_duration()
	EndIf
	return n
EndFunction

; the chance, in percent, that an ingredient a brew uses isn't used up (two rolls: 50% and 50% = 75% by default)
int Function IngredientKeepPct()
	float lost = 100.0
	If HasAbilityId(0x0009EF) ; WAY_Ab_good_the_ingredient_hunter
		lost = lost * (100 - WAY_Balance.good_the_ingredient_hunter__keep_chance()) / 100.0
	EndIf
	If HasAbilityId(0x000C39) ; WAY_Ab_chain_the_ingredient_hunter_am
		lost = lost * (100 - WAY_Balance.good_the_ingredient_hunter__am_keep_chance()) / 100.0
	EndIf
	return (100.0 - lost) as int
EndFunction

; 0.24.14 (5d): combat. By the abilities' permanent IDs too. Numbers: bonuses.LOCK_HIT_OPEN_PCT,
; ILLUSION_AREA_B, ILLUSION_AREA_BM and RAISED_SKELETONS.
; the chance, in percent, that a melee hit breaks a locked chest open
int Function LockHitOpenPct()
	If HasAbilityId(0x000C42) ; WAY_Ab_chain_the_useful_lockpick_bm
		return WAY_Balance.good_the_useful_lockpick__bm_open_chance()
	EndIf
	return 0
EndFunction

; how much bigger the areas of Illusion spells are, in percent
int Function IllusionAreaPct()
	int n = 0
	If HasAbilityId(0x000B1F) ; WAY_Ab_chain_the_ice_cream_prank_b
		n += WAY_Balance.good_the_ice_cream_prank__b_area()
	EndIf
	If HasAbilityId(0x000B20) ; WAY_Ab_chain_the_ice_cream_prank_bm
		n += WAY_Balance.good_the_ice_cream_prank__bm_area()
	EndIf
	return n
EndFunction

; how many weak skeletons rise when you raise a corpse with a Novice or Apprentice spell (0.24.16)
int Function RaisedSkeletons()
	If HasAbilityId(0x000AEF) ; WAY_Ab_chain_kinship_with_the_dead_b
		return 2
	EndIf
	return 0
EndFunction

; 0.24.18 (5e): Pockets and pouches, by the abilities' permanent IDs. Item weight rules (bits): 1 the starting
; bonus, 2 B, 4 B Mastery. Over-encumbered: 2 = A (run and fast travel), 1 = B (fast travel), 0 = normal.
int Function PocketsWeightRules()
	int rules = 0
	If HasAbilityId(0x0009F6) ; WAY_Ab_good_pockets_and_pouches
		rules += 1
	EndIf
	If HasAbilityId(0x000C45) ; WAY_Ab_chain_pockets_and_pouches_b
		rules += 2
	EndIf
	If HasAbilityId(0x000C46) ; WAY_Ab_chain_pockets_and_pouches_bm
		rules += 4
	EndIf
	return rules
EndFunction

int Function PocketsOverMode()
	If HasAbilityId(0x000B12) ; WAY_Ab_chain_pockets_and_pouches_a
		return 2
	ElseIf HasAbilityId(0x000C45) ; WAY_Ab_chain_pockets_and_pouches_b
		return 1
	EndIf
	return 0
EndFunction

; 0.25.0 (5b): Born to smith, by the abilities' permanent IDs.
; Materials: 4 = a quarter (A Mastery), 2 = half (the starting bonus), 1 = all.
int Function SmithDivisor()
	If HasAbilityId(0x000C51) ; WAY_Ab_chain_born_to_smith_am
		return 4
	ElseIf HasAbilityId(0x000A4F) ; WAY_Ab_good_born_to_smith
		return 2
	EndIf
	return 1
EndFunction

; The chance (%) all of an improvement's materials come back: 100 with A Mastery, 25 (balance) with the starting bonus.
float Function SmithImproveRefund()
	If HasAbilityId(0x000C51) ; WAY_Ab_chain_born_to_smith_am
		return 100.0
	ElseIf HasAbilityId(0x000A4F) ; WAY_Ab_good_born_to_smith
		return WAY_Balance.good_born_to_smith__refund_chance() as float
	EndIf
	return 0.0
EndFunction

; The chance (%) for each kind of material when making at a forge: 25 with A.
float Function SmithMakeRefund()
	If HasAbilityId(0x000C50) ; WAY_Ab_chain_born_to_smith_a
		return WAY_Balance.good_born_to_smith__a_refund_chance() as float
	EndIf
	return 0.0
EndFunction

; Gear made at a forge: 2 = Legendary (B Mastery), 1 = Epic (B), 0 = as usual.
int Function SmithMadeLevel()
	If HasAbilityId(0x000C53) ; WAY_Ab_chain_born_to_smith_bm
		return 2
	ElseIf HasAbilityId(0x000C52) ; WAY_Ab_chain_born_to_smith_b
		return 1
	EndIf
	return 0
EndFunction

; 0.16.0: swing, draw and attack speed, the undead's slower attacks, casting speed by keyword.
Function SendSpeed()
	WAY_Native.SetAttackSpeedOn(!attackHookOff)
	float spread = ArrowSpreadDeg
	If spread <= 0.0
		spread = 3.0 ; a save from before 0.24.2
	EndIf
	WAY_Native.SetExtraArrows(ExtraArrows(), spread)
	WAY_Native.SetMagicToMagicka((MagicToMagickaPct() as float) / 100.0)
	WAY_Native.SetAlchemyBonuses(PotionLongerPct() as float, PoisonLongerPct() as float, IngredientKeepPct() as float)
	WAY_Native.SetCombatBonuses(LockHitOpenPct() as float, IllusionAreaPct() as float, RaisedSkeletons() as float)
	WAY_Native.SetPockets(PocketsWeightRules(), PocketsOverMode())
	WAY_Native.SetSmithing(SmithDivisor(), SmithImproveRefund(), SmithMakeRefund(), SmithMadeLevel())
	If !attackPct
		return
	EndIf
	int i = 0
	While i < attackPct.Length
		WAY_Native.SetAttackSpeed(AttackKindName(i), attackPct[i])
		i += 1
	EndWhile
	WAY_Native.SetUndeadAttackSlow(0, slowMeters[0], slowPct[0])
	WAY_Native.SetUndeadAttackSlow(1, slowMeters[1], slowPct[1])
	i = 0
	While i < CastKeywords.Length && i < keywordCast.Length
		If CastKeywords[i] && (keywordCast[i] != 0.0 || dualKeywordCast[i] != 0.0)
			WAY_Native.SetKeywordCastSpeed(CastKeywords[i], keywordCast[i], false)
			WAY_Native.SetKeywordCastSpeed(CastKeywords[i], dualKeywordCast[i], true)
		EndIf
		i += 1
	EndWhile
	WAY_Native.SetWeaponHandCastSpeed(weaponHandCast)
EndFunction

; attack_speed's who: "" = every attack
string Function AttackKindName(int i)
	If i == 1
		return "melee"
	ElseIf i == 2
		return "bow"
	ElseIf i == 3
		return "unarmed"
	ElseIf i == 4
		return "spell_hand"
	ElseIf i == 5
		return "vs_undead"
	ElseIf i == 6
		return "vs_vampire"
	EndIf
	return "all"
EndFunction

int Function AttackKindIndex(string who)
	If who == ""
		return 0
	EndIf
	int i = 0
	While i < 7
		If AttackKindName(i) == who
			return i
		EndIf
		i += 1
	EndWhile
	return -1
EndFunction

; The Testing page's switch (stays as set, across loads, until turned back on).
bool Function AttackHookOff()
	return attackHookOff
EndFunction

Function SetAttackHookOff(bool off)
	attackHookOff = off
	If WAY_Native.Loaded()
		WAY_Native.SetAttackSpeedOn(!off)
		WAY_Native.Log("Testing page: attack-speed hook " + !off + ". " + WAY_Native.GetAttackSpeedInfo())
	EndIf
EndFunction

string Function SchoolName(int i)
	If i == 0
		return "Alteration"
	ElseIf i == 1
		return "Conjuration"
	ElseIf i == 2
		return "Destruction"
	ElseIf i == 3
		return "Illusion"
	EndIf
	return "Restoration"
EndFunction

int Function SchoolIndex(string school)
	int i = 0
	While i < 5
		If SchoolName(i) == school
			return i
		EndIf
		i += 1
	EndWhile
	return -1
EndFunction

; True when the story has a casting-speed bonus but WhoAreYou.dll isn't loaded (MCM).
bool Function CastSpeedMissing()
	If WAY_Native.Loaded()
		return false
	EndIf
	bool any = castSpeedPct > 0.0 || harvestDouble > 0.0 || harvestMore3 > 0.0 || harvestMore4 > 0.0 || harvestMore5 > 0.0
	any = any || weaponHandCast != 0.0 || SpeedArrayOn(attackPct) || SpeedArrayOn(slowPct) || SpeedArrayOn(keywordCast) || SpeedArrayOn(dualKeywordCast)
	int i = 0
	While schoolCast && i < 5 && !any
		any = schoolCast[i] > 0.0
		i += 1
	EndWhile
	return any
EndFunction

bool Function SpeedArrayOn(float[] values)
	int i = 0
	While values && i < values.Length
		If values[i] != 0.0
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

; Item events only matter with a gold/ingredient/scroll bonus; otherwise only (rare) gold events come in.
Function UpdateItemFilter()
	RemoveAllInventoryEventFilters()
	If goldPct <= 0.0 && ingredientPct <= 0.0 && scrollPct <= 0.0 && lockpickPct <= 0.0 && !Afraid("bears") && !Afraid("undead")
		AddInventoryEventFilter(Gold001)
	EndIf
EndFunction

; ============================================================ bonuses (from WAY_Creator)
; what: persuade, gold, ingredients, scrolls, books, kill_xp, recharge, soul_trap, drinks, cast_speed, talos_ghost,
; animals_ignore / small_animals_calm (nothing to do here: the calm cloaks do it). who: "" or "opposite_sex".
; Good moments (Stage 4): summon_boost (who = its key), dwemer_friends, vampire_dust, lockpicks,
; school_cast (who = the school), harvest_double, good_chain (value = the chain's index).
; races: JArray of races (attraction / prejudice) or 0.
Function AddBonus(string what, float value, string who, int races)
	Setup()
	If what == "persuade"
		If races
			int n = JArray.count(races)
			int i = 0
			While i < n
				AddRace(JArray.getForm(races, i) as Race, value)
				i += 1
			EndWhile
		ElseIf who == "opposite_sex"
			persuadeOpposite += value
		Else
			persuadeAll += value
		EndIf
	ElseIf what == "gold"
		goldPct += value
	ElseIf what == "ingredients"
		ingredientPct += value
	ElseIf what == "scrolls"
		scrollPct += value
	ElseIf what == "books"
		bookPct += value
	ElseIf what == "kill_xp"
		killXpPct += value
	ElseIf what == "recharge"
		rechargePct += value
	ElseIf what == "soul_trap"
		soulTrapOn = true
	ElseIf what == "drinks"
		drinksOn = true
	ElseIf what == "cast_speed"
		castSpeedPct += value
		SendCastSpeed()
	ElseIf what == "small_animals_help" || what == "heal_pulse" || what == "shock_touch" || what == "shocking_comeback" \
		|| what == "down_you_go" || what == "fire_touch" || what == "banisher_blast" || what == "hold_breath" \
		|| what == "vaermina" || what == "sheogorath" ; build 4c (0.19.0), 5a (0.24.0), Stage 6 pacts (0.32.0)
		AddStartWhat(what)
	ElseIf what == "talos_ghost"
		talosChance += value
		UpdateShoutWatch()
	ElseIf what == "summon_boost" ; Good moments: who = the SummonBoostFear slot's key
		int k = SummonBoostFear.Find(who)
		If k >= 0
			summonGood[k] = true
			UpdateSummonBoost()
		EndIf
	ElseIf what == "dwemer_friends"
		dwemerFriends = true
		DwarvenAutomatonFaction.SetAlly(PlayerFaction) ; allies fight beside you
	ElseIf what == "vampire_dust"
		vampireDustExtra += value as int
	ElseIf what == "lockpicks"
		lockpickPct += value
	ElseIf what == "school_cast"
		int schoolIdx = SchoolIndex(who)
		If schoolIdx >= 0
			schoolCast[schoolIdx] = schoolCast[schoolIdx] + value
			SendCastSpeed()
		EndIf
	ElseIf what == "harvest_double"
		harvestDouble += value
		SendCastSpeed()
	ElseIf what == "harvest_more" ; who = "3", "4" or "5" (times as many)
		If who == "3"
			harvestMore3 += value
		ElseIf who == "4"
			harvestMore4 += value
		ElseIf who == "5"
			harvestMore5 += value
		EndIf
		SendCastSpeed()
	ElseIf what == "extra_arrows" ; 0.24.2: Arrow through the window A and its Mastery (ExtraArrows counts them)
		SendCastSpeed()
	ElseIf what == "magic_to_magicka" ; 0.24.9: Bending the world B Mastery (MagicToMagickaPct reads it)
		SendCastSpeed()
	ElseIf what == "alchemy_dll" ; 0.24.13: the alchemy parts (PotionLongerPct and the others read them)
		SendCastSpeed()
	ElseIf what == "combat_dll" ; 0.24.14: the combat parts (LockHitOpenPct and the others read them)
		SendCastSpeed()
	ElseIf what == "pockets_dll" ; 0.24.18: Pockets and pouches (PocketsWeightRules and PocketsOverMode read them)
		SendCastSpeed()
	ElseIf what == "smith_dll" ; 0.25.0: Born to smith (SmithDivisor and the others read them)
		SendCastSpeed()
	ElseIf what == "attack_speed" ; 0.16.0: who = the kind ("" = all); Stiff Fingers is -15
		int kind = AttackKindIndex(who)
		If kind >= 0
			attackPct[kind] = attackPct[kind] + value
			SendCastSpeed()
		EndIf
	ElseIf what == "undead_slow" ; who = meters (Rage against the dead: 5 m, its Mastery 3 m)
		float meters = who as float
		int slot = 0
		If slowPct[0] != 0.0 && slowMeters[0] != meters
			slot = 1
		EndIf
		slowMeters[slot] = meters
		slowPct[slot] = slowPct[slot] + value
		SendCastSpeed()
	ElseIf what == "keyword_cast" || what == "dual_keyword_cast" ; who = the keyword's editor id
		int kw = CastKeywordNames.Find(who)
		If kw >= 0 && what == "keyword_cast"
			keywordCast[kw] = keywordCast[kw] + value
		ElseIf kw >= 0
			dualKeywordCast[kw] = dualKeywordCast[kw] + value
		EndIf
		SendCastSpeed()
	ElseIf what == "weapon_hand_cast"
		weaponHandCast += value
		SendCastSpeed()
	ElseIf what == "good_chain" ; Stage 4 step 2: value = the chain (WAY_GoodChains counts its goals)
		Chains().Start(value as int)
	ElseIf what == "fear"
		int f = value as int
		If f >= 0 && f < FearKeys.Length && fearStage[f] == 0
			fearStage[f] = 1
			fearKills[f] = 0
			If FearKeys[f] == "caves"
				cavesBase = Game.QueryStat("Dungeons Cleared")
			EndIf
			SendFearsToPlugin()
		EndIf
	EndIf
	UpdateItemFilter()
EndFunction

Function AddRace(Race r, float value)
	If !r
		return
	EndIf
	int i = persuadeRaces.Find(r)
	If i >= 0 && i < persuadeRaceCount
		persuadeRaceValue[i] = persuadeRaceValue[i] + value
	ElseIf persuadeRaceCount < persuadeRaces.Length
		persuadeRaces[persuadeRaceCount] = r
		persuadeRaceValue[persuadeRaceCount] = value
		persuadeRaceCount += 1
	EndIf
EndFunction

Function ClearBonuses()
	RestoreSpeech()
	persuadeAll = 0.0
	persuadeOpposite = 0.0
	int i = 0
	While i < persuadeRaceCount
		persuadeRaces[i] = None
		persuadeRaceValue[i] = 0.0
		i += 1
	EndWhile
	persuadeRaceCount = 0
	goldPct = 0.0
	ingredientPct = 0.0
	scrollPct = 0.0
	bookPct = 0.0
	killXpPct = 0.0
	rechargePct = 0.0
	soulTrapOn = false
	drinksOn = false
	castSpeedPct = 0.0
	SendCastSpeed()
	talosChance = 0.0
	UpdateShoutWatch()
	startWhats = None ; build 4c's passives
	Chains().UpdateReactions()
	i = 0
	While summonGood && i < summonGood.Length
		summonGood[i] = false
		i += 1
	EndWhile
	If dwemerFriends
		dwemerFriends = false
		DwarvenAutomatonFaction.SetEnemy(PlayerFaction, true, true) ; back to neutral (they attack you again)
	EndIf
	vampireDustExtra = 0
	lockpickPct = 0.0
	harvestDouble = 0.0
	harvestMore3 = 0.0
	harvestMore4 = 0.0
	harvestMore5 = 0.0
	powerUsedAt = None ; the once-a-day powers start fresh (0.17.0)
	Chains().ClearAll()
	i = 0
	While schoolCast && i < 5
		schoolCast[i] = 0.0
		i += 1
	EndWhile
	i = 0
	While attackPct && i < attackPct.Length
		attackPct[i] = 0.0
		i += 1
	EndWhile
	i = 0
	While keywordCast && i < keywordCast.Length
		If CastKeywords && i < CastKeywords.Length && CastKeywords[i] && WAY_Native.Loaded()
			WAY_Native.SetKeywordCastSpeed(CastKeywords[i], 0.0, false) ; SendSpeed skips the ones at 0
			WAY_Native.SetKeywordCastSpeed(CastKeywords[i], 0.0, true)
		EndIf
		keywordCast[i] = 0.0
		dualKeywordCast[i] = 0.0
		i += 1
	EndWhile
	i = 0
	While slowPct && i < 2
		slowPct[i] = 0.0
		slowMeters[i] = 0.0
		i += 1
	EndWhile
	weaponHandCast = 0.0
	SendCastSpeed()
	i = 0
	While i < fearStage.Length
		If fearStage[i] == 3 && ConquerSpellOf(i)
			PlayerRef.RemoveSpell(ConquerSpellOf(i))
			If FearKeys[i] == "werewolves" && CallPackPower()
				PlayerRef.RemoveSpell(CallPackPower()) ; 0.28.0
			EndIf
		ElseIf fearStage[i] == 1 && FearAbilities[i]
			PlayerRef.RemoveSpell(FearAbilities[i]) ; the creator removes story fears too; this covers test-added ones
		EndIf
		fearStage[i] = 0
		fearKills[i] = 0
		If i < FightGlobals.Length && FightGlobals[i]
			FightGlobals[i].SetValue(0.0)
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < foes.Length
		foes[i] = None
		i += 1
	EndWhile
	If testWatcher
		testWatcher = false
		PlayerRef.RemoveSpell(WatcherAbility)
	EndIf
	If testInjury
		i = 0
		While i < testInjury.Length && i < InjuryAbility.Length
			If testInjury[i]
				testInjury[i] = false
				PlayerRef.RemoveSpell(InjuryAbility[i])
			EndIf
			i += 1
		EndWhile
	EndIf
	SendFearsToPlugin()
	UpdateSummonBoost()
	UpdateItemFilter()
	UpdateInjuryWatch()
EndFunction

; ============================================================ persuasion
Event OnMenuOpen(string menuName)
	If menuName == "Dialogue Menu"
		float pct = PersuasionWith(Game.GetDialogueTarget() as Actor)
		If pct != 0.0
			ChangeSpeech(pct)
		EndIf
	ElseIf menuName == "Book Menu" && bookPct > 0.0
		openedBook = None
		ObjectReference ref = Game.GetCurrentCrosshairRef() ; a book read off a shelf or table
		If ref
			openedBook = ref.GetBaseObject() as Book
		EndIf
	EndIf
EndEvent

Event OnMenuClose(string menuName)
	If menuName == "Dialogue Menu"
		RestoreSpeech()
	ElseIf menuName == "Book Menu"
		BookClosed()
	ElseIf menuName == "Crafting Menu"
		CraftingDone()
	EndIf
EndEvent

; Total % easier (negative = harder) with this person. Additive, like the design says.
float Function PersuasionWith(Actor who)
	If !who
		return 0.0
	EndIf
	float pct = persuadeAll
	If persuadeOpposite != 0.0 && who.GetLeveledActorBase().GetSex() != PlayerRef.GetActorBase().GetSex()
		pct += persuadeOpposite
	EndIf
	If (who.HasKeyword(VampireKeyword) || who.IsInFaction(VampireFaction)) && Chains().Reacts("vampBM") ; 0.24.1: A vampire friend B Mastery
		pct += Auras().AuraVampirePersuadePct as float
	EndIf
	If persuadeRaceCount > 0
		Race r = who.GetRace()
		int i = persuadeRaces.Find(r)
		If i < 0 && WAY_Native.Loaded()
			i = persuadeRaces.Find(WAY_Native.PeopleRace(r)) ; 0.37.0: DLC1NordRace counts as a Nord, and so on
		EndIf
		If i >= 0 && i < persuadeRaceCount
			pct += persuadeRaceValue[i]
		EndIf
	EndIf
	If pct > 90.0
		pct = 90.0
	ElseIf pct < -90.0
		pct = -90.0
	EndIf
	return pct
EndFunction

Function ChangeSpeech(float pct)
	RestoreSpeech()
	float m = 1.0 - pct / 100.0
	savedEasy = SpeechEasy.GetValue()
	savedAverage = SpeechAverage.GetValue()
	savedHard = SpeechHard.GetValue()
	savedVeryHard = SpeechVeryHard.GetValue()
	speechChanged = true
	SpeechEasy.SetValue(savedEasy * m)
	SpeechAverage.SetValue(savedAverage * m)
	SpeechHard.SetValue(savedHard * m)
	SpeechVeryHard.SetValue(savedVeryHard * m)
EndFunction

Function RestoreSpeech()
	If speechChanged
		SpeechEasy.SetValue(savedEasy)
		SpeechAverage.SetValue(savedAverage)
		SpeechHard.SetValue(savedHard)
		SpeechVeryHard.SetValue(savedVeryHard)
		speechChanged = false
	EndIf
EndFunction

; ============================================================ container finds
Event OnItemAdded(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
	If aiItemCount > 0 && fearStage
		If FearItemCheck(akBaseItem, aiItemCount, akItemReference, akSourceContainer)
			return ; a fear took it
		EndIf
	EndIf
	If !akSourceContainer || aiItemCount <= 0
		return ; picked up from the world, or the extra we just gave
	EndIf
	float pct = FindBonus(akBaseItem)
	If pct <= 0.0
		return
	EndIf
	Actor body = akSourceContainer as Actor
	If body && !body.IsDead()
		return ; pickpocketing, a follower's pack, a reward: not a find
	EndIf
	If UI.IsMenuOpen("BarterMenu") || storedIn.Find(akSourceContainer) >= 0
		return
	EndIf
	float extra = aiItemCount * pct / 100.0
	int n = extra as int
	If Utility.RandomFloat(0.0, 1.0) < extra - n
		n += 1
	EndIf
	If n > 0
		PlayerRef.AddItem(akBaseItem, n) ; not silent: the usual "added" message shows the find
	EndIf
EndEvent

Event OnItemRemoved(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer)
	If !akDestContainer && !akItemReference && akBaseItem as SoulGem && Afraid("undead")
		SoulGemGone(akBaseItem, aiItemCount)
	EndIf
	If akDestContainer && FindBonus(akBaseItem) > 0.0 && storedIn.Find(akDestContainer) < 0
		storedIn[storedNext] = akDestContainer
		storedNext = (storedNext + 1) % storedIn.Length
	EndIf
EndEvent

float Function FindBonus(Form item)
	If item == Gold001
		return goldPct
	ElseIf item as Ingredient
		return ingredientPct
	ElseIf item as Scroll
		return scrollPct
	ElseIf item == Lockpick
		return lockpickPct
	EndIf
	return 0.0
EndFunction

; ============================================================ skill books, drinks
Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
	Spell sp = akBaseObject as Spell
	If sp && Afraid("daedra") && SummonsDaedra(sp)
		PlayerRef.UnequipSpell(sp, 0)
		PlayerRef.UnequipSpell(sp, 1)
		Debug.Notification("You can't bring yourself to summon a daedra.")
		return
	EndIf
	Potion drink = akBaseObject as Potion
	If drink && RawFoods.Find(akBaseObject) >= 0 && Hurt("bad_a_weak_stomach")
		WeakStomachSpell.Cast(PlayerRef, PlayerRef)
	EndIf
	If drink
		If drinksOn && drink.IsFood() && drink.GetUseSound() == ITMPotionUse
			If drinksToSkip > 0
				drinksToSkip -= 1 ; this was our extra copy
			Else
				drinksToSkip += 1
				PlayerRef.AddItem(drink, 1, true)
				PlayerRef.EquipItem(drink, false, true)
			EndIf
		EndIf
	ElseIf akBaseObject as Book
		equippedBook = akBaseObject as Book ; a book read from the inventory
	EndIf
EndEvent

; Skyrim counts "Skill Books Read" when a skill book is read for the first time (and gives its level).
Function BookClosed()
	int now = Game.QueryStat("Skill Books Read")
	If now > skillBooksRead && bookPct > 0.0
		Book b = equippedBook
		If !b
			b = openedBook
		EndIf
		If b && b.GetSkill() >= 0
			GiveSkillXP(ActorValueInfo.GetActorValueInfoByID(b.GetSkill()), bookPct)
		EndIf
	EndIf
	skillBooksRead = now
	equippedBook = None
	openedBook = None
EndFunction

; pct % of the experience the skill needs for its next level.
Function GiveSkillXP(ActorValueInfo avi, float pct)
	If avi && avi.IsSkill()
		int level = avi.GetBaseValue(PlayerRef) as int
		avi.AddSkillExperience(avi.GetExperienceForLevel(level) * pct / 100.0)
	EndIf
EndFunction

; ============================================================ summons and Drain Knowledge (0.6.0)
; power: 1 = Spider Call (two spiders), 2 = Raise Bones (one skeleton). Both are lesser powers, so
; using one again while its summons are still out does nothing.
Function UsePower(int power)
	If power == 1
		If !StillOut(spiderA) && !StillOut(spiderB)
			spiderA = Summon(SummonSpider, -35.0)
			spiderB = Summon(SummonSpider, 35.0)
		EndIf
	ElseIf power == 2
		If !StillOut(lichSkeleton)
			lichSkeleton = Summon(SummonSkeleton, 0.0)
		EndIf
	ElseIf power == 3 ; Bone Ship (Kinship with the dead): five skeletons, once a day
		If DailyReady(power)
			BoneShip()
		EndIf
	ElseIf power == 4 ; Summon Foxy (Foxy's spirit)
		Dismiss(foxyRef)
		foxyRef = Summon(FoxyActor, 0.0)
		float life = 0.0
		If foxyRef
			foxyRef.SetActorValue("Health", FoxyHealth as float)
			life = PerkSummon(foxyRef, FoxySpell)
		EndIf
		PowerLog(power, "Health " + FoxyHealth + ", " + (life as int) + " s")
	ElseIf power == 5 ; Friend-onach (The atronach returns): costs Stamina, grows with it
		SummonFriendOnach()
	ElseIf power == 6 ; Mechanical Defenders: three constructs by your level, once a day
		If DailyReady(power)
			int band = 0
			int lvl = PlayerRef.GetLevel()
			While band + 1 < DefenderBandLevel.Length && lvl >= DefenderBandLevel[band + 1]
				band += 1
			EndWhile
			Summon(DefenderActor[DefenderBandA[band]], -35.0)
			Summon(DefenderActor[DefenderBandB[band]], 35.0)
			Summon(DefenderActor[DefenderBandC[band]], 0.0)
			PowerLog(power, "level " + lvl + ", from level " + DefenderBandLevel[band] + ": " + DefenderActor[DefenderBandA[band]].GetName() + ", " 				+ DefenderActor[DefenderBandB[band]].GetName() + ", " + DefenderActor[DefenderBandC[band]].GetName())
		EndIf
	ElseIf power == 7 ; Vigilants of Stendarr (Feared by the daedra): two, once a day
		If DailyReady(power)
			Summon(VigilantActor, -35.0)
			Summon(VigilantActor, 35.0)
			PowerLog(power, "two Vigilants")
		EndIf
	ElseIf power == 8 ; Return to Rest (The lonely Khajiit ghost A): once a day
		If WAY_Native.Loaded() && DailyReady(power)
			ReturnToRest()
		EndIf
	ElseIf power == 9 ; Call of Winter (One with the snow B Mastery): every 12 hours
		If DailyReady(power)
			CallOfWinter()
		EndIf
	ElseIf power == 10 ; Minor Oblivion Gate (Scamps for chores B): a spell, no daily limit (0.20.0)
		((self as ReferenceAlias) as WAY_ChainAuras).OpenGate()
	ElseIf power == 11 ; Summon the Legion (Kinship with the dead A Mastery, 0.21.0): once a day; using it again
		; while the Legion is out sends it back without using up the day
		WAY_Army legion = GetOwningQuest() as WAY_Army
		If legion.LegionOut()
			legion.Dismiss("sent back")
		ElseIf DailyReady(power)
			legion.SummonLegion()
		EndIf
	ElseIf power == 12 ; Rally the Legion (given while the Legion is out): with its commander, or around you
		(GetOwningQuest() as WAY_Army).ToggleRally()
	ElseIf power == 13 ; Summon the Swarm (Kinship with the dead B Mastery, 0.22.0): as the Legion
		WAY_Army swarm = GetOwningQuest() as WAY_Army
		If swarm.SwarmOut()
			swarm.Dismiss("sent back")
		ElseIf DailyReady(power)
			swarm.SummonSwarm()
		EndIf
	ElseIf power == 15 ; Call Pack (Conquered werewolves, 0.28.0): at night, once a day (its own timer)
		CallPack()
	ElseIf power == 14 ; Breach of Oblivion (Scamps for chores B Mastery, 0.23.0): once a day; using it again
		; while the gate is open closes it without using up the day
		WAY_ChainAuras auras = (self as ReferenceAlias) as WAY_ChainAuras
		If auras.BreachOpen()
			auras.CloseBreach("closed early")
		ElseIf DailyReady(power)
			auras.OpenBreach()
		EndIf
	EndIf
EndFunction

; Bone Ship (0.17.1): the five skeletons are placed by script (outside the summon limit), so the game
; doesn't run the player's Conjuration perks on them. They get them here instead: the duration perks
; (vanilla Necromancy, Ordinator, Kinship A...) through the game's own perk function, the spell
; perks put on raised undead (Dark Souls and the like), and this mod's summon boosts.
Function BoneShip()
	float life = 60.0
	If WAY_Native.Loaded() && BoneShipSpell
		life = WAY_Native.GetPerkSpellDuration(BoneShipSpell, 60.0)
	EndIf
	string extra = ""
	int k = 0
	While k < 5
		Actor s = Summon(BoneShipSkeleton, -60.0 + 30.0 * k)
		If s
			(s as WAY_SummonedActor).SetLifetime(life)
			If WAY_Native.Loaded() && BoneShipSpell
				extra = WAY_Native.ApplyPerkReanimateSpell(BoneShipSpell, s)
			EndIf
			BoostSummon(s)
		EndIf
		k += 1
	EndWhile
	string note = "five skeletons for " + (life as int) + " s"
	If extra != ""
		note += ", each with " + extra
	EndIf
	PowerLog(3, note)
EndFunction

; Summon Foxy / Friend-onach (0.17.2): like Bone Ship, a summon placed by script gets the player's
; Conjuration perks: its time after the duration perks (through the game's own perk function), and
; this mod's summon boosts that fit it. Returns its time in seconds.
float Function PerkSummon(Actor s, Spell sp)
	WAY_SummonedActor w = s as WAY_SummonedActor
	If !w
		return 0.0
	EndIf
	float life = w.Lifetime
	If WAY_Native.Loaded() && sp
		life = WAY_Native.GetPerkSpellDuration(sp, w.Lifetime)
	EndIf
	w.SetLifetime(life)
	BoostSummon(s)
	return life
EndFunction

; Return to Rest (0.18.0): every hostile undead within RestMeters dies, unless it's essential (quests
; need those). Bosses (a dungeon's boss, a unique undead, a dragon priest) burn in sunlight instead.
Function ReturnToRest()
	Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, RestMeters * 70.0) ; 70 units = 1 m
	Spell sun = Chains().ChainSunlight
	int rested = 0
	int burning = 0
	int i = 0
	While i < near.Length
		Actor a = near[i]
		If a && !a.IsDead() && Matches(a, ActorTypeUndead) && !a.IsEssential()
			If IsBoss(a)
				sun.Cast(PlayerRef, a)
				burning += 1
			Else
				a.Kill(PlayerRef)
				rested += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	PowerLog(8, rested + " undead laid to rest, " + burning + " bosses burning")
EndFunction

bool Function IsBoss(Actor a)
	ActorBase b = a.GetLeveledActorBase()
	return a.HasRefType(BossRefType) || (b && b.IsUnique()) || a.GetRace() == DragonPriestRace
EndFunction

; Call of Winter (0.18.0): three frost atronachs and six ice wraiths (60 s, outside the summon limit),
; with this mod's summon boosts that fit them (One with the snow's, for the atronachs).
Function CallOfWinter()
	int k = 0
	While k < 3
		BoostSummon(Summon(WinterAtronach, -40.0 + 40.0 * k))
		k += 1
	EndWhile
	k = 0
	While k < 6
		BoostSummon(Summon(WinterWraith, -75.0 + 30.0 * k))
		k += 1
	EndWhile
	PowerLog(9, "three frost atronachs and six ice wraiths")
EndFunction

; WAY_ChainAuras.Refresh (0.18.0): the chain perks' powers come and go with their parts.
Function SetChainPowers(bool returnToRest, bool winter, bool priest)
	GivePower(ReturnToRestPower, returnToRest)
	GivePower(WinterPower, winter)
	priestOn = priest
	UpdateShoutWatch() ; Reading the dragon tongue B Mastery's dragon priest needs the shouts
EndFunction

Function GivePower(Spell p, bool on)
	If !p
		return
	EndIf
	If on && !PlayerRef.HasSpell(p)
		PlayerRef.AddSpell(p)
	ElseIf !on && PlayerRef.HasSpell(p)
		PlayerRef.RemoveSpell(p)
	EndIf
EndFunction

; Testing page: Health down to 9%, then Second Heart checks at once.
Function TestSecondHeart()
	((self as ReferenceAlias) as WAY_ChainAuras).TestSecondHeart()
EndFunction

; Once a day (24 in-game hours since the last use). Too soon: a note, and a spell's Magicka back.
bool Function DailyReady(int power)
	If !powerUsedAt || powerUsedAt.Length < 16 ; 0.18.0: room for the chain perks' powers (a 0.17 save had 8)
		float[] old = powerUsedAt
		powerUsedAt = new float[16]
		int i = 0
		While i < 16
			powerUsedAt[i] = -10.0
			If old && i < old.Length
				powerUsedAt[i] = old[i]
			EndIf
			i += 1
		EndWhile
	EndIf
	float now = Utility.GetCurrentGameTime()
	float days = 1.0
	If GoodPowerHours && power - 3 < GoodPowerHours.Length
		days = GoodPowerHours[power - 3] / 24.0
	EndIf
	float wait = powerUsedAt[power] + days - now
	If wait > 0.0 && !testNoDaily
		int hours = Math.Ceiling(wait * 24.0)
		Debug.Notification(GoodPowerName[power - 3] + "can be used again in " + hours + " hours.")
		If GoodPowerCost[power - 3] > 0
			PlayerRef.RestoreActorValue("Magicka", GoodPowerCost[power - 3] as float)
		EndIf
		PowerLog(power, "too soon (" + hours + " hours to go)")
		return false
	EndIf
	powerUsedAt[power] = now
	return true
EndFunction

; Friend-onach: 15 Stamina; Health = half your maximum Stamina; +1 damage per 5 Stamina (its perk adds
; Variable09 to its attacks and spells).
Function SummonFriendOnach()
	float stamina = PlayerRef.GetActorValue("Stamina")
	If stamina < FriendOnachStamina as float
		Debug.Notification("You need " + FriendOnachStamina + " Stamina to summon the Friend-onach.")
		PowerLog(5, "not enough Stamina")
		return
	EndIf
	float maxStamina = stamina
	float pct = PlayerRef.GetActorValuePercentage("Stamina")
	If pct > 0.0
		maxStamina = stamina / pct
	EndIf
	PlayerRef.DamageActorValue("Stamina", FriendOnachStamina as float)
	Dismiss(friendOnachRef)
	friendOnachRef = Summon(FriendOnachActor, 0.0)
	If friendOnachRef
		int health = (maxStamina / 2.0) as int
		int extra = (maxStamina / FriendOnachPerDamage) as int
		friendOnachRef.SetActorValue("Health", health as float)
		friendOnachRef.SetActorValue("Variable09", extra as float)
		float life = PerkSummon(friendOnachRef, FriendOnachSpell)
		PowerLog(5, "Health " + health + ", " + extra + " more damage (maximum Stamina " + maxStamina as int + "), " + (life as int) + " s")
	EndIf
EndFunction

; The one already out leaves (with the summoning flash) before a new one comes.
Function Dismiss(Actor a)
	If StillOut(a)
		(a as WAY_SummonedActor).Banish()
	EndIf
EndFunction

Function PowerLog(int power, string what)
	If WAY_Native.Loaded()
		WAY_Native.Log(GoodPowerName[power - 3] + ": " + what)
	EndIf
EndFunction

; Testing page: once-a-day powers can be used again right away (until turned back on).
bool Function TestNoDaily()
	return testNoDaily
EndFunction

Function SetTestNoDaily(bool on)
	testNoDaily = on
EndFunction

Event OnActorAction(int actionType, Actor akActor, Form source, int slot)
	If akActor != PlayerRef
		return
	EndIf
	If actionType == 4 ; a shout
		If talosChance > 0.0 && !StillOut(talosGhostRef) && Utility.RandomFloat(0.0, 100.0) < talosChance
			talosGhostRef = Summon(TalosGhost, 0.0)
		EndIf
		If Hurt("bad_the_fus_mishap") && Roll(FusChance)
			FusMishap()
		EndIf
		If priestOn && !StillOut(dragonPriestRef) ; Reading the dragon tongue B Mastery (0.18.0)
			dragonPriestRef = Summon(DragonPriestActor, 0.0)
			BoostSummon(dragonPriestRef)
			If WAY_Native.Loaded()
				WAY_Native.Log("Reading the dragon tongue: a dragon priest answers your shout")
			EndIf
		EndIf
	ElseIf actionType == 2 && slot < 2 && (source as Spell) ; a spell from either hand (not scrolls or staffs)
		If Hurt("bad_magic_makes_you_sick") && Roll(MagicFireChance)
			MagicFireSpell.Cast(PlayerRef, PlayerRef)
		EndIf
	EndIf
EndEvent

bool Function StillOut(Actor a)
	return a && !a.IsDisabled() && !a.IsDead()
EndFunction

; Places one summon 150 units in front of the player (turned by angle degrees), with the summoning
; flash first, like vanilla summons. WAY_SummonedActor sends it away after 30 seconds.
Actor Function Summon(ActorBase who, float angle)
	If !who
		return None
	EndIf
	float a = PlayerRef.GetAngleZ() + angle
	ObjectReference fx = PlayerRef.PlaceAtMe(SummonFX, 1, false, true)
	fx.MoveTo(PlayerRef, 150.0 * Math.Sin(a), 150.0 * Math.Cos(a), 0.0)
	fx.Enable()
	Utility.Wait(0.33)
	Actor summoned = fx.PlaceAtMe(who, 1, false, true) as Actor
	summoned.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ())
	summoned.Enable()
	return summoned
EndFunction

; Drain Knowledge: pct % of a level to one random skill.
Function DrainKnowledgeTick(float pct)
	string all = "OneHanded,TwoHanded,Marksman,Block,Smithing,HeavyArmor,LightArmor,Pickpocket,Lockpicking,"
	all += "Sneak,Alchemy,Speechcraft,Alteration,Conjuration,Destruction,Illusion,Restoration,Enchanting"
	string[] skills = StringUtil.Split(all, ",")
	GiveSkillXP(ActorValueInfo.GetActorValueInfoByName(skills[Utility.RandomInt(0, skills.Length - 1)]), pct)
EndFunction

; ============================================================ kills (from WAY_WatchEffect)
Function NoteHit(Actor target, Form source)
	int i = hitActor.Find(target)
	If i < 0
		i = hitNext
		hitNext = (hitNext + 1) % hitActor.Length
		hitActor[i] = target
	EndIf
	hitSource[i] = source
EndFunction

Function OnPlayerKill(Actor victim)
	Form source = None
	int i = hitActor.Find(victim)
	If i >= 0
		source = hitSource[i]
		hitActor[i] = None
		hitSource[i] = None
	EndIf
	If killXpPct > 0.0 && victim.HasKeyword(ActorTypeNPC)
		GiveSkillXP(ActorValueInfo.GetActorValueInfoByName(SkillOf(source)), killXpPct)
	EndIf
	If rechargePct > 0.0 && victim.HasKeyword(ActorTypeAnimal)
		Recharge(1, "RightItemCharge")
		Recharge(0, "LeftItemCharge")
	EndIf
	If soulTrapOn && !Afraid("undead") ; the necromancers' fear: no soul gems get filled
		TrapSoulOf(victim)
	EndIf
	If vampireDustExtra > 0 && (victim.HasKeyword(VampireKeyword) || victim.IsInFaction(VampireFaction))
		victim.AddItem(VampireDust, vampireDustExtra, true) ; A vampire friend: more dust on the body
	EndIf
	ConquerKill(victim) ; Stage 5a (0.26.0): bandits fleeing, exploding vampires
	CountFearKill(victim)
	Chains().CountKill(victim, source)
EndFunction

; The Good moments' chains (Stage 4 step 2): the second script on this alias.
WAY_GoodChains Function Chains()
	return (self as ReferenceAlias) as WAY_GoodChains
EndFunction

; The skill a weapon or spell trains ("" for fists and unknown sources).
string Function SkillOf(Form source)
	Weapon w = source as Weapon
	If w
		return w.GetSkill()
	EndIf
	MagicEffect fx = None
	Spell s = source as Spell
	Scroll sc = source as Scroll
	If s
		fx = s.GetNthEffectMagicEffect(s.GetCostliestEffectIndex())
	ElseIf sc
		fx = sc.GetNthEffectMagicEffect(sc.GetCostliestEffectIndex())
	EndIf
	If fx
		return fx.GetAssociatedSkill()
	EndIf
	return ""
EndFunction

; hand: 0 left, 1 right (SKSE WornObject). The charge itself is set through the item-charge actor value.
Function Recharge(int hand, string chargeAV)
	float maxCharge = WornObject.GetItemMaxCharge(PlayerRef, hand, 0)
	If maxCharge <= 0.0
		return
	EndIf
	float charge = WornObject.GetItemCharge(PlayerRef, hand, 0) + maxCharge * rechargePct / 100.0
	If charge > maxCharge
		charge = maxCharge
	EndIf
	PlayerRef.SetActorValue(chargeAV, charge)
EndFunction

; Like vanilla Soul Trap's script (magicSoulTrapFXScript): once the victim is dead, TrapSoul fills a
; fitting empty soul gem if the player carries one.
Function TrapSoulOf(Actor victim)
	int tries = 0
	While !victim.IsDead() && tries < 30
		Utility.Wait(0.1)
		tries += 1
	EndWhile
	If PlayerRef.TrapSoul(victim)
		SoulCaptureSound.Play(PlayerRef)
		Game.AdvanceSkill("Conjuration", SoulTrap.GetMagickaCost())
	EndIf
EndFunction

; ============================================================ fears (Stage 3)
bool Function Afraid(string which)
	If !fearStage
		return false
	EndIf
	int i = FearKeys.Find(which)
	return i >= 0 && fearStage[i] == 1
EndFunction

bool Function Conquered(string which)
	If !fearStage
		return false
	EndIf
	int i = FearKeys.Find(which)
	return i >= 0 && fearStage[i] == 3
EndFunction

; "While fighting them" globals: on for a fear's penalty (afraid) and for its Conquered perk.
bool Function FightCounts(int i)
	return FightGlobals[i] && (fearStage[i] == 1 || fearStage[i] == 3)
EndFunction

; for the MCM
int Function FearCount()
	return FearKeys.Length
EndFunction

int Function FearStageOf(int i)
	If !fearStage || i < 0 || i >= FearKeys.Length
		return 0
	EndIf
	return fearStage[i]
EndFunction

int Function FearProgress(int i)
	If !fearStage || i < 0 || i >= FearKeys.Length
		return 0
	EndIf
	return fearKills[i]
EndFunction

; ============================================================ Stage 5 build 5a (0.26.0)
; The Conquered perks' "later" parts (Docs/Stage5_Conquered_Later_Spec.md). The spells are found by their
; permanent IDs (Tools/formids.json; saves keep old property values), once.
Spell conqFlee
Spell conqSun
Spell conqBlast

Function LoadConquerSpells()
	If !conqFlee
		conqFlee = Game.GetFormFromFile(0x000C59, "WhoAreYou.esp") as Spell  ; WAY_SpConqFlee
		conqSun = Game.GetFormFromFile(0x000C5A, "WhoAreYou.esp") as Spell   ; WAY_SpConqBurningSun
		conqBlast = Game.GetFormFromFile(0x000C5B, "WhoAreYou.esp") as Spell ; WAY_SpConqSunBlast
	EndIf
EndFunction

bool Function IsConquerSpell(Form f)
	return f && conqFlee && (f == conqFlee || f == conqSun || f == conqBlast)
EndFunction

; ============================================================ Stage 5 build 5b (0.27.0)
; From WAY_WatchEffect: `killer` (not the player) killed `victim` near the player. When the killer is one of the
; player's summons or raised dead: Conquered daedra, a Dremora warrior where it fell; Conquered undead, if the
; killer is undead, the victim rises for 30 s (its own kills can raise others).
Actor[] risen
Actor[] dremoras

Function SummonKill(Actor victim, Actor killer)
	If !fearStage || !victim || !killer
		return
	EndIf
	bool daedra = Conquered("daedra")
	bool undead = Conquered("undead")
	If !daedra && !undead
		return
	EndIf
	If !WAY_Native.IsPlayerSummon(killer)
		ConquerLog("kill: " + killer.GetDisplayName() + " isn't your summon")
		return
	EndIf
	If !victim.IsHostileToActor(PlayerRef)
		ConquerLog("kill: " + victim.GetDisplayName() + " wasn't hostile to you")
		return
	EndIf
	ConquerLog("kill: your " + killer.GetDisplayName() + " killed " + victim.GetDisplayName() + " (daedra " + daedra + ", undead " + undead + ", undead killer " + IsUndeadMinion(killer) + ", can rise " + CanRise(victim) + ")")
	If daedra
		SpawnDremora(victim)
	EndIf
	If undead && IsUndeadMinion(killer) && CanRise(victim)
		RiseVictim(victim)
	EndIf
EndFunction

; An undead summon, a raised dead (the raising spell's keyword) or one of the risen victims.
bool Function IsUndeadMinion(Actor a)
	return a.HasKeyword(ActorTypeUndead) || a.HasMagicEffectWithKeyword(SummonUndeadKeyword) || (risen && risen.Find(a) >= 0)
EndFunction

; "If they are able to be": a living enemy that isn't essential, a dragon, a daedra, a Dwemer machine or a ghost.
bool Function CanRise(Actor a)
	If a.IsEssential() || a.HasKeyword(ActorTypeUndead)
		return false
	EndIf
	int[] kinds = new int[4]
	kinds[0] = 0x035D59 ; ActorTypeDragon
	kinds[1] = 0x013797 ; ActorTypeDaedra
	kinds[2] = 0x01397A ; ActorTypeDwarven
	kinds[3] = 0x0D205E ; ActorTypeGhost
	int i = 0
	While i < kinds.Length
		Keyword k = Game.GetFormFromFile(kinds[i], "Skyrim.esm") as Keyword
		If k && a.HasKeyword(k)
			return false
		EndIf
		i += 1
	EndWhile
	return true
EndFunction

; A free slot in `list` (None, or someone who died or left); -1 if all are taken. The player marks a slot taken
; while its ally is on the way.
int Function FreeSlot(Actor[] list)
	int i = 0
	While i < list.Length
		Actor a = list[i]
		If !a || (a != PlayerRef && (a.IsDead() || a.IsDisabled()))
			return i
		EndIf
		i += 1
	EndWhile
	return -1
EndFunction

; Vanilla Dread Zombie's raise for 30 s, cast by the player; its own spell may have more raised at once, so your
; summons stay (the Conquered perk's entry). At most 4 risen at once.
Function RiseVictim(Actor victim)
	If !risen
		risen = new Actor[4]
	EndIf
	Spell rise = Game.GetFormFromFile(0x000C5C, "WhoAreYou.esp") as Spell ; WAY_SpConqRise
	int slot = FreeSlot(risen)
	If !rise || slot < 0
		ConquerLog("undead: " + victim.GetDisplayName() + " can't rise (4 risen already)")
		return
	EndIf
	risen[slot] = PlayerRef
	int tries = 0
	While !victim.IsDead() && tries < 30
		Utility.Wait(0.1)
		tries += 1
	EndWhile
	Utility.Wait(1.0) ; the body has to be down before it can rise
	rise.Cast(PlayerRef, victim)
	risen[slot] = victim
	ConquerLog("undead: " + victim.GetDisplayName() + " rises for 30 s")
EndFunction

; A weak Dremora warrior where the enemy fell, with the summoning flash. It's placed, not summoned (no summon
; limit), and leaves after 2 minutes out of combat (WAY_SummonedActor). At most 3 at once.
Function SpawnDremora(Actor victim)
	If !dremoras
		dremoras = new Actor[3]
	EndIf
	ActorBase warrior = Game.GetFormFromFile(0x000C5D, "WhoAreYou.esp") as ActorBase ; WAY_ConqDremora
	int slot = FreeSlot(dremoras)
	If !warrior || slot < 0
		ConquerLog("daedra: no Dremora (3 out already)")
		return
	EndIf
	dremoras[slot] = PlayerRef
	ObjectReference fx = victim.PlaceAtMe(SummonFX, 1, false, true)
	fx.Enable()
	Utility.Wait(0.33)
	Actor d = fx.PlaceAtMe(warrior, 1, false, true) as Actor
	d.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ())
	d.Enable()
	dremoras[slot] = d
	ConquerLog("daedra: a Dremora warrior where " + victim.GetDisplayName() + " fell")
EndFunction

; ============================================================ Stage 5 build 5d (0.29.0): frostbite venom
; From WAY_WatchEffect when anything dies: a dead frostbite spider (any size) ends up with 1 to 5 bottles of
; vanilla's Frostbite Venom. Its own death item (one bottle, two for a giant) lands first, so this tops it up to the
; roll and never takes any away.
Function SpiderVenom(Actor spider)
	If !spider || !fearStage || !Conquered("spiders") || FearWeight(spider, FearKeys.Find("spiders")) <= 0
		return
	ElseIf WAY_Native.IsPlayerSummon(spider)
		return
	EndIf
	Utility.Wait(1.0)
	Potion venom = Game.GetFormFromFile(0x0E41B8, "Skyrim.esm") as Potion ; FrostbiteVenom
	If !venom
		return
	EndIf
	int have = spider.GetItemCount(venom)
	int want = Utility.RandomInt(1, 5)
	If want > have
		spider.AddItem(venom, want - have, true)
	EndIf
	ConquerLog("spiders: " + spider.GetDisplayName() + " carries " + spider.GetItemCount(venom) + " bottles of venom (had " + have + ", rolled " + want + ")")
EndFunction

; ============================================================ Stage 5 build 5c (0.28.0): friendly animals
; The Conquered abilities of wolves, bears and werewolves and the power Call Pack, by their permanent IDs: a save
; made before 0.28.0 keeps a ConquerAbilities list without them.
Spell Function ConquerSpellOf(int i)
	If i < 0 || i >= FearKeys.Length
		return None
	ElseIf i < ConquerAbilities.Length && ConquerAbilities[i]
		return ConquerAbilities[i]
	EndIf
	int id = 0
	If FearKeys[i] == "wolves"
		id = 0x000C64 ; WAY_Ab_conquered_wolves
	ElseIf FearKeys[i] == "bears"
		id = 0x000C65 ; WAY_Ab_conquered_bears
	ElseIf FearKeys[i] == "werewolves"
		id = 0x000C66 ; WAY_Ab_conquered_werewolves
	EndIf
	If id
		return Game.GetFormFromFile(id, "WhoAreYou.esp") as Spell
	EndIf
	return None
EndFunction

Spell Function CallPackPower()
	return Game.GetFormFromFile(0x000C6C, "WhoAreYou.esp") as Spell ; WAY_PowerCallPack
EndFunction

Faction Function TamedFaction()
	return Game.GetFormFromFile(0x000C6A, "WhoAreYou.esp") as Faction ; WAY_TamedFaction
EndFunction

; After a load: a fear conquered in an older version gets its Conquered ability (and Call Pack) now.
Function ConquerCatchUp()
	If !fearStage
		return
	EndIf
	int i = 0
	While i < fearStage.Length
		If fearStage[i] == 3
			Spell ability = ConquerSpellOf(i)
			If ability && !PlayerRef.HasSpell(ability)
				PlayerRef.AddSpell(ability, false)
			EndIf
			If FearKeys[i] == "werewolves" && CallPackPower() && !PlayerRef.HasSpell(CallPackPower())
				PlayerRef.AddSpell(CallPackPower(), true)
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

bool Function BeastsOn()
	return fearStage && (Conquered("wolves") || Conquered("bears") || Conquered("werewolves"))
EndFunction

; Which of the three fears' kinds `a` is (its index in FearKeys), or -1. Werebears count as werewolves.
int Function BeastFear(Actor a)
	int f = FearKeys.Find("wolves")
	If FearWeight(a, f) > 0
		return f
	EndIf
	f = FearKeys.Find("bears")
	If FearWeight(a, f) > 0
		return f
	EndIf
	f = FearKeys.Find("werewolves")
	If FearWeight(a, f) > 0
		return f
	EndIf
	return -1
EndFunction

; A wild one: not unique (quest characters such as the Companions), essential, a summon or a follower.
bool Function Wild(Actor a)
	Faction summons = Game.GetFormFromFile(0x000922, "WhoAreYou.esp") as Faction ; WAY_SummonFaction
	return !a.IsEssential() && !a.GetActorBase().IsUnique() && !a.IsPlayerTeammate() && !WAY_Native.IsPlayerSummon(a) \
		&& !(summons && a.IsInFaction(summons))
EndFunction

; From WAY_WatchEffect when the watcher reaches `a`, and for everyone near when a beast fear is conquered.
Function NoteBeast(Actor a)
	If !a || a == PlayerRef || a.IsDead()
		return
	EndIf
	Faction tamed = TamedFaction()
	If !tamed
		return
	EndIf
	bool isTamed = a.IsInFaction(tamed)
	If !isTamed && !BeastsOn()
		return
	EndIf
	int f = BeastFear(a)
	bool want = f >= 0 && fearStage && fearStage[f] == 3
	If !want
		If isTamed
			Untame(a, tamed) ; a Reset: it goes back to how it was
		EndIf
		return
	EndIf
	If !isTamed
		If !Wild(a)
			return
		EndIf
		Tame(a, tamed)
	EndIf
	If FearKeys[f] == "bears"
		BearGift(a)
	EndIf
EndFunction

; Its old Aggression, Confidence and Assistance go into its rank (Aggression x 32 + Confidence x 4 + Assistance).
; Aggression 0: it never starts a fight; Assistance 2: it helps its allies (you) when they fight near it.
Function Tame(Actor a, Faction tamed)
	int old = (a.GetBaseActorValue("Aggression") as int) * 32 + (a.GetBaseActorValue("Confidence") as int) * 4 \
		+ (a.GetBaseActorValue("Assistance") as int)
	a.AddToFaction(tamed)
	a.SetFactionRank(tamed, old)
	a.SetActorValue("Aggression", 0.0)
	a.SetActorValue("Assistance", 2.0)
	If a.IsInCombat()
		a.StopCombat()
	EndIf
	a.StopCombatAlarm()
	ConquerLog("beasts: " + a.GetDisplayName() + " is friendly now")
EndFunction

Function Untame(Actor a, Faction tamed)
	int old = a.GetFactionRank(tamed)
	a.RemoveFromFaction(tamed)
	If old >= 0
		a.SetActorValue("Aggression", (old / 32) as float)
		a.SetActorValue("Confidence", ((old % 32) / 4) as float)
		a.SetActorValue("Assistance", (old % 4) as float)
	EndIf
	ConquerLog("beasts: " + a.GetDisplayName() + " is wild again")
EndFunction

; Everyone within the watcher's reach (60 m), right when a beast fear is conquered.
Function TameNear()
	Actor[] near = WAY_Native.GetActorsNear(PlayerRef, 60.0 * 70.0)
	int i = 0
	While i < near.Length
		NoteBeast(near[i])
		i += 1
	EndWhile
EndFunction

; The bears' gift: a friendly bear met while you aren't fighting, 15%, at most once a game day. It walks up to
; you with honey (vanilla's Honey) and 10 Bear Claws.
int bearGiftDay = -1

Function BearGift(Actor bear)
	int today = Utility.GetCurrentGameTime() as int
	If today == bearGiftDay || PlayerRef.IsInCombat() || bear.IsInCombat() || Utility.RandomInt(1, 100) > 15
		return
	EndIf
	bearGiftDay = today
	ConquerLog("bears: " + bear.GetDisplayName() + " comes over with a gift")
	bear.PathToReference(PlayerRef, 1.0)
	Form honey = Game.GetFormFromFile(0x10394D, "Skyrim.esm")  ; FoodHoney
	Form claws = Game.GetFormFromFile(0x06BC02, "Skyrim.esm")  ; BearClaws
	Debug.Notification("A friendly bear brings you a gift.")
	PlayerRef.AddItem(honey, 1)
	PlayerRef.AddItem(claws, 10)
EndFunction

; Call Pack (Conquered werewolves): from 8 pm to 6 am, once a day (its own timer, so the day isn't used up when
; it's refused); six werewolves at your level fight for you for 60 seconds.
float callPackAt = -10.0

Function CallPack()
	float now = Utility.GetCurrentGameTime()
	float hour = (now - Math.Floor(now)) * 24.0
	If hour >= 6.0 && hour < 20.0
		Debug.Notification("Call Pack answers only at night, from 8 pm to 6 am.")
		ConquerLog("Call Pack: daytime (" + (hour as int) + ":00)")
		return
	EndIf
	float wait = callPackAt + 1.0 - now
	If wait > 0.0 && !testNoDaily
		Debug.Notification("Call Pack can be used again in " + Math.Ceiling(wait * 24.0) + " hours.")
		ConquerLog("Call Pack: too soon")
		return
	EndIf
	callPackAt = now
	ActorBase wolf = Game.GetFormFromFile(0x000C6B, "WhoAreYou.esp") as ActorBase ; WAY_PackWerewolf
	float angle = -75.0
	While angle <= 75.0
		Summon(wolf, angle)
		angle += 30.0
	EndWhile
	ConquerLog("Call Pack: six werewolves")
EndFunction

; For the MCM: the Stage 5 extras on now ("none" if no fear with one is conquered).
string Function ConquerExtras()
	string s = ""
	If Conquered("bandits")
		s += "bandits flee, "
	EndIf
	If Conquered("forsworn")
		s += "Forsworn flee, "
	EndIf
	If Conquered("thalmor")
		s += "Thalmor souls, "
	EndIf
	If Conquered("vampires")
		s += "Burning Sun, "
	EndIf
	If Conquered("falmer")
		s += "Falmer lose you (5 s after a hit), "
	EndIf
	If Conquered("spiders")
		s += "stomping, venom x3 (1 to 5 bottles), "
	EndIf
	If Conquered("daedra")
		s += "Dremora warriors, "
	EndIf
	If Conquered("undead")
		s += "risen victims, "
	EndIf
	If Conquered("wolves")
		s += "friendly wolves, "
	EndIf
	If Conquered("bears")
		s += "friendly bears, "
	EndIf
	If Conquered("werewolves")
		s += "friendly werewolves, Call Pack, "
	EndIf
	If s == ""
		return "none"
	EndIf
	return StringUtil.Substring(s, 0, StringUtil.GetLength(s) - 2)
EndFunction

bool Function ConquerLogOn()
	return fearStage && (Conquered("daedra") || Conquered("undead")) && WAY_Native.ResearchLogOn()
EndFunction

Function ConquerLog(string line)
	If WAY_Native.ResearchLogOn()
		WAY_Native.Log("Conquered " + line)
	EndIf
EndFunction

; From WAY_WatchEffect: the player hit `target` with a weapon, spell or scroll.
; Vampires: every hit gives Burning Sun (a new hit restarts it). The Forsworn: 10% a hit, the one hit flees for 15 s.
Function ConquerHit(Actor target)
	If !fearStage || !target || target.IsDead()
		return
	EndIf
	If target.IsPlayerTeammate() || !target.IsHostileToActor(PlayerRef)
		return ; 0.38.2: only enemies; a follower (Serana) or a bystander hit by mistake never burns or flees
	EndIf
	If Conquered("falmer") && FearWeight(target, FearKeys.Find("falmer")) > 0
		Auras().FalmerHit() ; 0.30.0 (Stage 5e): for 5 s the Falmer can't detect you while you sneak
	EndIf
	bool vampire = Conquered("vampires") && FearWeight(target, FearKeys.Find("vampires")) > 0
	bool forsworn = Conquered("forsworn") && Utility.RandomInt(1, 100) <= WAY_Balance.bad_the_forsworn_ambush__conq_flee_chance() && FearWeight(target, FearKeys.Find("forsworn")) > 0
	If !vampire && !forsworn
		return
	EndIf
	LoadConquerSpells()
	If vampire && conqSun
		conqSun.Cast(PlayerRef, target)
	EndIf
	If forsworn && conqFlee
		conqFlee.Cast(PlayerRef, target)
		ConquerLog("Forsworn: " + target.GetDisplayName() + " flees for 15 s")
	EndIf
EndFunction

; From OnPlayerKill (the chances: Tools/balance.json). Bandits: 15% a kill, the nearest other bandit fighting you within 20 m flees for 15 s.
; Vampires: 10% a kill, the body bursts into sunlight (VampireBlast).
Function ConquerKill(Actor victim)
	If !fearStage || !victim
		return
	EndIf
	If Conquered("bandits") && Utility.RandomInt(1, 100) <= WAY_Balance.bad_the_bandit_raid__conq_flee_chance()
		int bandits = FearKeys.Find("bandits")
		If FearWeight(victim, bandits) > 0
			Actor other = NearestOfFear(bandits, victim, 20.0)
			LoadConquerSpells()
			If other && conqFlee
				conqFlee.Cast(PlayerRef, other)
				ConquerLog("bandits: " + other.GetDisplayName() + " flees for 15 s")
			EndIf
		EndIf
	EndIf
	If Conquered("vampires") && Utility.RandomInt(1, 100) <= WAY_Balance.bad_the_vampire_in_the_nursery__conq_explode_chance() && FearWeight(victim, FearKeys.Find("vampires")) > 0
		VampireBlast(victim)
	EndIf
	If Conquered("thalmor") && FearWeight(victim, FearKeys.Find("thalmor")) > 0
		ThalmorSoul(victim)
	EndIf
EndFunction

; Stage 8 (0.36.0), the Thalmor conquered: a filled black soul gem for each one you kill, and the Conjuration
; experience of a Soul Trap (its cost in Skyrim.esm, 107, as skill use).
Function ThalmorSoul(Actor victim)
	Form gem = Game.GetFormFromFile(0x02E504, "Skyrim.esm") ; SoulGemBlackFilled
	If gem
		PlayerRef.AddItem(gem, 1, true)
	EndIf
	Game.AdvanceSkill("Conjuration", 107.0)
	Debug.Notification("You deny them the afterlife: a black soul gem. ")
	ConquerLog("Thalmor: " + victim.GetDisplayName() + " gave a black soul gem and Conjuration experience")
EndFunction

; The nearest living actor of fear `fear`'s kind fighting the player within `meters` of the player (not notThis).
Actor Function NearestOfFear(int fear, Actor notThis, float meters)
	Actor[] near = WAY_Native.GetHostilesNear(PlayerRef, meters * 70.0) ; 70 units = 1 m
	Actor best = None
	float bestDist = 0.0
	int i = 0
	While i < near.Length
		Actor a = near[i]
		If a && a != notThis && a.IsInCombat() && FearWeight(a, fear) > 0
			float d = a.GetDistance(PlayerRef)
			If !best || d < bestDist
				best = a
				bestDist = d
			EndIf
		EndIf
		i += 1
	EndWhile
	return best
EndFunction

; A flash of light at the body (vanilla Turn Undead's mass explosion, no damage of its own), then 150 sun damage
; and Burning Sun to every hostile undead (and vampire) within 5 m of it.
Function VampireBlast(Actor victim)
	LoadConquerSpells()
	Explosion flash = Game.GetFormFromFile(0x08C1AC, "Skyrim.esm") as Explosion ; ExplosionTurnUndeadMass01
	If flash
		victim.PlaceAtMe(flash)
	EndIf
	int vampires = FearKeys.Find("vampires")
	Actor[] near = WAY_Native.GetHostilesNear(victim, 5.0 * 70.0)
	int hit = 0
	int i = 0
	While i < near.Length
		Actor a = near[i]
		If a && a != victim && (a.HasKeyword(ActorTypeUndead) || FearWeight(a, vampires) > 0)
			If conqBlast
				conqBlast.Cast(PlayerRef, a)
			EndIf
			If conqSun
				conqSun.Cast(PlayerRef, a)
			EndIf
			hit += 1
		EndIf
		i += 1
	EndWhile
	ConquerLog("vampires: " + victim.GetDisplayName() + " exploded, " + hit + " undead hit")
EndFunction

Function CountFearKill(Actor victim)
	int i = 0
	While i < FearKeys.Length
		If fearStage[i] == 1 || fearStage[i] == 2 ; keeps counting toward Conquered after overcoming
			int w = FearWeight(victim, i)
			If w > 0
				AddFearProgress(i, w)
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

; How many kills this actor is worth for fear i (0 = not one of "them").
int Function FearWeight(Actor a, int fear)
	If !a || fear < 0
		return 0
	EndIf
	If FearKeys[fear] == "magic"
		If IsMagicUser(a)
			return 1
		EndIf
		return 0
	EndIf
	int best = 0
	int k = 0
	While k < MatchForms.Length
		If MatchFears[k] == fear && MatchWeights[k] > best && Matches(a, MatchForms[k])
			best = MatchWeights[k]
		EndIf
		k += 1
	EndWhile
	k = 0
	While k < DlcFear.Length && k < dlcForm.Length
		If DlcFear[k] == fear && DlcWeight[k] > best && dlcForm[k] && Matches(a, dlcForm[k])
			best = DlcWeight[k]
		EndIf
		k += 1
	EndWhile
	return best
EndFunction

bool Function Matches(Actor a, Form f)
	Faction fa = f as Faction
	If fa
		return a.IsInFaction(fa)
	EndIf
	Race r = f as Race
	If r
		If a.GetRace() == r
			return true
		EndIf
		int k = KindRaces.Find(r) ; 0.37.0: the same kind from the DLC or another mod (WhoAreYou.dll)
		return k >= 0 && k < KindKeywords.Length && KindKeywords[k] && a.HasKeyword(KindKeywords[k])
	EndIf
	Keyword kw = f as Keyword
	If kw
		return a.HasKeyword(kw)
	EndIf
	return false
EndFunction

; The melted magician (decision 3): a person (or a Hagraven) who fights with Destruction or
; Conjuration (necromancy is Conjuration): a spell they know or hold in a hand.
bool Function IsMagicUser(Actor a)
	If a.GetRace() == HagravenRace
		return true
	EndIf
	If !a.HasKeyword(ActorTypeNPC)
		return false
	EndIf
	If CombatSpell(a.GetEquippedSpell(0)) || CombatSpell(a.GetEquippedSpell(1))
		return true
	EndIf
	ActorBase b = a.GetLeveledActorBase()
	int n = b.GetSpellCount()
	int i = 0
	While i < n
		If CombatSpell(b.GetNthSpell(i))
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

bool Function CombatSpell(Spell s)
	If !s
		return false
	EndIf
	MagicEffect fx = s.GetNthEffectMagicEffect(s.GetCostliestEffectIndex())
	return fx && MagicSchools.Find(fx.GetAssociatedSkill()) >= 0
EndFunction

Function AddFearProgress(int i, int n)
	fearKills[i] = fearKills[i] + n
	If fearStage[i] == 1 && fearKills[i] >= FearOvercomeAt[i]
		Overcome(i)
	EndIf
	If fearStage[i] == 2 && fearKills[i] >= FearConquerAt[i] ; Conquered counts the total, not more after overcoming
		Conquer(i)
	EndIf
EndFunction

; Stage 3 step 2: the fear's Conquered perk (wolves, bears, werewolves: the notification only, for now).
Function Conquer(int i)
	fearStage[i] = 3
	Spell ability = ConquerSpellOf(i)
	If ability
		PlayerRef.AddSpell(ability, false)
	EndIf
	If FearKeys[i] == "werewolves" && CallPackPower()
		PlayerRef.AddSpell(CallPackPower(), true) ; 0.28.0: the power Call Pack
	EndIf
	Debug.Notification("Fear conquered: " + FearNames[i])
	SendFearsToPlugin()
	UpdateSummonBoost()
	UpdateFoes()
	If FearKeys[i] == "wolves" || FearKeys[i] == "bears" || FearKeys[i] == "werewolves"
		TameNear() ; 0.28.0: the ones already around you turn friendly now
		Auras().Refresh()
	EndIf
EndFunction

Function UpdateSummonBoost()
	summonBoostOn = false
	int k = 0
	While k < SummonBoostFear.Length && !summonBoostOn
		summonBoostOn = BoostOn(k)
		k += 1
	EndWhile
EndFunction

; A summon boost is on when its fear is conquered or a Good moment gives it.
bool Function BoostOn(int k)
	return Conquered(SummonBoostFear[k]) || (summonGood && k < summonGood.Length && summonGood[k])
EndFunction

; Is `a` the kind this boost is for? Kinship with the dead: undead, and raised dead (they keep their
; race, but carry the raising spell's effect); One with the snow: frost atronachs.
bool Function BoostFits(Actor a, int k)
	Form kind = None
	If k < SummonBoostKind.Length
		kind = SummonBoostKind[k]
	EndIf
	If !kind
		return true
	ElseIf kind == ActorTypeUndead && a.HasMagicEffectWithKeyword(SummonUndeadKeyword)
		return true
	EndIf
	return Matches(a, kind)
EndFunction

; From WAY_WatchEffect: the watcher cloak reached someone. If it's the player's summon (or raised
; dead), each conquered fear that makes summons stronger puts its ability on it.
Function NoteSummon(Actor a)
	bool counting = Chains().WantsSummons() ; Kinship with the dead / Scamps for chores count summons (0.11.2)
	If !(summonBoostOn || counting) || !a || a == PlayerRef || !WAY_Native.Loaded() || !WAY_Native.IsPlayerSummon(a)
		return
	EndIf
	If counting
		Chains().NoteSummon(a)
	EndIf
	BoostSummon(a)
EndFunction

; Each summon boost that's on and fits `a` puts its ability on it (and its extra Health / Stamina).
; Also used for the Bone Ship skeletons, which the game doesn't count as summons.
Function BoostSummon(Actor a)
	If !summonBoostOn || !a
		return
	EndIf
	int k = 0
	While k < SummonBoostFear.Length
		If BoostOn(k) && !a.HasSpell(SummonBoost[k]) && BoostFits(a, k)
			a.AddSpell(SummonBoost[k], false)
			BoostStats(a, k)
		EndIf
		k += 1
	EndWhile
EndFunction

; Good chains (0.15.0): some boosts also give the summon a % more Health / Stamina (once, when the
; boost goes on; summons don't last, so it never needs taking off).
Function BoostStats(Actor a, int k)
	If SummonBoostHealthPct && k < SummonBoostHealthPct.Length && SummonBoostHealthPct[k] > 0
		a.ModActorValue("Health", a.GetBaseActorValue("Health") * SummonBoostHealthPct[k] / 100.0)
	EndIf
	If SummonBoostStaminaPct && k < SummonBoostStaminaPct.Length && SummonBoostStaminaPct[k] > 0
		a.ModActorValue("Stamina", a.GetBaseActorValue("Stamina") * SummonBoostStaminaPct[k] / 100.0)
	EndIf
EndFunction

Function Overcome(int i)
	fearStage[i] = 2
	If FearAbilities[i]
		PlayerRef.RemoveSpell(FearAbilities[i])
	EndIf
	If FightGlobals[i]
		FightGlobals[i].SetValue(0.0)
	EndIf
	Debug.Notification("You have overcome your fear of " + FearNames[i])
	SendFearsToPlugin()
	UpdateItemFilter()
EndFunction

; Trapped in a cave: Skyrim counts "Dungeons Cleared" when a dungeon's "cleared" message shows.
Function CheckCaves()
	int i = FearKeys.Find("caves")
	If i < 0 || !fearStage || fearStage[i] == 0
		return
	EndIf
	int cleared = Game.QueryStat("Dungeons Cleared") - cavesBase
	If cleared > fearKills[i]
		AddFearProgress(i, cleared - fearKills[i])
	EndIf
EndFunction

; 1 while the player's location is a dungeon, cave, mine, crypt...: the cave fear's conditions also
; need the player to be indoors (IsInInterior), so a dungeon's outside part doesn't count.
Function UpdateUnderground()
	bool under = false
	Location here = PlayerRef.GetCurrentLocation()
	If here
		int k = 0
		While k < UndergroundTypes.Length && !under
			under = here.HasKeyword(UndergroundTypes[k])
			k += 1
		EndWhile
	EndIf
	UndergroundGlobal.SetValue(under as float)
	DwemerGlobal.SetValue((here && here.HasKeyword(DwemerRuin)) as float) ; the Dwemer trap (indoors is checked by its conditions)
EndFunction

; From WAY_WatchEffect: someone near the player started fighting. Kept only if a "while fighting
; them" fear (still on) cares about them; checked every 2 seconds until they stop.
Function NoteFoe(Actor a)
	If !fearStage || !a || foes.Find(a) >= 0 || !a.IsHostileToActor(PlayerRef)
		return
	EndIf
	bool wanted = false
	int i = 0
	While i < FightGlobals.Length && !wanted
		wanted = FightCounts(i) && FearWeight(a, i) > 0
		i += 1
	EndWhile
	int slot = foes.Find(None)
	If wanted && slot >= 0
		foes[slot] = a
		UpdateFoes()
	EndIf
EndFunction

Function UpdateFoes()
	bool any = false
	int i = 0
	While i < foes.Length
		Actor a = foes[i]
		If a && (a.IsDead() || a.IsDisabled() || !a.Is3DLoaded() || !a.IsInCombat() || !a.IsHostileToActor(PlayerRef))
			foes[i] = None
		ElseIf a
			any = true
		EndIf
		i += 1
	EndWhile
	int f = 0
	While f < FightGlobals.Length
		If FightGlobals[f]
			bool fighting = false
			If FightCounts(f)
				int k = 0
				While k < foes.Length && !fighting
					fighting = foes[k] && FearWeight(foes[k], f) > 0
					k += 1
				EndWhile
			EndIf
			FightGlobals[f].SetValue(fighting as float)
		EndIf
		f += 1
	EndWhile
	foePolling = any
	If any
		RegisterForSingleUpdate(2.0)
	EndIf
EndFunction

Event OnUpdate()
	UpdateFoes()
	ShopTick()
EndEvent

; The fears' item penalties. Returns true when the item was taken away.
bool Function FearItemCheck(Form item, int count, ObjectReference ref, ObjectReference source)
	; Kidnapped by necromancers: a filled gem with no source, at the moment a gem left (GIST's swap)
	SoulGem gem = item as SoulGem
	If gem && !source && !ref && Afraid("undead") && gem.GetSoulSize() > 0
		If JustNow(gemGoneAt)
			UndoSoulFill(gem, count, gemGone, gemGoneCount)
			gemGoneAt = -100.0
			return true
		EndIf
		gemCame = gem
		gemCameCount = count
		gemCameAt = Utility.GetCurrentRealTime()
		return false
	EndIf
	If !source
		return false
	EndIf
	Actor body = source as Actor
	If body && !body.IsDead()
		return false ; pickpocketing, a follower's pack, a reward
	EndIf
	; The bear attack: pelts and claws stay on the bear
	If body && Afraid("bears") && BearParts.Find(item) >= 0 && FearWeight(body, FearKeys.Find("bears")) > 0
		PlayerRef.RemoveItem(item, count, true, body)
		Debug.Notification("You can't bring yourself to touch it.")
		return true
	EndIf
	; (The bandit raid's loot is cut before you see it: bodies in BanditBodyDied, camp chests by WhoAreYou.dll.)
	return false
EndFunction

; Loot the bandit fear cuts: never notes, keys, weapons or armor, so a quest item is never lost.
bool Function LootKind(Form item)
	If item == Gold001 || item as Potion || item as Ingredient || item as Ammo || item as SoulGem
		return true
	EndIf
	return item as MiscObject && item.HasKeyword(GemKeyword)
EndFunction

; The haunted house: a spell that conjures an atronach or a Dremora. 0.37.0: with WhoAreYou.dll, any spell that
; summons a daedra (it decides by the creature, so a mod's summoned draugr with the shock keyword doesn't count).
bool Function SummonsDaedra(Spell sp)
	int n = sp.GetNumEffects()
	bool byKind = SummonDaedraKind && WAY_Native.Loaded()
	int i = 0
	While i < n
		MagicEffect fx = sp.GetNthEffectMagicEffect(i)
		If byKind && fx && fx.HasKeyword(SummonDaedraKind)
			return true
		EndIf
		int k = 0
		While !byKind && fx && k < DaedraSummonKeywords.Length
			If fx.HasKeyword(DaedraSummonKeywords[k])
				return true
			EndIf
			k += 1
		EndWhile
		i += 1
	EndWhile
	return false
EndFunction

; ============================================================ soul trap block (0.7.1)
; Docs/Soul_Trap_Block_Plan.md. Two parts, because soul trap mods work in two ways:
; - WhoAreYou.dll makes Actor.TrapSoul fail for the player while the fear is on (vanilla soul trap,
;   and Azura's Star / the Black Star with GIST). It tells us with the mod event WAY_SoulTrapBlocked.
; - Script-based mods like GIST swap an empty gem for a filled one themselves: that swap is undone
;   here. A filled gem from a chest, a shop, a quest or the console isn't a swap, so it stays filled.
float Property SOUL_SWAP_SECONDS = 2.0 AutoReadOnly

; Within the last SOUL_SWAP_SECONDS (real time restarts with the game, so a saved time can be ahead).
bool Function JustNow(float t)
	float d = Utility.GetCurrentRealTime() - t
	return d >= 0.0 && d < SOUL_SWAP_SECONDS
EndFunction

; Tells WhoAreYou.dll which of its fear parts are on (it forgets them on every load).
Function SendFearsToPlugin()
	If WAY_Native.Loaded()
		WAY_Native.SetSoulTrapBlocked(Afraid("undead"))
		float cut = 0.0
		If Afraid("bandits")
			cut = BanditLootCut
		EndIf
		WAY_Native.SetBanditLootCut(cut, BanditCamp, GemKeyword)
		float bonus = 0.0
		If Conquered("bandits")
			bonus = ConquerBanditBonus
		EndIf
		WAY_Native.SetBanditLootBonus(bonus)
		float summonCast = 0.0
		If Conquered("undead")
			summonCast = ConquerUndeadCast
		EndIf
		WAY_Native.SetSummonCastSpeed(summonCast, SummonUndeadKeyword)
		float venom = 1.0
		If Conquered("spiders")
			venom = 3.0 ; 0.29.0 (Stage 5d): Frostbite Venom on your weapon is three times as strong
		EndIf
		WAY_Native.SetVenomBoost(venom, Game.GetFormFromFile(0x0E41B8, "Skyrim.esm") as Potion) ; FrostbiteVenom
	EndIf
EndFunction

Event OnSoulTrapBlocked(string eventName, string strArg, float numArg, Form sender)
	SoulMessage()
EndEvent

Function SoulMessage()
	float since = Utility.GetCurrentRealTime() - soulMsgAt
	If since < 0.0 || since > 3.0 ; GIST may try a star and then a gem: one message
		Debug.Notification("You can't bring yourself to keep the soul.")
	EndIf
	soulMsgAt = Utility.GetCurrentRealTime()
EndFunction

Function SoulGemGone(Form gem, int count)
	If gem == selfRemoved && selfRemovedCount > 0
		selfRemovedCount -= count ; our own UndoSoulFill taking the filled gem back
		return
	EndIf
	If JustNow(gemCameAt)
		UndoSoulFill(gemCame, gemCameCount, gem, count)
		gemCameAt = -100.0
		return
	EndIf
	gemGone = gem
	gemGoneCount = count
	gemGoneAt = Utility.GetCurrentRealTime()
EndFunction

; Take the filled gem back and return the gem that left.
Function UndoSoulFill(Form filled, int filledCount, Form gone, int goneCount)
	If !filled || !gone
		return
	EndIf
	If selfRemoved != filled
		selfRemovedCount = 0
	EndIf
	selfRemoved = filled
	selfRemovedCount += filledCount
	PlayerRef.RemoveItem(filled, filledCount, true)
	PlayerRef.AddItem(gone, goneCount, true)
	SoulMessage()
EndFunction

; ============================================================ bandit bodies (0.7.2)
; From WAY_WatchEffect.OnDying, whoever the killer: while you fear bandits, part of a bandit's gold,
; gems, potions, ingredients, arrows and soul gems is gone before you loot the body. A short wait
; first, so the death items (the gold bandits carry) are on the body.
Function BanditBodyDied(Actor a)
	If !Afraid("bandits") || FearWeight(a, FearKeys.Find("bandits")) <= 0
		return
	EndIf
	Utility.Wait(0.5)
	int n = a.GetNumItems()
	Form[] items = new Form[64]
	int k = 0
	int i = 0
	While i < n && k < items.Length
		Form f = a.GetNthForm(i)
		If f && LootKind(f)
			items[k] = f
			k += 1
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < k
		int cut = CutCount(a.GetItemCount(items[i]))
		If cut > 0
			a.RemoveItem(items[i], cut, true)
		EndIf
		i += 1
	EndWhile
EndFunction

; How many of `count` the bandit fear takes (BanditLootCut %, the remainder by chance).
int Function CutCount(int count)
	float cut = count * BanditLootCut / 100.0
	int n = cut as int
	If Utility.RandomFloat(0.0, 1.0) < cut - n
		n += 1
	EndIf
	return n
EndFunction

; ============================================================ MCM testing tools (0.7.2)
; Called by WAY_MCM: adding to a count runs at once; spawning, going somewhere and gear run when the
; menu closes (WAY_MCM.OnConfigClose).

; Adds TestAdd to fear i's count, as if you had killed (or cleared) that many.
Function TestAddProgress(int i)
	If !fearStage || i < 0 || i >= FearKeys.Length || fearStage[i] == 0
		return
	EndIf
	TestAddCount(i, TestAdd)
EndFunction

; Gives the player fear i as if it were in the story: its penalty, its count from 0, and the kill
; watcher if the story didn't already give it.
Function TestAddFear(int i)
	If !fearStage || i < 0 || i >= FearKeys.Length || fearStage[i] != 0
		return
	EndIf
	AddBonus("fear", i as float, FearKeys[i], 0)
	If FearAbilities[i]
		PlayerRef.AddSpell(FearAbilities[i], false)
	EndIf
	If WatcherAbility && !PlayerRef.HasSpell(WatcherAbility)
		PlayerRef.AddSpell(WatcherAbility, false)
		testWatcher = true
	EndIf
EndFunction

; ============================================================ injuries: the moment parts (0.9.2)
; True while the player has this injury or loss (from the story or the Testing page).
bool Function Hurt(string oid)
	int i = InjuryKey.Find(oid)
	return i >= 0 && i < InjuryAbility.Length && PlayerRef.HasSpell(InjuryAbility[i])
EndFunction

; A pct% chance (always, while the Testing page's "Chances always happen" is on).
bool Function Roll(int pct)
	return testAlways || Utility.RandomInt(0, 99) < pct
EndFunction

; Turns the watches on or off for the injuries the player has: on load, when the story is written,
; when the Testing page adds one, and on Reset.
Function UpdateInjuryWatch()
	UpdateShoutWatch()
	bool sick = Hurt("bad_magic_makes_you_sick")
	If sick
		RegisterForActorAction(2)
	Else
		UnregisterForActorAction(2)
	EndIf
	UpdateJumpWatch()
	If WAY_Native.Loaded()
		float slow = 1.0
		If sick
			slow = CastSlow
		EndIf
		WAY_Native.SetCastSlow(slow)
		bool botched = Hurt("bad_alchemy_disaster")
		WAY_Native.SetCraftWatch(Hurt("bad_melted_the_forge"), botched)
		float loss = 0.0
		If botched && testAlways
			loss = 100.0
		ElseIf botched
			loss = HarvestLoss
		EndIf
		WAY_Native.SetHarvestLoss(loss)
	EndIf
	ShopTick()
EndFunction

; Down the stairs: every jump costs Stamina (you can still jump with less).
Function UpdateJumpWatch()
	If Hurt("bad_down_the_stairs")
		RegisterForAnimationEvent(PlayerRef, "JumpUp")
	Else
		UnregisterForAnimationEvent(PlayerRef, "JumpUp")
	EndIf
EndFunction

Event OnAnimationEvent(ObjectReference akSource, string asEventName)
	If asEventName == "JumpUp" && akSource == PlayerRef && Hurt("bad_down_the_stairs")
		PlayerRef.DamageActorValue("Stamina", JumpStamina)
	EndIf
EndEvent

; Ate the alchemist's shop: every AlchShopEvery seconds a random ingredient effect. Updates don't run
; while a menu is open, so it never happens in one.
Function ShopTick()
	If !Hurt("bad_ate_the_alchemist_s_shop")
		nextShopAt = 0.0
		return
	EndIf
	float now = Utility.GetCurrentRealTime()
	If nextShopAt <= 0.0 || nextShopAt - now > AlchShopEvery ; first time, or a new session's clock
		nextShopAt = now + AlchShopEvery
	ElseIf now >= nextShopAt - 0.5
		AlchShopEffect()
		nextShopAt = now + AlchShopEvery
	EndIf
	If !foePolling ; otherwise OnUpdate already comes every 2 seconds
		RegisterForSingleUpdate(nextShopAt - now)
	EndIf
EndFunction

Function AlchShopEffect()
	AlchShopSpells[Utility.RandomInt(0, AlchShopSpells.Length - 1)].Cast(PlayerRef, PlayerRef)
EndFunction

; The Fus mishap: FusCount mudcrabs and/or small spiders come out in front of you and attack.
Function FusMishap()
	If !fusSpawned
		fusSpawned = new Actor[32]
	EndIf
	int i = 0
	While i < fusSpawned.Length
		If fusSpawned[i] && (fusSpawned[i].IsDead() || !fusSpawned[i].Is3DLoaded())
			fusSpawned[i].Delete()
			fusSpawned[i] = None
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < FusCount
		float a = PlayerRef.GetAngleZ() - 40.0 + i * 80.0 / FusCount
		float d = 150.0 + Utility.RandomFloat(0.0, 100.0)
		Actor crab = PlayerRef.PlaceAtMe(FusCreatures[Utility.RandomInt(0, FusCreatures.Length - 1)], 1) as Actor
		If crab
			crab.MoveTo(PlayerRef, d * Math.Sin(a), d * Math.Cos(a), 0.0)
			crab.StartCombat(PlayerRef)
			int slot = fusSpawned.Find(None)
			If slot >= 0
				fusSpawned[slot] = crab
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

; WhoAreYou.dll: something was made at a forge ("forge") or a potion/poison at an alchemy lab ("alchemy").
Event OnCrafted(string eventName, string strArg, float numArg, Form sender)
	If strArg == "forge" && Hurt("bad_melted_the_forge")
		If sender && Roll(ForgeDaggerChance)
			PlayerRef.RemoveItem(sender, 1, true)
			PlayerRef.AddItem(IronDagger, 1)
		EndIf
		If Roll(ForgeFireChance)
			craftFire = true
		EndIf
	ElseIf strArg == "alchemy" && Hurt("bad_alchemy_disaster") && Roll(AlchemyMishapChance)
		craftMishap = true
	EndIf
EndEvent

; WhoAreYou.dll took back what a plant gave (Alchemy disaster).
Event OnHarvestLost(string eventName, string strArg, float numArg, Form sender)
	Debug.Notification("It crumbled in your hands. You got nothing.")
EndEvent

; 0.24.14: WhoAreYou.dll broke a locked chest open (The useful lockpick B Mastery).
Event OnLockHit(string eventName, string strArg, float numArg, Form sender)
	Debug.Notification("The lock gave way under the blow.")
EndEvent

; 0.24.16: Kinship with the dead B. You raised a corpse with a Novice or Apprentice spell (WhoAreYou.dll):
; numArg of the mod's weak skeletons rise beside you (WAY_SummonSkeleton, by its permanent ID; 30 seconds).
Event OnUndeadRaised(string eventName, string strArg, float numArg, Form sender)
	ActorBase skeleton = Game.GetFormFromFile(0x000924, "WhoAreYou.esp") as ActorBase
	If skeleton && numArg > 0.0
		Debug.Notification("Skeletons rise beside you to help.")
		Chains().SpawnBeside(skeleton, numArg as int)
	EndIf
EndEvent

; 0.25.0: Born to smith gave back materials (strArg: their names).
Event OnSmithRefund(string eventName, string strArg, float numArg, Form sender)
	Debug.Notification("Materials back: " + strArg)
EndEvent

; 0.25.0: Born to smith B / B Mastery: a weapon or armor made at a forge (sender) comes out Epic (numArg 1) or
; Legendary (2). The plain copy is swapped for one placed out of sight with that improvement.
Event OnSmithMade(string eventName, string strArg, float numArg, Form sender)
	If !sender || PlayerRef.GetItemCount(sender) < 1
		return
	EndIf
	float health = 1.5
	string label = "Epic"
	If numArg >= 2.0
		health = 1.6
		label = "Legendary"
	EndIf
	ObjectReference made = PlayerRef.PlaceAtMe(sender, 1, false, true)
	If !made
		return
	EndIf
	made.SetItemHealthPercent(health)
	PlayerRef.RemoveItem(sender, 1, true)
	PlayerRef.AddItem(made, 1, true)
	Debug.Notification(sender.GetName() + " came out " + label + ".")
	If WAY_Native.ResearchLogOn()
		WAY_Native.Log("Born to smith: " + sender.GetName() + " made " + label)
	EndIf
EndEvent

; 0.24.13: WhoAreYou.dll gave back ingredients a brew didn't use up (strArg: their names).
Event OnIngredientKept(string eventName, string strArg, float numArg, Form sender)
	Debug.Notification("Not used up: " + strArg)
EndEvent

; The game is paused while crafting, so the fire and the paralysis come when you leave the station.
Function CraftingDone()
	If craftFire
		craftFire = false
		ForgeFireSpell.Cast(PlayerRef, PlayerRef)
	EndIf
	If craftMishap
		craftMishap = false
		AlchemyMishapSpell.Cast(PlayerRef, PlayerRef)
	EndIf
EndFunction

; ---- Testing page: the moment parts
bool Function TestAlwaysOn()
	return testAlways
EndFunction

Function TestSetAlways(bool on)
	testAlways = on
	UpdateInjuryWatch()
EndFunction

Function TestAlchShop()
	AlchShopEffect()
EndFunction

Function TestFusMishap()
	FusMishap()
EndFunction

Function TestRawMeat()
	PlayerRef.AddItem(TestRawFood, 1)
EndFunction

Function TestMagicFire()
	MagicFireSpell.Cast(PlayerRef, PlayerRef)
EndFunction

; Testing page: gives the player injury i (its ability and script bonus) as if it were in the story.
Function TestAddInjury(int i)
	If i < 0 || i >= InjuryAbility.Length || PlayerRef.HasSpell(InjuryAbility[i])
		return
	EndIf
	If !testInjury
		testInjury = new bool[32]
	EndIf
	string before = StatsLine()
	PlayerRef.AddSpell(InjuryAbility[i], false)
	If InjuryScript[i] != ""
		AddBonus(InjuryScript[i], InjuryScriptValue[i] as float, "", 0)
	EndIf
	testInjury[i] = true
	UpdateInjuryWatch()
	If WAY_Native.Loaded()
		Utility.Wait(0.1)
		WAY_Native.Log("Testing page: added " + InjuryTitle[i] + "(has it: " + PlayerRef.HasSpell(InjuryAbility[i]) 			+ "). Before: " + before + " After: " + StatsLine())
	EndIf
EndFunction

; Testing: the numbers the injuries change, for WhoAreYou.log.
string Function StatsLine()
	return "Stamina " + PlayerRef.GetActorValue("Stamina") as int + ", Magicka " + PlayerRef.GetActorValue("Magicka") as int 		+ ", carry " + PlayerRef.GetActorValue("CarryWeight") as int + ", speed " + PlayerRef.GetActorValue("SpeedMult") 		+ ", stamina regen " + PlayerRef.GetActorValue("StaminaRateMult") + ", weapon speed " 		+ PlayerRef.GetActorValue("WeaponSpeedMult") + AttackSpeedInfo() + "."
EndFunction

string Function AttackSpeedInfo()
	If WAY_Native.Loaded()
		return ", attack speed " + WAY_Native.GetAttackSpeedInfo()
	EndIf
	return ""
EndFunction

Function TestAddAllInjuries()
	int i = 0
	While i < InjuryAbility.Length
		TestAddInjury(i)
		i += 1
	EndWhile
EndFunction

; 1 = from your story or the Testing page (the MCM shows it as added), 0 = not on.
int Function InjuryOn(int i)
	return PlayerRef.HasSpell(InjuryAbility[i]) as int
EndFunction

Function TestAddAllFears()
	int i = 0
	While i < FearKeys.Length
		TestAddFear(i)
		i += 1
	EndWhile
EndFunction

; The next number fear i is heading for: overcome, then conquer (0 once conquered).
int Function TestNextNumber(int i)
	If !fearStage || i < 0 || i >= FearKeys.Length
		return 0
	ElseIf fearStage[i] == 1
		return FearOvercomeAt[i]
	ElseIf fearStage[i] == 2
		return FearConquerAt[i]
	EndIf
	return 0
EndFunction

; Sets fear i's count to its next number (overcome or conquer) at once.
Function TestJump(int i)
	int target = TestNextNumber(i)
	If target > fearKills[i]
		TestAddCount(i, target - fearKills[i])
	EndIf
EndFunction

Function TestAddCount(int i, int n)
	If FearKeys[i] == "caves"
		cavesBase -= n ; CheckCaves counts Dungeons Cleared - cavesBase
		CheckCaves()
	Else
		AddFearProgress(i, n)
	EndIf
EndFunction

; Spawns fear i's test enemies a few steps in front of the player (the cave fear: go to Swindler's Den).
Function TestSpawnFor(int i)
	If i < 0 || i >= FearKeys.Length
		return
	EndIf
	If !TestSpawns[i]
		Debug.CenterOnCell(TestCell[0])
		return
	EndIf
	TestSpawnActors(TestSpawns[i], TestSpawnCounts[i], FearKeys[i] == "thalmor")
EndFunction

; count of who, side by side about 7 m in front of the player. attack: make them fight you (Thalmor patrols
; don't attack on sight).
Function TestSpawnActors(Form who, int count, bool attack = false)
	float a = PlayerRef.GetAngleZ()
	int k = 0
	While k < count
		ObjectReference r = PlayerRef.PlaceAtMe(who, 1)
		float side = (k - (count - 1) / 2.0) * 120.0
		r.MoveTo(PlayerRef, 500.0 * Math.Sin(a) + side * Math.Cos(a), 500.0 * Math.Cos(a) - side * Math.Sin(a), 0.0)
		Actor fighter = r as Actor
		If attack && fighter
			fighter.SetActorValue("Aggression", 1.0)
			fighter.StartCombat(PlayerRef)
		EndIf
		k += 1
	EndWhile
EndFunction

; Testing (0.38.3): a friendly vampire on your side, to test that the Conquered vampires' Burning Sun skips
; followers. The same fledgling as "Spawn a weak vampire", taken out of the vampire faction and made your teammate
; (it fights beside you; it doesn't follow you around). It's still a vampire to the mod: the Vampire keyword is on
; its race. Doesn't use the game's follower slot, so your own followers are left alone.
Function TestVampireFollower()
	Actor v = PlayerRef.PlaceAtMe(TestWeakVampire, 1) as Actor
	If !v
		return
	EndIf
	float a = PlayerRef.GetAngleZ()
	v.MoveTo(PlayerRef, 200.0 * Math.Sin(a), 200.0 * Math.Cos(a), 0.0)
	v.RemoveFromAllFactions()
	v.AddToFaction(Game.GetFormFromFile(0x000DB1, "Skyrim.esm") as Faction) ; PlayerFaction
	v.SetActorValue("Aggression", 0.0)
	v.SetRelationshipRank(PlayerRef, 3)
	v.SetPlayerTeammate(true)
	v.StopCombat()
	WAY_Native.Log("Testing: a vampire follower appeared (teammate " + v.IsPlayerTeammate() + ", hostile " + v.IsHostileToActor(PlayerRef) + ")")
EndFunction

; Testing: Good chains (0.16.0): 0 = three weak undead, 1 = a weak vampire
; 0.24.17 (5e research): over-encumbered without carrying anything (carry weight -1000; again to put it back).
bool testHeavy = false

bool Function TestHeavyOn()
	return testHeavy
EndFunction

Function TestHeavy()
	testHeavy = !testHeavy
	If testHeavy
		PlayerRef.ModActorValue("CarryWeight", -1000.0)
		WAY_Native.Log("Research: over-encumbered test on (carry weight -1000)")
	Else
		PlayerRef.ModActorValue("CarryWeight", 1000.0)
		WAY_Native.Log("Research: over-encumbered test off (carry weight back)")
	EndIf
EndFunction

Function TestSpawnWeak(int which)
	If which == 0
		TestSpawnActors(TestWeakUndead, 3)
	ElseIf which == 1
		TestSpawnActors(TestWeakVampire, 1)
	ElseIf which == 2
		TestSpawnActors(TestWeakDaedra, 3)
	ElseIf which == 5
		TestDeadBandit() ; 0.31.0
	ElseIf which == 6
		SpawnVaerminaGhost(PlayerRef) ; 0.32.0
	ElseIf which == 7
		SheogorathTeleport()
	ElseIf which == 8
		SheogorathBurst()
	ElseIf which == 9
		TestVampireFollower() ; 0.38.3
	ElseIf which == 4
		; 0.24.10: a hostile low-level fire mage (Skyrim.esm EncWarlockFire01ImperialM), to test Bending the
		; world B Mastery. Looked up by ID, so older saves get it too.
		Form mage = Game.GetFormFromFile(0x044CEB, "Skyrim.esm")
		If mage
			TestSpawnActors(mage, 1)
		EndIf
	Else
		TestSpawnActors(TestFox, 3)
	EndIf
EndFunction

; ============================================================ Stage 6b (0.32.0): Vaermina's pact
; From WAY_WatchEffect when the player kills someone: asleep (the game still says so, or they were seen asleep and
; never fought) and hostile before it all began (a bandit in bed, not a townsperson): a Nightmare Ghost rises where
; they fell and fights for you. At most 5; each fades after 30 s without a fight (WAY_SummonedActor IdleLeave).
Actor[] vaerminaGhosts
bool testVaerminaAll = false ; Testing page: every hostile kill counts as asleep

Function VaerminaKill(Actor victim, bool asleep, bool hostile)
	If !StartOn("vaermina") || !victim
		return
	EndIf
	If WAY_Native.ResearchLogOn()
		WAY_Native.Log("Vaermina: " + victim.GetDisplayName() + " died; asleep " + asleep + ", hostile " + hostile + ", test " + testVaerminaAll)
	EndIf
	If hostile && (asleep || testVaerminaAll)
		SpawnVaerminaGhost(victim)
	EndIf
EndFunction

Function SpawnVaerminaGhost(ObjectReference where)
	If !vaerminaGhosts
		vaerminaGhosts = new Actor[5]
	EndIf
	ActorBase ghost = Game.GetFormFromFile(0x000C79, "WhoAreYou.esp") as ActorBase ; WAY_VaerminaGhost
	int slot = FreeSlot(vaerminaGhosts)
	If !ghost || slot < 0
		If WAY_Native.ResearchLogOn()
			WAY_Native.Log("Vaermina: no ghost (5 out already)")
		EndIf
		return
	EndIf
	vaerminaGhosts[slot] = PlayerRef
	ObjectReference fx = where.PlaceAtMe(SummonFX, 1, false, true)
	fx.Enable()
	Utility.Wait(0.33)
	Actor g = fx.PlaceAtMe(ghost, 1, false, true) as Actor
	g.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ())
	g.Enable()
	vaerminaGhosts[slot] = g
	If WAY_Native.ResearchLogOn()
		WAY_Native.Log("Vaermina: a Nightmare Ghost rises (" + (slot + 1) + " of 5 slots)")
	EndIf
EndFunction

bool Function TestVaerminaAll()
	return testVaerminaAll
EndFunction

Function SetTestVaerminaAll(bool on)
	testVaerminaAll = on
EndFunction

; ============================================================ Stage 6c (0.32.0): Sheogorath's pact
; WAY_ChainAuras' timer calls these at random times (SheoTick). The houses: Tools/sheogorath_houses.py.
string Property SHEO_HOUSES = "Data/SKSE/Plugins/WhoAreYou/sheogorath_houses.json" AutoReadOnly
bool sheoAway = false

; Nothing that a 5-second trip could break: not fighting, not in a menu or a conversation, not riding, swimming,
; sitting or in a kill move, not during a scene (controls off), and not where the game won't let you fast travel.
bool Function SheogorathSafe()
	return !sheoAway && !PlayerRef.IsInCombat() && !Utility.IsInMenuMode() && !PlayerRef.IsOnMount() && !PlayerRef.IsSwimming() \
		&& PlayerRef.GetSitState() == 0 && !PlayerRef.IsInKillMove() && Game.IsMovementControlsEnabled() \
		&& Game.IsFastTravelControlsEnabled() && Game.IsFastTravelEnabled() && !PlayerRef.IsDead()
EndFunction

Function SheogorathTeleport()
	int houses = JValue.readFromFile(SHEO_HOUSES)
	If !houses || !JValue.isArray(houses) || JArray.count(houses) == 0
		return
	EndIf
	int row = JArray.getObj(houses, Utility.RandomInt(0, JArray.count(houses) - 1))
	ObjectReference houseDoor = Game.GetFormFromFile(JArray.getInt(row, 0), "Skyrim.esm") as ObjectReference
	If !houseDoor
		return
	EndIf
	sheoAway = true
	ObjectReference back = PlayerRef.PlaceAtMe(Game.GetFormFromFile(0x00003B, "Skyrim.esm")) ; XMarker
	float facing = PlayerRef.GetAngleZ()
	If WAY_Native.ResearchLogOn()
		WAY_Native.Log("Sheogorath: off to " + JArray.getStr(row, 5))
	EndIf
	Debug.Notification("Sheogorath wants to show you something.")
	Utility.Wait(1.0)
	PlayerRef.MoveTo(houseDoor, JArray.getFlt(row, 1), JArray.getFlt(row, 2), JArray.getFlt(row, 3))
	PlayerRef.SetAngle(0.0, 0.0, JArray.getFlt(row, 4))
	Utility.Wait(5.0)
	PlayerRef.MoveTo(back)
	PlayerRef.SetAngle(0.0, 0.0, facing)
	back.Delete()
	sheoAway = false
	Debug.Notification("...and back again.")
EndFunction

; Flames or frost, 50/50: 5 damage a second for 20 s, to you only (it can kill you), with the matching glow.
Function SheogorathBurst()
	bool fire = Utility.RandomInt(0, 1) == 0
	Spell burst
	EffectShader glow
	If fire
		burst = Game.GetFormFromFile(0x000C7A, "WhoAreYou.esp") as Spell ; WAY_SpSheoFlames
		glow = Game.GetFormFromFile(0x02ACD8, "Skyrim.esm") as EffectShader ; FireCloakFXShader
		Debug.Notification("Sheogorath sets you on fire!")
	Else
		burst = Game.GetFormFromFile(0x000C7B, "WhoAreYou.esp") as Spell ; WAY_SpSheoFrost
		glow = Game.GetFormFromFile(0x01F03A, "Skyrim.esm") as EffectShader ; FrostFXShader
		Debug.Notification("Sheogorath covers you in frost!")
	EndIf
	If WAY_Native.ResearchLogOn()
		string kind = "frost"
		If fire
			kind = "flames"
		EndIf
		WAY_Native.Log("Sheogorath: a burst of " + kind + " (5 a second for 20 s)")
	EndIf
	If burst
		burst.Cast(PlayerRef, PlayerRef)
	EndIf
	If glow
		glow.Play(PlayerRef, 20.0)
	EndIf
EndFunction

; Testing page: a pact on or off (whatever your past says), by its passive's name
Function TestPassive(string what)
	If StartOn(what)
		int i = startWhats.Find(what)
		startWhats[i] = ""
		Chains().UpdateReactions()
	Else
		AddStartWhat(what)
	EndIf
EndFunction

; ============================================================ 0.33.0: Namira's feed key (a setting)
; "Namira: feed with" on the Good moments page: the Activate button (the perk's Feed choice) or a key of your own.
; With the key, WAY_NamiraKeyGlobal is 1 (the perk's Feed choice is off) and the key feeds on the dead person
; under the crosshair. Both ways end in NamiraFeed (the perk's fragment calls it too).
bool namiraUseKey = false
int namiraKey = 34 ; G
Actor[] namiraFed
int namiraFedNext = 0

bool Function NamiraUseKey()
	return namiraUseKey
EndFunction

int Function NamiraKey()
	return namiraKey
EndFunction

Function SetNamiraUseKey(bool on)
	namiraUseKey = on
	GlobalVariable g = Game.GetFormFromFile(0x000C7C, "WhoAreYou.esp") as GlobalVariable ; WAY_NamiraKeyGlobal
	If g
		g.SetValue(on as float)
	EndIf
	UpdateNamiraKey()
EndFunction

Function SetNamiraKey(int code)
	namiraKey = code
	UpdateNamiraKey()
EndFunction

Function UpdateNamiraKey()
	UnregisterForAllKeys()
	If namiraUseKey && namiraKey > 0
		RegisterForKey(namiraKey)
	EndIf
EndFunction

Event OnKeyDown(int keyCode)
	If keyCode != namiraKey || !namiraUseKey || Utility.IsInMenuMode()
		return
	EndIf
	Perk hunger = Game.GetFormFromFile(0x000C70, "WhoAreYou.esp") as Perk ; WAY_Perk_daedric_namira
	Actor body = Game.GetCurrentCrosshairRef() as Actor
	Keyword person = Game.GetFormFromFile(0x013794, "Skyrim.esm") as Keyword ; ActorTypeNPC
	If !body || !hunger || !PlayerRef.HasPerk(hunger) || !body.IsDead() || !body.HasKeyword(person)
		return
	ElseIf namiraFed && namiraFed.Find(body) >= 0
		Debug.Notification("You have already fed on this body.")
		return
	EndIf
	NamiraFeed(body)
EndEvent

; The game's own feeding (it marks the body as eaten), then Namira's Feast (+10 Health, Stamina and Magicka for
; 30 s; again starts it over). The last 64 bodies are remembered for the key, which can't read "eaten".
Function NamiraFeed(Actor body)
	If !body
		return
	EndIf
	If !namiraFed
		namiraFed = new Actor[64]
	EndIf
	namiraFed[namiraFedNext] = body
	namiraFedNext = (namiraFedNext + 1) % 64
	PlayerRef.StartCannibal(body)
	Spell feast = Game.GetFormFromFile(0x000C72, "WhoAreYou.esp") as Spell ; WAY_SpNamiraFeast
	If feast
		PlayerRef.DispelSpell(feast)
		feast.Cast(PlayerRef, PlayerRef)
	EndIf
	If WAY_Native.ResearchLogOn()
		WAY_Native.Log("Namira: fed on " + body.GetDisplayName())
	EndIf
EndFunction

; Stage 6a (0.31.0) testing: Namira's pact on or off (its ability, by ID, whatever the past says), and a dead
; bandit to feed on (Skyrim.esm EncBandit01Melee2HNordM, killed by no one: no fear counts it).
Spell Function NamiraPact()
	return Game.GetFormFromFile(0x000C71, "WhoAreYou.esp") as Spell ; WAY_Ab_daedric_namira
EndFunction

bool Function TestNamiraOn()
	return NamiraPact() && PlayerRef.HasSpell(NamiraPact())
EndFunction

Function TestNamira()
	Spell pact = NamiraPact()
	If !pact
		return
	ElseIf PlayerRef.HasSpell(pact)
		PlayerRef.RemoveSpell(pact)
	Else
		PlayerRef.AddSpell(pact, false)
	EndIf
EndFunction

Function TestDeadBandit()
	ActorBase bandit = Game.GetFormFromFile(0x03CF5D, "Skyrim.esm") as ActorBase ; EncBandit01Melee2HNordM
	If !bandit
		return
	EndIf
	float angle = PlayerRef.GetAngleZ()
	Actor body = PlayerRef.PlaceActorAtMe(bandit)
	body.MoveTo(PlayerRef, 150.0 * Math.Sin(angle), 150.0 * Math.Cos(angle), 0.0)
	body.Kill()
EndFunction

; Build 4c (0.19.0): a Good moment's passive that WAY_GoodChains or WAY_ChainAuras runs.
Function AddStartWhat(string what)
	If !startWhats
		startWhats = new string[16]
	EndIf
	If startWhats.Find(what) < 0
		int i = startWhats.Find("")
		If i >= 0
			startWhats[i] = what
		EndIf
	EndIf
	Chains().UpdateReactions()
EndFunction

bool Function StartOn(string what)
	return startWhats && startWhats.Find(what) >= 0
EndFunction

; Testing page: Health down to 20%, then Shocking Comeback checks at once.
Function TestComeback()
	((self as ReferenceAlias) as WAY_ChainAuras).TestComeback()
EndFunction

; Testing page (1.0.2): as if a word wall had just taught a Word of Power (its Speech experience only).
Function TestWord()
	((self as ReferenceAlias) as WAY_ChainAuras).LearnedWord()
EndFunction

Function TestGate()
	((self as ReferenceAlias) as WAY_ChainAuras).TestGate()
EndFunction

; Testing page (0.23.0): Breach of Oblivion without the daily limit (or close it).
Function TestBreach()
	((self as ReferenceAlias) as WAY_ChainAuras).TestBreach()
EndFunction

WAY_ChainAuras Function Auras()
	return (self as ReferenceAlias) as WAY_ChainAuras
EndFunction

; Testing page (0.21.0): the Legion without the daily limit (or send it back) / its commander falls.
Function TestLegion()
	(GetOwningQuest() as WAY_Army).TestLegion()
EndFunction

Function TestLegionCommander()
	(GetOwningQuest() as WAY_Army).TestCommanderFalls()
EndFunction

; Testing page (0.22.0): the Swarm without the daily limit (or send it back) / six of its warriors fall.
Function TestSwarm()
	(GetOwningQuest() as WAY_Army).TestSwarm()
EndFunction

Function TestSwarmFall()
	(GetOwningQuest() as WAY_Army).TestSwarmFall()
EndFunction

Function TestSoulGear()
	PlayerRef.AddSpell(TestSoulTrap, false)
	PlayerRef.AddItem(TestSoulGem, 5)
EndFunction

Function TestAtronachSpell()
	PlayerRef.AddSpell(TestAtronach, false)
EndFunction
