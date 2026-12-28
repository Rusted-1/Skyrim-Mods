Scriptname WAY_MCM extends SKI_ConfigBase
{Who Are You? - Mod Configuration Menu: shows the player's story, what each part gives, the
bonuses actually applied, plus testing tools.
Attach to quest WAY_MCMQuest.}

WAY_Creator Property Creator Auto

bool openCreatorOnClose = false

; Option ids of each step's question / answer cell on the page, so highlight and select can tell
; which step was touched.
int[] questionIds
int[] answerIds
int[] fearIds ; "Your fears" rows, one per fear slot (-1 = not shown)
; Testing tools (0.7.2): shown when the "Testing tools" install option was picked (0.7.3: it installs
; TESTING_PATH). Spawning, going somewhere and gear wait for the menu to close.
string Property TESTING_PATH = "Data/SKSE/Plugins/WhoAreYou/testing.json" AutoReadOnly
int[] spawnIds
int[] addIds
int[] jumpIds
int[] fearAddIds
int addAllId = -1
int[] injuryAddIds
int addAllInjuriesId = -1
int[] momentIds            ; Testing page, injury moments: 0 chances always, 1 shop, 2 Fus, 3 raw meat, 4 fire
int[] goodAddIds           ; Testing page, Good moments (0.10.0): one row per moment built so far
string Property TESTING_PAGE = "Testing " AutoReadOnly
string Property GOOD_TEST_PAGE = "Testing: Good moments " AutoReadOnly  ; its own page: SkyUI allows 128 options a page
string Property GOOD_PAGE = "Good moments " AutoReadOnly          ; Stage 4 step 2: the chains' goals and choices
string Property CHAIN_TEST_PAGE = "Testing: Good chains " AutoReadOnly
int[] chainRowIds          ; Good moments pages (0.11.0), one slot per chain: its title row
int[] chainAIds            ; "Take the first perk"
int[] chainBIds            ; "Take the second perk"
int[] chainAddIds          ; Testing: add to the count
int[] chainJumpIds         ; Testing: jump to the goal
int popupId = -1
int speedHookId = -1       ; Testing: Good chains (0.16.0): the attack-speed hook on/off
int speedInfoId = -1       ; ...the speed factors now
int spawnUndeadId = -1     ; ...weak undead / a weak vampire to test against
int spawnVampireId = -1
int spawnVampFollowerId = -1 ; 0.38.3
int pendingChainSpawn = -1 ; 0 undead, 1 vampire, 2 daedra, 3 foxes, 4 a fire mage, 5 a dead bandit, 6 a Vaermina ghost, 7 a Sheogorath trip, 8 a burst, 9 a vampire follower (0.38.3): when the menu closes
int heartTestId = -1       ; 0.18.0: Second Heart test
int comebackTestId = -1    ; 0.19.0: Shocking Comeback test
int spawnDaedraId = -1     ; 0.19.0: three weak flame atronachs
int spawnFoxId = -1        ; 0.19.0: three foxes
bool pendingComebackTest = false
int wordTestId = -1        ; 1.0.2: Reading the dragon tongue, a Word of Power
bool pendingWordTest = false
int gateTestId = -1       ; 0.20.0: Minor Oblivion Gate test
bool pendingGateTest = false
int legionTestId = -1     ; 0.21.0: Summon the Legion test
int legionFallId = -1     ; 0.21.0: the Legion's commander falls
int pendingLegionTest = 0 ; 1 summon / send back, 2 the commander falls, 3 / 4 the Swarm (0.22.0)
int swarmTestId = -1      ; 0.22.0: Summon the Swarm test
int swarmFallId = -1      ; 0.22.0: six Swarm warriors fall
int breachMaxId = -1      ; 0.23.0: Breach of Oblivion's most daedra at once (a setting)
int breachTestId = -1     ; 0.23.0: open or close the Breach
int breachBeamId = -1     ; 0.23.2: the Breach's beam on or off (testing)
int breachRingId = -1     ; 0.23.2: the Breach's fire ring on or off (testing)
int researchId = -1       ; 0.24.0: the step 5 research log on or off
int heavyId = -1          ; 0.24.17: make the player over-encumbered (5e research)
int vampTestId = -1       ; 0.24.1: every vampire who can give up does (testing)
int arrowsId = -1         ; 0.24.2: extra arrows per bow shot (information; select to send it again)
int magickaBackId = -1    ; 0.24.9: magic damage back as Magicka (information; select to send it again)
int spawnMageId = -1      ; 0.24.10: a hostile low-level fire mage to test it against
int conquerExtrasId = -1  ; 0.26.0: Stage 5a, the Conquered extras on now (information)
int smithId = -1          ; 0.25.0: Born to smith (information; select to send again)
int pocketsId = -1        ; 0.24.18: Pockets and pouches (information; select to send again)
int combatId = -1         ; 0.24.14: lock hits, Illusion areas, double undead (information; select to send again)
int namiraId = -1         ; 0.31.0 (Stage 6a): Namira's pact on or off
int deadBanditId = -1     ; 0.31.0: a dead bandit to feed on
int vaerminaId = -1       ; 0.32.0 (Stage 6b/6c): the pacts on or off, and their tests
int vaerminaAllId = -1
int vaerminaGhostId = -1
int sheoId = -1
int sheoTripId = -1
int sheoBurstId = -1
int alchemyId = -1        ; 0.24.13: potions / poisons lasting longer, ingredients kept (information; select to send again)
int namiraWithId = -1     ; 0.33.0: Namira: feed with the Activate button or a key
int namiraKeyId = -1
int breachLookId = -1     ; 0.23.1: Breach of Oblivion's gate look (a setting)
bool pendingBreachTest = false
bool pendingHeartTest = false
int dailyId = -1           ; 0.17.0: the once-a-day powers' limit on/off
int soulGearId = -1
int atronachId = -1
int compatId = -1          ; 0.37.0 (Stage 9): what WhoAreYou.dll recognized at game start
int[] dlcIds               ; 0.37.0: DLC creatures and spells to try the recognition on
int pendingDlc = -1
int pendingSpawn = -1
bool pendingSoulGear = false
bool pendingAtronach = false
int familyTestShape = 0    ; 0.34.0 (Stage 7): the family shape the Testing rows rewrite the tree as
int pendingFamily = -1

Event OnConfigInit()
	ModName = "Who Are You?"
	Pages = new string[2]
	Pages[0] = "Your Story"
	Pages[1] = GOOD_PAGE
EndEvent

; The Testing page is there only with the "Testing tools" install option (0.8.1).
Event OnConfigOpen()
	If JContainers.fileExistsAtPath(TESTING_PATH)
		Pages = new string[5]
		Pages[2] = TESTING_PAGE
		Pages[3] = GOOD_TEST_PAGE
		Pages[4] = CHAIN_TEST_PAGE
	Else
		Pages = new string[2]
	EndIf
	Pages[0] = "Your Story"
	Pages[1] = GOOD_PAGE
EndEvent

; Displayed literals end in a space so they never pick up another mod's capitals (Papyrus keeps
; one case-insensitive copy of each string). Step titles and answers come from WAY_Creator labels.
; Two-column layout: question in the left column, answer in the right column of the same row.
; (One option per row with the answer as its value made long questions and answers overlap.)
Event OnPageReset(string a_page)
	SetCursorFillMode(LEFT_TO_RIGHT)
	ClearChainIds()
	If a_page == GOOD_PAGE || a_page == CHAIN_TEST_PAGE
		ClearStoryIds()
		AddGoodPage(a_page == CHAIN_TEST_PAGE)
		return
	EndIf
	If a_page == TESTING_PAGE
		questionIds = new int[1] ; the story page's options aren't on this page
		answerIds = new int[1]
		fearIds = new int[1]
		questionIds[0] = -1
		answerIds[0] = -1
		fearIds[0] = -1
		AddTestingPage()
		return
	EndIf
	spawnIds = new int[1] ; the Testing page's options aren't on this page
	addIds = new int[1]
	jumpIds = new int[1]
	fearAddIds = new int[1]
	addAllId = -1
	injuryAddIds = new int[1]
	injuryAddIds[0] = -1
	addAllInjuriesId = -1
	momentIds = new int[1]
	momentIds[0] = -1
	goodAddIds = new int[1]
	goodAddIds[0] = -1
	soulGearId = -1
	atronachId = -1
	compatId = -1
	dlcIds = new int[1]
	dlcIds[0] = -1
	spawnIds[0] = -1
	addIds[0] = -1
	jumpIds[0] = -1
	fearAddIds[0] = -1
	If a_page == GOOD_TEST_PAGE
		questionIds = new int[1] ; the story page's options aren't on this page
		answerIds = new int[1]
		fearIds = new int[1]
		questionIds[0] = -1
		answerIds[0] = -1
		fearIds[0] = -1
		AddGoodTests(Creator.Story())
		return
	EndIf
	questionIds = new int[32]
	answerIds = new int[32]
	int k = 0
	While k < 32
		questionIds[k] = -1
		answerIds[k] = -1
		k += 1
	EndWhile
	If !Creator.LoadData()
		AddHeaderOption("options.json could not be read", 0)
		return
	EndIf
	If Creator.Confirmed
		AddHeaderOption("Your story ", 0)
	Else
		AddHeaderOption("Your story (not written yet) ", 0)
	EndIf
	AddEmptyOption()
	int n = Creator.StepCount()
	int i = 0
	While i < n && i < 32
		string choice = Creator.ChoiceName(i)
		If choice == ""
			choice = "- "
		EndIf
		questionIds[i] = AddTextOption(Creator.StepTitle(i), "", 0)
		answerIds[i] = AddTextOption(choice, "", 0)
		i += 1
	EndWhile

	; What the mod has actually given the character.
	AddEmptyOption()
	AddEmptyOption()
	AddHeaderOption("Active bonuses ", 0)
	AddEmptyOption()
	int applied = Creator.AppliedCount()
	If applied == 0
		AddTextOption("None yet ", "", 0)
		AddEmptyOption()
	Else
		int a = 0
		int shown = 0
		While a < applied
			string label = Creator.AppliedLabel(a)
			If label != "" ; "" = a hidden helper (e.g. the kill watcher)
				AddTextOption(label, "", 0)
				shown += 1
			EndIf
			a += 1
		EndWhile
		If shown % 2 == 1
			AddEmptyOption()
		EndIf
	EndIf

	AddFears()
	AddNamiraSettings(Creator.Story())

	AddEmptyOption()
	AddEmptyOption()
	AddHeaderOption("The creator ", 0) ; 1.0: was "Testing", but every player can reset
	AddEmptyOption()
	If Creator.Confirmed
		AddTextOptionST("ResetStory", "Reset my story ", "", 0)
	Else
		AddTextOptionST("OpenCreator", "Open the creator ", "", 0)
	EndIf
	If JContainers.fileExistsAtPath(TESTING_PATH)
		AddEmptyOption()
		AddTextOptionST("FamilyShape", "Family test: shape ", FamilyShapeName(familyTestShape), 0)
		AddTextOptionST("FamilyRewrite", "Family test: rewrite my tree ", "", 0)
	EndIf
EndEvent

; 0.38.4: Namira's feed setting, on the Your Story page (the first page every player opens) while you have Namira's
; pact, or while the feed key is still on (so it can be switched back). It was on the Good moments page's Settings,
; where someone with a Daedric pact wouldn't look.
Function AddNamiraSettings(WAY_PlayerAlias story)
	If !story.TestNamiraOn() && !story.NamiraUseKey()
		return
	EndIf
	AddEmptyOption()
	AddEmptyOption()
	AddHeaderOption("Namira's pact ", 0)
	AddEmptyOption()
	string feedWith = "Activate button "
	If story.NamiraUseKey()
		feedWith = "Feed key "
	EndIf
	namiraWithId = AddTextOption("Feed with ", feedWith, 0)
	namiraKeyId = AddKeyMapOption("Feed key ", story.NamiraKey(), 0)
EndFunction

; 0.34.0 (Stage 7): the family shapes the Testing rows can rewrite the tree as.
string Function FamilyShapeName(int shape)
	If shape == 0
		return "Pure Blood "
	ElseIf shape == 1
		return "Intertwined "
	ElseIf shape == 2
		return "Favored "
	ElseIf shape == 3
		return "50-50 "
	ElseIf shape == 4
		return "Outlier "
	ElseIf shape == 5
		return "Genetic Soup "
	EndIf
	return "How? "
EndFunction

; Every option id list of the other pages: nothing on this page may match them (0.11.0).
Function ClearStoryIds()
	questionIds = new int[1]
	answerIds = new int[1]
	fearIds = new int[1]
	spawnIds = new int[1]
	addIds = new int[1]
	jumpIds = new int[1]
	fearAddIds = new int[1]
	injuryAddIds = new int[1]
	momentIds = new int[1]
	goodAddIds = new int[1]
	questionIds[0] = -1
	answerIds[0] = -1
	fearIds[0] = -1
	spawnIds[0] = -1
	addIds[0] = -1
	jumpIds[0] = -1
	fearAddIds[0] = -1
	injuryAddIds[0] = -1
	momentIds[0] = -1
	goodAddIds[0] = -1
	addAllId = -1
	addAllInjuriesId = -1
	soulGearId = -1
	atronachId = -1
	compatId = -1
	dlcIds = new int[1]
	dlcIds[0] = -1
EndFunction

Function ClearChainIds()
	chainRowIds = new int[32]
	chainAIds = new int[32]
	chainBIds = new int[32]
	chainAddIds = new int[32]
	chainJumpIds = new int[32]
	int i = 0
	While i < 32
		chainRowIds[i] = -1
		chainAIds[i] = -1
		chainBIds[i] = -1
		chainAddIds[i] = -1
		chainJumpIds[i] = -1
		i += 1
	EndWhile
	popupId = -1
	speedHookId = -1
	speedInfoId = -1
	spawnUndeadId = -1
	spawnVampireId = -1
	spawnVampFollowerId = -1
	dailyId = -1
	heartTestId = -1
	comebackTestId = -1
	wordTestId = -1
	spawnDaedraId = -1
	spawnFoxId = -1
	namiraId = -1
	deadBanditId = -1
	vaerminaId = -1
	vaerminaAllId = -1
	vaerminaGhostId = -1
	sheoId = -1
	sheoTripId = -1
	sheoBurstId = -1
	gateTestId = -1
	legionTestId = -1
	legionFallId = -1
	swarmTestId = -1
	swarmFallId = -1
	breachMaxId = -1
	breachTestId = -1
	breachBeamId = -1
	breachRingId = -1
	researchId = -1
	heavyId = -1
	vampTestId = -1
	arrowsId = -1
	magickaBackId = -1
	spawnMageId = -1
	alchemyId = -1
	combatId = -1
	pocketsId = -1
	smithId = -1
	conquerExtrasId = -1
	breachLookId = -1
	namiraWithId = -1
	namiraKeyId = -1
EndFunction

; Stage 4 step 2 (0.11.0): the Good moments page - each chain in the story with its goal, and the
; choice of perk once its first goal is reached. testing = the "Testing: Good chains" page, which adds
; "Add 10 to the count" and "Jump to" instead of the setting.
Function AddGoodPage(bool testing)
	WAY_GoodChains chains = Creator.Story().Chains()
	If !testing
		AddHeaderOption("Settings ", 0)
		AddEmptyOption()
		string onOff = "Off "
		If chains.ChoicePopup
			onOff = "On "
		EndIf
		popupId = AddTextOption("Choice pop-up ", onOff, 0)
		breachMaxId = AddTextOption("Breach of Oblivion: most daedra ", Creator.Story().Auras().BreachMax + " ", 0)
		breachLookId = AddTextOption("Breach of Oblivion: gate look ", Creator.Story().Auras().BreachLookText() + " ", 0)
		AddEmptyOption() ; 0.38.4: Namira's feed rows moved to the Your Story page
		AddHeaderOption("Your Good moments ", 0)
	Else
		AddSpeedTests(Creator.Story())
		AddHeaderOption("Good chains ", 0)
	EndIf
	AddEmptyOption()
	int shown = 0
	int i = 0
	While i < chains.ChainCount() && i < 32
		int s = chains.StageOf(i)
		If s > 0
			shown += 1
			chainRowIds[i] = AddTextOption(chains.ChainTitle[i], chains.RowValue(i), 0)
			AddEmptyOption()
			If s == 2
				chainAIds[i] = AddTextOption("Take the first perk ", "", 0)
				chainBIds[i] = AddTextOption("Take the second perk ", "", 0)
			ElseIf testing && chains.CurrentCounter(i) >= 0
				chainAddIds[i] = AddTextOption("Add " + chains.TestAddCount + " to the count ", "", 0)
				chainJumpIds[i] = AddTextOption("Jump to " + chains.CurrentGoal(i) + " ", "", 0)
			EndIf
		EndIf
		i += 1
	EndWhile
	If shown == 0
		If testing
			AddTextOption("Add a Good moment on the Testing: Good moments page first ", "", 0)
		Else
			AddTextOption("None in your story ", "", 0)
		EndIf
		AddEmptyOption()
	EndIf
EndFunction

; Testing: Good chains (0.16.0): attack and casting speed through WhoAreYou.dll, and foes to try it on.
Function AddSpeedTests(WAY_PlayerAlias story)
	AddHeaderOption("Speed and powers ", 0)
	AddEmptyOption()
	string onOff = "On "
	If story.AttackHookOff()
		onOff = "Off "
	EndIf
	speedHookId = AddTextOption("Attack-speed hook ", onOff, 0)
	string info = "WhoAreYou.dll not loaded "
	If WAY_Native.Loaded()
		info = WAY_Native.GetAttackSpeedInfo() + " "
	EndIf
	speedInfoId = AddTextOption("Speed now ", info, 0)
	spawnUndeadId = AddTextOption("Spawn 3 weak undead ", "", 0)
	spawnVampireId = AddTextOption("Spawn a weak vampire ", "", 0)
	spawnVampFollowerId = AddTextOption("Spawn a vampire follower ", "", 0)
	string limit = "On "
	If story.TestNoDaily()
		limit = "Off "
	EndIf
	dailyId = AddTextOption("Once-a-day limit ", limit, 0)
	heartTestId = AddTextOption("Second Heart: drop to 9% Health ", "", 0)
	comebackTestId = AddTextOption("Shocking Comeback: drop to 20% Health ", "", 0)
	wordTestId = AddTextOption("Dragon Tongue: learn a Word of Power ", "", 0)
	spawnDaedraId = AddTextOption("Spawn 3 weak daedra ", "", 0)
	spawnFoxId = AddTextOption("Spawn 3 foxes ", "", 0)
	gateTestId = AddTextOption("Open a Minor Oblivion Gate ", "", 0)
	legionTestId = AddTextOption("Summon or send back the Legion ", "", 0)
	legionFallId = AddTextOption("The commander falls (Legion or Swarm) ", "", 0)
	swarmTestId = AddTextOption("Summon or send back the Swarm ", "", 0)
	swarmFallId = AddTextOption("Six Swarm warriors fall ", "", 0)
	breachTestId = AddTextOption("Open or close the Breach of Oblivion ", "", 0)
	WAY_ChainAuras auras = story.Auras()
	breachBeamId = AddTextOption("Breach of Oblivion: the beam ", OnOff(!auras.BreachTestNoBeam), 0)
	breachRingId = AddTextOption("Breach of Oblivion: the fire ring ", OnOff(!auras.BreachTestNoRing), 0)
	researchId = AddTextOption("Step 5 research log ", OnOff(auras.ResearchOn()), 0)
	heavyId = AddTextOption("Make me over-encumbered ", OnOff(story.TestHeavyOn()), 0)
	vampTestId = AddTextOption("Vampire Mastery: every vampire gives up ", OnOff(auras.VampireTestAlways), 0)
	arrowsId = AddTextOption("Extra arrows per bow shot ", story.ExtraArrows() + " ", 0)
	magickaBackId = AddTextOption("Magic damage back as Magicka ", story.MagicToMagickaPct() + "% ", 0)
	spawnMageId = AddTextOption("Spawn a weak hostile mage ", "", 0)
	conquerExtrasId = AddTextOption("Conquered extras ", story.ConquerExtras() + " ", 0)
	smithId = AddTextOption("Smithing: materials / refunds / made ", "1/" + story.SmithDivisor() + ", " + (story.SmithImproveRefund() as int) + "% / " + (story.SmithMakeRefund() as int) + "%, " + story.SmithMadeLevel() + " ", 0)
	pocketsId = AddTextOption("Pockets: weights / over limit ", "rules " + story.PocketsWeightRules() + ", over " + story.PocketsOverMode() + " ", 0)
	combatId = AddTextOption("Locks / Illusion / undead ", "hit " + story.LockHitOpenPct() + "%, area +" + story.IllusionAreaPct() + "%, skeletons " + story.RaisedSkeletons() + " ", 0)
	alchemyId = AddTextOption("Alchemy: longer / kept ", "potions +" + story.PotionLongerPct() + "%, poisons +" + story.PoisonLongerPct() + "%, ingredients " + story.IngredientKeepPct() + "% ", 0)
	namiraId = AddTextOption("Namira's pact ", OnOff(story.TestNamiraOn()), 0)
	deadBanditId = AddTextOption("Spawn a dead bandit ", "", 0)
	vaerminaId = AddTextOption("Vaermina's pact ", OnOff(story.StartOn("vaermina")), 0)
	vaerminaAllId = AddTextOption("Vaermina: any hostile kill counts ", OnOff(story.TestVaerminaAll()), 0)
	vaerminaGhostId = AddTextOption("Vaermina: raise a ghost now ", "", 0)
	sheoId = AddTextOption("Sheogorath's pact ", OnOff(story.StartOn("sheogorath")), 0)
	sheoTripId = AddTextOption("Sheogorath: a trip now ", "", 0)
	sheoBurstId = AddTextOption("Sheogorath: a burst now ", "", 0)
EndFunction

string Function OnOff(bool on)
	If on
		return "On "
	EndIf
	return "Off "
EndFunction

; The Testing page (0.8.1; only with the "Testing tools" install option). Every fear has a row,
; whether or not it's in your story: select its name to add it (or "Add all fears"). A fear that's on
; gets a second row: add to its count | jump to its next number (overcome, then conquer).
; The Testing page's Injuries section (0.9.0): the injuries and losses built so far, each can be added.
Function AddInjuryTests(WAY_PlayerAlias story)
	injuryAddIds = new int[32]
	int i = 0
	While i < 32
		injuryAddIds[i] = -1
		i += 1
	EndWhile
	AddEmptyOption()
	AddEmptyOption()
	AddHeaderOption("Injuries and losses ", 0)
	AddEmptyOption()
	addAllInjuriesId = AddTextOption("Add all injuries and losses ", "", 0)
	AddEmptyOption()
	int n = story.InjuryAbility.Length
	i = 0
	While i < n && i < 32
		string value = "Add it "
		If story.InjuryOn(i)
			value = "Added "
		EndIf
		injuryAddIds[i] = AddTextOption(story.InjuryTitle[i], value, 0)
		i += 1
	EndWhile
	If n % 2 == 1
		AddEmptyOption()
	EndIf
	; the moment parts (0.9.2): set them off now instead of waiting for them
	momentIds = new int[5]
	AddEmptyOption()
	AddEmptyOption()
	AddHeaderOption("Injury moments ", 0)
	AddEmptyOption()
	string always = "Off "
	If story.TestAlwaysOn()
		always = "On "
	EndIf
	momentIds[0] = AddTextOption("Chances always happen ", always, 0)
	momentIds[1] = AddTextOption("Alchemist's shop: an effect now ", "", 0)
	momentIds[2] = AddTextOption("Fus mishap now ", "", 0)
	momentIds[3] = AddTextOption("Get raw beef to eat ", "", 0)
	momentIds[4] = AddTextOption("Magic sickness: catch fire now ", "", 0)
	AddEmptyOption()
EndFunction

; The Testing page's Good moments section (0.10.0, Stage 4): each Good moment whose starting bonus is
; built can be added, with everything the story would give (abilities, perks, spells, script parts).
Function AddGoodTests(WAY_PlayerAlias story)
	goodAddIds = new int[64]
	int i = 0
	While i < 64
		goodAddIds[i] = -1
		i += 1
	EndWhile
	AddEmptyOption()
	AddEmptyOption()
	AddHeaderOption("Good moments ", 0)
	AddEmptyOption()
	int n = story.GoodTestId.Length
	i = 0
	While i < n && i < 64
		string value = "Add it "
		If Creator.TestGoodAdded(story.GoodTestId[i])
			value = "Added "
		EndIf
		goodAddIds[i] = AddTextOption(story.GoodTestTitle[i], value, 0)
		i += 1
	EndWhile
	If n % 2 == 1
		AddEmptyOption()
	EndIf
EndFunction

Function AddTestingPage()
	spawnIds = new int[16]
	addIds = new int[16]
	jumpIds = new int[16]
	fearAddIds = new int[16]
	soulGearId = -1
	atronachId = -1
	compatId = -1
	dlcIds = new int[1]
	dlcIds[0] = -1
	int i = 0
	While i < 16
		spawnIds[i] = -1
		addIds[i] = -1
		jumpIds[i] = -1
		fearAddIds[i] = -1
		i += 1
	EndWhile
	addAllId = -1
	addAllInjuriesId = -1
	injuryAddIds = new int[1]
	injuryAddIds[0] = -1
	momentIds = new int[1]
	momentIds[0] = -1
	goodAddIds = new int[1]
	goodAddIds[0] = -1
	If !Creator.Confirmed
		AddHeaderOption("Testing tools ", 0)
		AddEmptyOption()
		AddTextOption("Write your story first ", "", 0)
		return
	EndIf
	WAY_PlayerAlias story = Creator.Story()
	AddHeaderOption("Fears ", 0)
	AddEmptyOption()
	addAllId = AddTextOption("Add all fears ", "", 0)
	AddEmptyOption()
	i = 0
	While i < story.FearCount() && i < 16
		int stage = story.FearStageOf(i)
		string value = "Add it "
		If stage == 1
			value = story.FearProgress(i) + " / " + story.FearOvercomeAt[i]
		ElseIf stage == 2
			value = "Overcome, " + story.FearProgress(i) + " / " + story.FearConquerAt[i]
		ElseIf stage == 3
			value = "Conquered "
		EndIf
		fearAddIds[i] = AddTextOption(story.FearTitles[i], value, 0)
		spawnIds[i] = AddTextOption(story.TestLabels[i], "", 0)
		If stage > 0
			addIds[i] = AddTextOption("Add " + story.TestAdd + " to the count ", "", 0)
			int target = story.TestNextNumber(i)
			If target > 0
				jumpIds[i] = AddTextOption("Jump to " + target + " ", "", 0)
			Else
				AddEmptyOption()
			EndIf
		EndIf
		i += 1
	EndWhile
	AddInjuryTests(story)
	AddEmptyOption()
	AddEmptyOption()
	AddHeaderOption("Gear ", 0)
	AddEmptyOption()
	soulGearId = AddTextOption("Learn Soul Trap, get 5 soul gems ", "", 0)
	atronachId = AddTextOption("Learn Conjure Flame Atronach ", "", 0)
	AddEmptyOption()
	AddHeaderOption("DLC and other mods ", 0)
	AddEmptyOption()
	compatId = AddTextOption("Recognized content ", "Show ", 0)
	AddEmptyOption()
	dlcIds = new int[4]
	dlcIds[0] = AddTextOption("Spawn a werebear ", "", 0)
	dlcIds[1] = AddTextOption("Spawn 3 albino spiders ", "", 0)
	dlcIds[2] = AddTextOption("Spawn a frozen Falmer ", "", 0)
	dlcIds[3] = AddTextOption("Learn Conjure Seeker ", "", 0)
EndFunction

; 0.37.0: the DLC forms the Testing rows use (Dragonborn: a werebear, an albino spider, Conjure Seeker; Dawnguard:
; the Forgotten Vale's frozen Falmer).
Form Function DlcTestForm(int i)
	If i == 0
		return Game.GetFormFromFile(0x0322B1, "Dragonborn.esm") ; DLC2EncWerebear
	ElseIf i == 1
		return Game.GetFormFromFile(0x0145C5, "Dragonborn.esm") ; DLC2ExpSpiderAlbino
	ElseIf i == 2
		return Game.GetFormFromFile(0x015124, "Dawnguard.esm") ; DLC1_BF_LCharFrozenFalmer
	ElseIf i == 3
		return Game.GetFormFromFile(0x033C66, "Dragonborn.esm") ; DLC2ConjureSeeker
	EndIf
	return None
EndFunction

; Stage 3: each fear in the story, with its kills (or caves cleared) toward overcoming and conquering it.
Function AddFears()
	fearIds = new int[16]
	WAY_PlayerAlias story = Creator.Story()
	int n = story.FearCount()
	int shown = 0
	int i = 0
	While i < 16
		fearIds[i] = -1
		If i < n && story.FearStageOf(i) > 0
			If shown == 0
				AddEmptyOption()
				AddEmptyOption()
				AddHeaderOption("Your fears ", 0)
				AddEmptyOption()
			EndIf
			int kills = story.FearProgress(i)
			string value
			If story.FearStageOf(i) == 1
				value = kills + " / " + story.FearOvercomeAt[i]
			ElseIf story.FearStageOf(i) == 2
				value = "Overcome, " + kills + " / " + story.FearConquerAt[i]
			Else
				value = "Conquered "
			EndIf
			fearIds[i] = AddTextOption(story.FearRows[i], value, 0)
			shown += 1
		EndIf
		i += 1
	EndWhile
	If shown % 2 == 1
		AddEmptyOption()
	EndIf
EndFunction

int Function StepOfOption(int a_option)
	int i = answerIds.Find(a_option)
	If i < 0
		i = questionIds.Find(a_option)
	EndIf
	return i
EndFunction

Event OnOptionHighlight(int a_option)
	If ChainHighlight(a_option)
		return
	EndIf
	If spawnIds && spawnIds.Find(a_option) >= 0
		SetInfoText("Spawns them a few steps in front of you when you close the menu. Kill them yourself: only your kills count.")
		return
	EndIf
	If a_option == compatId && compatId >= 0
		SetInfoText("How many of the DLC's and other mods' creatures, races and spells WhoAreYou.dll recognized when the game started (WhoAreYou.log lists each one). Add your own in SKSE/Plugins/WhoAreYou/Compat (see its README).")
		return
	EndIf
	If dlcIds && a_option >= 0 && dlcIds.Find(a_option) >= 0
		SetInfoText("Done when you close the menu. The werebear counts as a werewolf, the albino spiders as spiders and the frozen Falmer as Falmer, for the fears and the Conquered perks; Seekers count as daedra summons.")
		return
	EndIf
	If addIds && addIds.Find(a_option) >= 0
		SetInfoText("Adds to this fear's count right away, as if you had killed (or cleared) that many.")
		return
	EndIf
	If momentIds && momentIds.Find(a_option) >= 0
		int m = momentIds.Find(a_option)
		If m == 0
			SetInfoText("While on, every injury's chance happens every time (forge, alchemy, harvesting, shouts, spells). Turn it off when you're done.")
		ElseIf m == 1
			SetInfoText("Gives you one random alchemist's shop effect when you close the menu (it also comes by itself every minute).")
		ElseIf m == 2
			SetInfoText("Mudcrabs and/or spiders appear in front of you when you close the menu, as if a shout had gone wrong.")
		ElseIf m == 3
			SetInfoText("Puts a piece of raw beef in your pack. Eat it with A weak stomach to test the poisoning.")
		Else
			SetInfoText("Sets you on fire as a spell would with Magic makes you sick (3 fire damage per second for 5 seconds).")
		EndIf
		return
	EndIf
	If a_option == addAllInjuriesId && addAllInjuriesId >= 0
		SetInfoText("Gives you every injury and loss built so far, so you can test them all at once. Reset my story removes them.")
		return
	EndIf
	If goodAddIds && goodAddIds.Find(a_option) >= 0
		SetInfoText("Select to give yourself this Good moment's starting bonus, as if it were in your story (see Magic > Active Effects). Reset my story removes it.")
		return
	EndIf
	If injuryAddIds && injuryAddIds.Find(a_option) >= 0
		SetInfoText("Select to give yourself this injury or loss (see Magic > Active Effects for what it does). Reset my story removes it.")
		return
	EndIf
	If a_option == addAllId && addAllId >= 0
		SetInfoText("Gives you every fear that isn't in your story yet, with its penalty, so you can test them all at once. Reset my story removes them.")
		return
	EndIf
	If fearAddIds && fearAddIds.Find(a_option) >= 0
		If Creator.Story().FearStageOf(fearAddIds.Find(a_option)) == 0
			SetInfoText("Select to give yourself this fear (its penalty and its count), as if it were in your story. Reset my story removes it.")
		Else
			FearInfo(fearAddIds.Find(a_option))
		EndIf
		return
	EndIf
	If jumpIds && jumpIds.Find(a_option) >= 0
		SetInfoText("Sets this fear's count to its next number right away: first the one that overcomes it, then the one that conquers it.")
		return
	EndIf
	If fearIds && fearIds.Find(a_option) >= 0
		FearInfo(fearIds.Find(a_option))
		return
	EndIf
	int i = StepOfOption(a_option)
	If i < 0
		return
	EndIf
	If Creator.ChoiceName(i) == ""
		SetInfoText("Not chosen yet.")
		return
	EndIf
	string status = Creator.ChoiceStatus(i)
	If status == "nothing"
		SetInfoText("This choice has no bonuses. Select to read it.")
	ElseIf !Creator.Confirmed
		SetInfoText("Select to read what this choice gives. Bonuses apply once you confirm your story.")
	ElseIf Creator.ChoiceHasScript(i, "cast_speed") && Creator.CastSpeedMissing()
		SetInfoText("Partly active: faster spellcasting needs the mod's SKSE plugin (WhoAreYou.dll), which isn't loaded. Reinstall the mod, and check that SKSE and Address Library are installed.")
	ElseIf status == "all"
		SetInfoText("Active: all of this choice's bonuses are applied. Select to read what it gives.")
	ElseIf status == "part"
		SetInfoText("Partly active: some bonuses are applied (see Active bonuses), the rest arrive in a later version. Select to read it.")
	Else
		SetInfoText("Not active yet: this choice's bonuses arrive in a later version. Select to read what it will give.")
	EndIf
EndEvent

Function FearInfo(int f)
	WAY_PlayerAlias story = Creator.Story()
	string which = story.FearKeys[f]
	string what = "Kills of them"
	If which == "caves"
		what = "Caves and dungeons cleared (Skyrim counts one when it says the place is cleared)"
	ElseIf which == "magic"
		what = "Kills of people who fight with Destruction or Conjuration magic, and of Hagravens"
	ElseIf which == "undead"
		what = "Kills of the undead (necromancers count twice)"
	EndIf
	bool perkLater = !story.ConquerSpellOf(f)
	If story.FearStageOf(f) == 1
		SetInfoText(what + ". At " + story.FearOvercomeAt[f] + " you overcome this fear and its penalty goes away.")
	ElseIf story.FearStageOf(f) == 2 && perkLater
		SetInfoText("Overcome: the penalty is gone. " + what + " still count: at " + story.FearConquerAt[f] 			+ " you conquer it (this Conquered perk arrives in a later version).")
	ElseIf story.FearStageOf(f) == 2
		SetInfoText("Overcome: the penalty is gone. " + what + " still count: at " + story.FearConquerAt[f] 			+ " you conquer it and get its Conquered perk.")
	ElseIf perkLater
		SetInfoText("Conquered. This fear's Conquered perk arrives in a later version.")
	Else
		SetInfoText("Conquered: you have this fear's Conquered perk (see Magic > Active Effects).")
	EndIf
EndFunction

Event OnOptionSelect(int a_option)
	If ChainSelect(a_option)
		return
	EndIf
	If spawnIds && spawnIds.Find(a_option) >= 0
		pendingSpawn = spawnIds.Find(a_option)
		ShowMessage("Done when you close the menu.", false, "OK", "")
		return
	EndIf
	If addIds && addIds.Find(a_option) >= 0
		Creator.Story().TestAddProgress(addIds.Find(a_option))
		ForcePageReset()
		return
	EndIf
	If jumpIds && jumpIds.Find(a_option) >= 0
		Creator.Story().TestJump(jumpIds.Find(a_option))
		ForcePageReset()
		return
	EndIf
	If momentIds && momentIds.Find(a_option) >= 0
		int m = momentIds.Find(a_option)
		WAY_PlayerAlias story = Creator.Story()
		If m == 0
			story.TestSetAlways(!story.TestAlwaysOn())
			ForcePageReset()
		ElseIf m == 1
			story.TestAlchShop()
		ElseIf m == 2
			story.TestFusMishap()
		ElseIf m == 3
			story.TestRawMeat()
		Else
			story.TestMagicFire()
		EndIf
		return
	EndIf
	If a_option == addAllInjuriesId && addAllInjuriesId >= 0
		Creator.Story().TestAddAllInjuries()
		ForcePageReset()
		return
	EndIf
	If goodAddIds && goodAddIds.Find(a_option) >= 0
		Creator.TestAddGood(Creator.Story().GoodTestId[goodAddIds.Find(a_option)])
		ForcePageReset()
		return
	EndIf
	If injuryAddIds && injuryAddIds.Find(a_option) >= 0
		Creator.Story().TestAddInjury(injuryAddIds.Find(a_option))
		ForcePageReset()
		return
	EndIf
	If a_option == addAllId && addAllId >= 0
		Creator.Story().TestAddAllFears()
		ForcePageReset()
		return
	EndIf
	If fearAddIds && fearAddIds.Find(a_option) >= 0
		Creator.Story().TestAddFear(fearAddIds.Find(a_option))
		ForcePageReset()
		return
	EndIf
	If a_option == soulGearId && soulGearId >= 0
		pendingSoulGear = true
		ShowMessage("Done when you close the menu.", false, "OK", "")
		return
	EndIf
	If a_option == atronachId && atronachId >= 0
		pendingAtronach = true
		ShowMessage("Done when you close the menu.", false, "OK", "")
		return
	EndIf
	If a_option == compatId && compatId >= 0
		If WAY_Native.Loaded()
			ShowMessage(WAY_Native.CompatSummary(), false, "OK", "")
		Else
			ShowMessage("WhoAreYou.dll isn't loaded, so nothing from the DLC or other mods is recognized.", false, "OK", "")
		EndIf
		return
	EndIf
	If dlcIds && a_option >= 0 && dlcIds.Find(a_option) >= 0
		If !DlcTestForm(dlcIds.Find(a_option))
			ShowMessage("That DLC isn't loaded.", false, "OK", "")
			return
		EndIf
		pendingDlc = dlcIds.Find(a_option)
		ShowMessage("Done when you close the menu.", false, "OK", "")
		return
	EndIf
	int i = StepOfOption(a_option)
	If i < 0 || Creator.ChoiceName(i) == ""
		return
	EndIf
	ShowMessage(Creator.ChoiceName(i) + "\n\n" + Creator.ChoiceDesc(i), false, "OK", "")
EndEvent

; The Good moments pages (0.11.0). True when a_option was one of theirs.
bool Function ChainHighlight(int a_option)
	If a_option < 0 || !chainRowIds
		return false
	EndIf
	WAY_GoodChains chains = Creator.Story().Chains()
	If a_option == speedHookId
		SetInfoText("On: your swing, draw and attack speed bonuses and injuries work (WhoAreYou.dll). Off: the game's own speed, to compare. Stays as you set it until you turn it back on.")
	ElseIf a_option == speedInfoId
		SetInfoText("How fast your right and left hands attack now (x1.25 = 25% faster), with the game's own speed in brackets in WhoAreYou.log. Select to refresh.")
	ElseIf a_option == spawnUndeadId
		SetInfoText("When you close the menu, three skeletons appear in front of you, to test Rage against the dead.")
	ElseIf a_option == spawnVampFollowerId
		SetInfoText("When you close the menu, a friendly fledgling vampire appears in front of you, on your side. It fights beside you but doesn't follow you. To test that Burning Sun (Conquered vampires) never burns a follower.")
	ElseIf a_option == spawnVampireId
		SetInfoText("When you close the menu, a fledgling vampire appears in front of you, to test A vampire friend.")
	ElseIf a_option == dailyId
		SetInfoText("On: Bone Ship, Mechanical Defenders, Vigilants of Stendarr, Return to Rest, Summon the Legion, Summon the Swarm, Breach of Oblivion and Second Heart work once a day, Call of Winter every 12 hours. Off: they can be used again right away, for testing.")
	ElseIf a_option == wordTestId
		SetInfoText("When you close the menu, you get the Speech experience a word wall gives with Reading the dragon tongue: the starting bonus's, or the first perk's if you have it. It teaches no word and doesn't count toward the goal.")
	ElseIf a_option == comebackTestId
		SetInfoText("When you close the menu, your Health drops to 20%. With Struck by lightning and an enemy within 10 meters, Shocking Comeback goes off (at most every 30 seconds).")
	ElseIf a_option == spawnDaedraId
		SetInfoText("When you close the menu, three hostile flame atronachs appear in front of you, to test the Banisher's fireball.")
	ElseIf a_option == legionTestId
		SetInfoText("When you close the menu, the Legion comes in its waves, free of the once-a-day limit (or, if it is out, it goes back). Needs WhoAreYou.dll for target picking.")
	ElseIf a_option == legionFallId
		SetInfoText("When you close the menu, the commander of the army that is out dies. The Legion's: his aura ends, Rally the Legion goes away, and the Legion follows you, fighting only enemies near you. The Swarm's: his aura ends, his guardians join the fight.")
	ElseIf a_option == swarmTestId
		SetInfoText("When you close the menu, the Swarm comes in its waves, free of the once-a-day limit (or, if it is out, it goes back; the Legion goes back if it is out). Needs WhoAreYou.dll for the squads and the attack-speed aura.")
	ElseIf a_option == swarmFallId
		SetInfoText("When you close the menu, six Swarm warriors die. Each has a 30% chance to rise again with half its Health (look for the summoning flash, or the log).")
	ElseIf a_option == breachMaxId
		SetInfoText("Breach of Oblivion: the most daedra out at once (30, 25, 20, 15, 10 or 5). Lower it if the game slows down with many of them fighting.")
	ElseIf a_option == breachBeamId
		SetInfoText("Testing: switch the Breach of Oblivion's fire beam off or on (the open gate and the next ones). With it off, save during a fight near the gate to see whether the beam is what froze saving.")
	ElseIf a_option == conquerExtrasId
		SetInfoText("Stage 5: the Conquered perks' later parts on now. Bandits: a bandit kill has a 15% chance to send another bandit fighting you (within 20 m) fleeing for 15 s. Forsworn: each hit has a 10% chance to send that Forsworn fleeing. Burning Sun: every hit on a vampire burns it (5 a second for 10 s); a vampire kill has a 10% chance to explode (150 sun damage to hostile undead within 5 m). Stomping: hostile small frostbite spiders within 1.5 m die at once. Dremora warriors: when your summon kills an enemy, a weak Dremora warrior appears there and fights for you (at most 3; each leaves after 2 minutes out of combat). Risen victims: a living enemy killed by your undead summon or raised dead rises for 30 s (at most 4). Friendly wolves, bears, werewolves: the wild ones help you fight; while one fights within 20 m of you, you get its bonus. Call Pack: six werewolves for 60 s, at night, once a day. Venom: dead frostbite spiders carry 1 to 5 bottles of Frostbite Venom, three times as strong on your weapon. Falmer: for 5 s after you hit a Falmer, Falmer can't detect you while you sneak. To reach Conquered, use the Fears rows on the Testing page.")
	ElseIf a_option == smithId
		SetInfoText("Born to smith. Materials: smithing recipes need 1/2 (the starting bonus) or 1/4 (A Mastery) of their materials. Refunds: the chance all of an improvement's materials come back (25% start, 100% A Mastery) / the chance for each kind of material when making at a forge (25% with A). Made: 1 = gear made at a forge comes out Epic (B), 2 = Legendary (B Mastery). Lighter armor (A) and stronger improvements (B) are perks. Select to send these to WhoAreYou.dll again.")
	ElseIf a_option == pocketsId
		SetInfoText("Pockets and pouches. Rules add up: 1 = the starting bonus (items of 10 lb or less weigh half), 2 = B (items under 10 lb weigh 1 lb), 4 = B Mastery (everything half, under 5 lb nothing); only in your pack. Over: 2 = A (you can run, slower, and fast travel while over-encumbered), 1 = B (fast travel only), 0 = normal. Select to send them to WhoAreYou.dll again; with the research log on, the log shows your pack's lighter weight.")
	ElseIf a_option == combatId
		SetInfoText("The useful lockpick B Mastery: the chance a melee hit breaks a locked chest open (10%). The ice cream prank B / B Mastery: how much bigger Illusion spells' areas are (10%, 35% with both). Kinship with the dead B: how many weak skeletons rise beside you when you raise a corpse with a Novice or Apprentice spell (2, for 30 seconds). Select to send them to WhoAreYou.dll again; with the research log on, the log shows each one.")
	ElseIf a_option == alchemyId
		SetInfoText("The freezing Argonian and The ingredient hunter: how much longer the potions and poisons you make last (10% from the start, +15% potions with A Mastery, +15% poisons with B), and the chance each ingredient a brew uses isn't used up (50% from the start, 75% with A Mastery). Select to send them to WhoAreYou.dll again. With the research log on, the log shows each change.")
	ElseIf a_option == namiraId
		SetInfoText("Namira's pact (Stage 6): select to give it to you or take it away, whatever your past says. With it, looking at a dead person shows a Feed button: you feed like with the Ring of Namira and get 10 more Health, Stamina and Magicka for 30 seconds. Each body once.")
	ElseIf a_option == vaerminaId
		SetInfoText("Vaermina's pact (Stage 6): select to turn it on or off, whatever your past says. Kill an enemy in their sleep (a bandit in bed at night, for example) and a Nightmare Ghost rises and fights for you. At most 5; one fades after 30 seconds without a fight.")
	ElseIf a_option == vaerminaAllId
		SetInfoText("Testing: with this On, every enemy you kill counts as asleep, so you can try the ghosts without finding sleeping bandits. Townspeople and other people who weren't hostile never count.")
	ElseIf a_option == vaerminaGhostId
		SetInfoText("When you close the menu, a Nightmare Ghost rises next to you (it counts toward the 5).")
	ElseIf a_option == sheoId
		SetInfoText("Sheogorath's pact (Stage 6): select to turn it on or off, whatever your past says. About every 1 to 3 days you're moved into a random person's house for 5 seconds, then back; about once a day you burst into flames or frost (5 damage a second for 20 seconds, only to you; it can kill you).")
	ElseIf a_option == sheoTripId
		SetInfoText("When you close the menu, Sheogorath sends you into a random person's house for 5 seconds, then back (works even without the pact, and even where a real trip would wait).")
	ElseIf a_option == sheoBurstId
		SetInfoText("When you close the menu, you burst into flames or frost: 5 damage a second for 20 seconds. It can kill you.")
	ElseIf a_option == deadBanditId
		SetInfoText("When you close the menu, a dead bandit lies in front of you, to feed on with Namira's pact. It isn't your kill, so it doesn't count toward any fear.")
	ElseIf a_option == spawnMageId
		SetInfoText("When you close the menu, a low-level hostile fire mage appears in front of you and attacks with fire spells, to test Bending the world B Mastery (magic damage back as Magicka).")
	ElseIf a_option == magickaBackId
		SetInfoText("Bending the world B Mastery: this share of the Health that hostile magic takes from you comes back as Magicka (80% with the Mastery, which also gives 25% magic resistance). Select to send it to WhoAreYou.dll again. With the research log on, the log adds it up every second.")
	ElseIf a_option == arrowsId
		SetInfoText("Arrow through the window: each bow shot (not crossbows) fires this many extra arrows (1 with the first perk, 4 with its Mastery). They cost no ammo and vanish after they hit. Select to send the number to WhoAreYou.dll again. With the research log on, the log has a line for every shot.")
	ElseIf a_option == vampTestId
		SetInfoText("Testing: with A vampire friend B Mastery, every vampire of the opposite sex who falls below half Health gives up (instead of 1 in 4). Spawn a weak vampire with the button above; it may be either sex.")
	ElseIf a_option == heavyId
		SetInfoText("For the step 5e research: your carry weight goes down by 1000, so you are over-encumbered without carrying anything; select again to put it back. With the research log on, the log notes every place in the game that asks whether you are over-encumbered. Turn this off before you save for real.")
	ElseIf a_option == researchId
		SetInfoText("Testing: while on, WhoAreYou.log gets \"Research:\" lines for step 5: what you make and improve, what leaves your pack while crafting or picking a lock, hits on things that aren't people, each potion, poison and spell effect as it lands, bow and crossbow shots, your Magelights and the breath timer. Nothing in play changes.")
	ElseIf a_option == breachRingId
		SetInfoText("Testing: switch the Breach of Oblivion's fire ring (its fire and its burn) off or on, the same way.")
	ElseIf a_option == breachTestId
		SetInfoText("When you close the menu, the Breach of Oblivion opens in front of you, free of the once-a-day limit (or, if it is open, it closes). Needs Scamps for chores B Mastery, and WhoAreYou.dll for the beam, the fire cloak and no collision.")
	ElseIf a_option == namiraWithId
		SetInfoText("Namira's pact: how you feed on a dead person. Activate button: the Feed choice when you activate the body (like the Ring of Namira). Feed key: the key below feeds on the body under your crosshair, and the Activate button only searches it.")
	ElseIf a_option == namiraKeyId
		SetInfoText("Namira's pact: the key that feeds on the dead person under your crosshair, when \"Feed with\" is set to Feed key. Select to pick another key.")
	ElseIf a_option == breachLookId
		SetInfoText("Breach of Oblivion: which gate opens. Automatic uses the first one installed: The Cause seen through (with See Through Portals and Oblivion Gates), The Cause (Creation Club), s6o6t Lore - Oblivion Gates, Oblivion Gates Remade, then the conjuration ball (always there). Only installed gates can be picked. It applies to the next gate.")
	ElseIf a_option == gateTestId
		SetInfoText("When you close the menu, a Minor Oblivion Gate opens in front of you, free of Magicka. Needs Scamps for chores B (two gates at once with its Mastery).")
	ElseIf a_option == spawnFoxId
		SetInfoText("When you close the menu, three foxes appear in front of you, to test Foxy (spawn some enemies too: a fight has to start).")
	ElseIf a_option == heartTestId
		SetInfoText("When you close the menu, your Health drops to 9%. With The shooting star's A or B Mastery, the Second Heart beats (unless it already did today).")
	ElseIf a_option == popupId
		SetInfoText("On: when a Good moment lets you choose a perk, a pop-up asks you the next time you're out of combat. Off: choose on this page. Either way your pick can't be changed later.")
	ElseIf chainRowIds.Find(a_option) >= 0
		SetInfoText(chains.RowInfo(chainRowIds.Find(a_option)))
	ElseIf chainAIds.Find(a_option) >= 0
		SetInfoText("First perk: " + chains.ChainTextA[chainAIds.Find(a_option)])
	ElseIf chainBIds.Find(a_option) >= 0
		SetInfoText("Second perk: " + chains.ChainTextB[chainBIds.Find(a_option)])
	ElseIf chainAddIds.Find(a_option) >= 0
		SetInfoText("Adds to the count of this moment's current goal right away, as if you had done it that many more times.")
	ElseIf chainJumpIds.Find(a_option) >= 0
		SetInfoText("Sets the count to this moment's current goal right away: first the goal that lets you choose a perk, then its Mastery.")
	Else
		return false
	EndIf
	return true
EndFunction

bool Function ChainSelect(int a_option)
	If a_option < 0 || !chainRowIds
		return false
	EndIf
	WAY_GoodChains chains = Creator.Story().Chains()
	int i
	If a_option == speedHookId
		Creator.Story().SetAttackHookOff(!Creator.Story().AttackHookOff())
	ElseIf a_option == speedInfoId
		; refreshed below
	ElseIf a_option == dailyId
		Creator.Story().SetTestNoDaily(!Creator.Story().TestNoDaily())
	ElseIf a_option == legionTestId || a_option == legionFallId || a_option == swarmTestId || a_option == swarmFallId
		pendingLegionTest = 1
		If a_option == legionFallId
			pendingLegionTest = 2
		ElseIf a_option == swarmTestId
			pendingLegionTest = 3
		ElseIf a_option == swarmFallId
			pendingLegionTest = 4
		EndIf
		ShowMessage("This happens when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == breachBeamId
		WAY_ChainAuras ab = Creator.Story().Auras()
		ab.SetBreachTest(!ab.BreachTestNoBeam, ab.BreachTestNoRing)
	ElseIf a_option == breachRingId
		WAY_ChainAuras ar = Creator.Story().Auras()
		ar.SetBreachTest(ar.BreachTestNoBeam, !ar.BreachTestNoRing)
	ElseIf a_option == namiraId
		Creator.Story().TestNamira()
		ForcePageReset()
	ElseIf a_option == vaerminaId
		Creator.Story().TestPassive("vaermina")
		ForcePageReset()
	ElseIf a_option == sheoId
		Creator.Story().TestPassive("sheogorath")
		ForcePageReset()
	ElseIf a_option == vaerminaAllId
		Creator.Story().SetTestVaerminaAll(!Creator.Story().TestVaerminaAll())
		ForcePageReset()
	ElseIf a_option == vaerminaGhostId || a_option == sheoTripId || a_option == sheoBurstId
		pendingChainSpawn = 6
		If a_option == sheoTripId
			pendingChainSpawn = 7
		ElseIf a_option == sheoBurstId
			pendingChainSpawn = 8
		EndIf
		ShowMessage("It happens when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == deadBanditId
		pendingChainSpawn = 5
		ShowMessage("It appears when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == arrowsId || a_option == magickaBackId || a_option == alchemyId || a_option == combatId || a_option == pocketsId || a_option == smithId
		Creator.Story().SendCastSpeed()
		ForcePageReset()
	ElseIf a_option == vampTestId
		WAY_ChainAuras vt = Creator.Story().Auras()
		vt.VampireTestAlways = !vt.VampireTestAlways
	ElseIf a_option == researchId
		WAY_ChainAuras rs = Creator.Story().Auras()
		rs.SetResearch(!rs.ResearchOn())
	ElseIf a_option == heavyId
		Creator.Story().TestHeavy()
	ElseIf a_option == breachTestId
		pendingBreachTest = true
		ShowMessage("This happens when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == namiraWithId
		Creator.Story().SetNamiraUseKey(!Creator.Story().NamiraUseKey())
		ForcePageReset()
	ElseIf a_option == breachLookId
		Creator.Story().Auras().NextBreachLook()
	ElseIf a_option == breachMaxId
		Creator.Story().Auras().NextBreachMax()
	ElseIf a_option == gateTestId
		pendingGateTest = true
		ShowMessage("The gate opens when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == comebackTestId
		pendingComebackTest = true
		ShowMessage("Your Health drops when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == wordTestId
		pendingWordTest = true
		ShowMessage("You get the Speech experience when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == spawnDaedraId || a_option == spawnFoxId
		pendingChainSpawn = 2
		If a_option == spawnFoxId
			pendingChainSpawn = 3
		EndIf
		ShowMessage("They appear when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == heartTestId
		pendingHeartTest = true
		ShowMessage("Your Health drops when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == spawnUndeadId || a_option == spawnVampireId || a_option == spawnMageId || a_option == spawnVampFollowerId
		pendingChainSpawn = 0
		If a_option == spawnVampireId
			pendingChainSpawn = 1
		ElseIf a_option == spawnVampFollowerId
			pendingChainSpawn = 9
		ElseIf a_option == spawnMageId
			pendingChainSpawn = 4
		EndIf
		ShowMessage("They appear when you close the menu.", false, "OK", "")
		return true
	ElseIf a_option == popupId
		chains.SetChoicePopup(!chains.ChoicePopup)
	ElseIf chainAIds.Find(a_option) >= 0
		i = chainAIds.Find(a_option)
		If ShowMessage("Take the first perk of " + chains.ChainTitle[i] + "?\n\n" + chains.ChainTextA[i] + "\n\nYour pick can't be changed later.", true, "$Accept", "$Cancel")
			chains.Choose(i, 1)
		EndIf
	ElseIf chainBIds.Find(a_option) >= 0
		i = chainBIds.Find(a_option)
		If ShowMessage("Take the second perk of " + chains.ChainTitle[i] + "?\n\n" + chains.ChainTextB[i] + "\n\nYour pick can't be changed later.", true, "$Accept", "$Cancel")
			chains.Choose(i, 2)
		EndIf
	ElseIf chainAddIds.Find(a_option) >= 0
		chains.TestAddToCount(chainAddIds.Find(a_option))
	ElseIf chainJumpIds.Find(a_option) >= 0
		chains.TestJump(chainJumpIds.Find(a_option))
	ElseIf chainRowIds.Find(a_option) >= 0
		return true ; the info text says it all
	Else
		return false
	EndIf
	ForcePageReset()
	return true
EndFunction

State FamilyShape
	Event OnSelectST()
		familyTestShape = (familyTestShape + 1) % 7
		ForcePageReset()
	EndEvent
	Event OnHighlightST()
		SetInfoText("Testing (Stage 7): select to pick which family shape \"Family test: rewrite my tree\" makes: Pure Blood, Intertwined, Favored, 50-50, Outlier, Genetic Soup or How?")
	EndEvent
EndState

State FamilyRewrite
	Event OnSelectST()
		pendingFamily = familyTestShape
		ShowMessage("When you close the menu, your family tree becomes " + FamilyShapeName(familyTestShape) + "and your story is applied again (your other choices stay). Then see this page's bonus list.", false, "OK", "")
	EndEvent
	Event OnHighlightST()
		SetInfoText("Testing (Stage 7): rewrites the 8 family tree picks as the shape above, built around your own race, and applies your story again with your other choices kept, so you can see the modifier in the bonus list (e.g. Heritage: Nord +30% (Pure Blood +8)). Before your story is written, it only fills in the tree.")
	EndEvent
EndState

State ResetStory
	Event OnSelectST()
		If ShowMessage("Remove every bonus from your story and start the creator over?", true, "$Accept", "$Cancel")
			Creator.ResetStory()
			ForcePageReset()
		EndIf
	EndEvent
	Event OnHighlightST()
		SetInfoText("Removes every bonus your story gave and gives the journal back, so you can write your past again. Your fears' kill counts and the Good moments' progress start over too.")
	EndEvent
EndState

State OpenCreator
	Event OnSelectST()
		openCreatorOnClose = true
		ShowMessage("The creator will open when you close this menu.", false, "$Accept", "$Cancel")
	EndEvent
	Event OnHighlightST()
		SetInfoText("Opens the character creator once you leave the menu.")
	EndEvent
EndState

Event OnConfigClose()
	If openCreatorOnClose
		openCreatorOnClose = false
		RegisterForSingleUpdate(0.5)
	EndIf
	; testing tools picked in the menu (spawning and moving need the game running)
	WAY_PlayerAlias story = Creator.Story()
	If pendingFamily >= 0
		int shape = pendingFamily
		pendingFamily = -1
		Utility.Wait(0.5)
		Creator.TestFamilyShape(shape)
	EndIf
	If pendingSoulGear
		pendingSoulGear = false
		story.TestSoulGear()
	EndIf
	If pendingAtronach
		pendingAtronach = false
		story.TestAtronachSpell()
	EndIf
	If pendingDlc >= 0
		int d = pendingDlc
		pendingDlc = -1
		Form what = DlcTestForm(d)
		If what as Spell
			Game.GetPlayer().AddSpell(what as Spell)
		ElseIf what && d == 1
			story.TestSpawnActors(what, 3, true)
		ElseIf what
			story.TestSpawnActors(what, 1, true)
		EndIf
	EndIf
	If pendingSpawn >= 0
		int f = pendingSpawn
		pendingSpawn = -1
		Utility.Wait(0.5) ; returns once the menus are closed
		story.TestSpawnFor(f)
	EndIf
	If pendingChainSpawn >= 0
		int which = pendingChainSpawn
		pendingChainSpawn = -1
		Utility.Wait(0.5)
		story.TestSpawnWeak(which)
	EndIf
	If pendingHeartTest
		pendingHeartTest = false
		Utility.Wait(0.5)
		story.TestSecondHeart()
	EndIf
	If pendingWordTest
		pendingWordTest = false
		Utility.Wait(0.5)
		story.TestWord()
	EndIf
	If pendingComebackTest
		pendingComebackTest = false
		Utility.Wait(0.5)
		story.TestComeback()
	EndIf
	If pendingGateTest
		pendingGateTest = false
		Utility.Wait(0.5)
		story.TestGate()
	EndIf
	If pendingBreachTest
		pendingBreachTest = false
		Utility.Wait(0.5)
		story.TestBreach()
	EndIf
	If pendingLegionTest > 0
		int which = pendingLegionTest
		pendingLegionTest = 0
		Utility.Wait(0.5)
		If which == 1
			story.TestLegion()
		ElseIf which == 2
			story.TestLegionCommander()
		ElseIf which == 3
			story.TestSwarm()
		Else
			story.TestSwarmFall()
		EndIf
	EndIf
EndEvent

Event OnUpdate()
	Creator.OpenCreator()
EndEvent

; 0.33.0: Namira's feed key
Event OnOptionKeyMapChange(int a_option, int a_keyCode, string a_conflictControl, string a_conflictName)
	If a_option == namiraKeyId
		If a_conflictControl != "" && !ShowMessage("This key is already used for \"" + a_conflictControl + "\". Use it anyway?", true, "Yes", "No")
			return
		EndIf
		Creator.Story().SetNamiraKey(a_keyCode)
		SetKeyMapOptionValue(namiraKeyId, a_keyCode, false)
	EndIf
EndEvent
