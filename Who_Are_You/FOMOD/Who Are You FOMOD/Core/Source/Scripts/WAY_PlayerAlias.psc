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
{Vanilla SummonTargetFXActivator: the flash and sound of a summon.}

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
float talosChance = 0.0       ; % chance per shout of Talos' ghost warrior

; summons: one pair of spiders, one skeleton and one ghost at a time
Actor spiderA
Actor spiderB
Actor lichSkeleton
Actor talosGhostRef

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
	Setup()
	RestoreSpeech() ; a save can't be made mid-conversation, but never leave them lowered
	(GetOwningQuest() as WAY_Creator).OnGameLoaded()
EndEvent

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	(GetOwningQuest() as WAY_Creator).MarkBountyTargets()
EndEvent

Function Setup()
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
	RegisterForMenu("Dialogue Menu")
	RegisterForMenu("Book Menu")
	skillBooksRead = Game.QueryStat("Skill Books Read")
	UpdateItemFilter()
	SendCastSpeed()
	UpdateShoutWatch()
EndFunction

; Talos: SKSE reports every shout (actor action 4, "voice fire") only while the story has the ghost.
Function UpdateShoutWatch()
	If talosChance > 0.0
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
	EndIf
EndFunction

; True when the story has a casting-speed bonus but WhoAreYou.dll isn't loaded (MCM).
bool Function CastSpeedMissing()
	return castSpeedPct > 0.0 && !WAY_Native.Loaded()
EndFunction

; Item events only matter with a gold/ingredient/scroll bonus; otherwise only (rare) gold events come in.
Function UpdateItemFilter()
	RemoveAllInventoryEventFilters()
	If goldPct <= 0.0 && ingredientPct <= 0.0 && scrollPct <= 0.0
		AddInventoryEventFilter(Gold001)
	EndIf
EndFunction

; ============================================================ bonuses (from WAY_Creator)
; what: persuade, gold, ingredients, scrolls, books, kill_xp, recharge, soul_trap, drinks, cast_speed, talos_ghost,
; animals_ignore (nothing to do here: Kynareth's calm cloak does it). who: "" or "opposite_sex".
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
	ElseIf what == "talos_ghost"
		talosChance += value
		UpdateShoutWatch()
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
	UpdateItemFilter()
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
	If persuadeRaceCount > 0
		int i = persuadeRaces.Find(who.GetRace())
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
	EndIf
	return 0.0
EndFunction

; ============================================================ skill books, drinks
Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
	Potion drink = akBaseObject as Potion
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
	EndIf
EndFunction

Event OnActorAction(int actionType, Actor akActor, Form source, int slot)
	If actionType == 4 && akActor == PlayerRef && talosChance > 0.0 && !StillOut(talosGhostRef)
		If Utility.RandomFloat(0.0, 100.0) < talosChance
			talosGhostRef = Summon(TalosGhost, 0.0)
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
	If soulTrapOn
		TrapSoulOf(victim)
	EndIf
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
