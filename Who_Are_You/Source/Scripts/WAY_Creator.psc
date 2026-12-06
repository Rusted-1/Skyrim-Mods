Scriptname WAY_Creator extends Quest
{Who Are You? - the character creator. Reads every step and option from
Data/SKSE/Plugins/WhoAreYou/options.json, walks the player through the choices with
UIExtensions list menus, then applies the chosen background.
Attach to quest WAY_CreatorQuest (Start Game Enabled, Run Once).}

; ============================================================ properties
Actor Property PlayerRef Auto
Book Property WAY_JournalBook Auto
{The inventory copy of the "Who Are You?" journal.}
GlobalVariable Property WAY_StoryWritten Auto
{Set to 1 once the player confirms their story.}
Message Property WAY_DetailsMsg Auto
{Fixed pop-up "Take this into your past?": "Choose this" (0) / "Back" (1). The option's description is
shown first in a Debug.MessageBox (alias text replacement only showed "[...]" in game).}
Message Property WAY_ConfirmMsg Auto
{Fixed pop-up "Write your past? It can't be changed afterwards.": Yes (0) / No (1).}
Message Property WAY_StartOverMsg Auto
{Fixed pop-up "Clear every choice and start over?": Yes (0) / No (1).}
Faction Property WAY_BountyTargetFaction Auto
{Targets of the Jarls' bounty quests are put in here; Jyggalag's perk deals extra damage to them.}

string Property OPTIONS_PATH = "Data/SKSE/Plugins/WhoAreYou/options.json" AutoReadOnly
string Property AP_PLUGIN = "AlternatePerspective.esp" AutoReadOnly
string Property AP_PATCH = "WhoAreYou - Alternate Perspective.esp" AutoReadOnly
int Property AP_START_CELL = 0x2C1D00 AutoReadOnly
string Property HIDDEN_LABEL = "#hidden" AutoReadOnly

; ============================================================ saved state
string[] Property Choices Auto Hidden ; one option id per step, "" = not chosen yet
bool Property Confirmed = false Auto Hidden
bool Property JournalGiven = false Auto Hidden

bool busy = false
int data = 0 ; JContainers handle for options.json
string[] testGood       ; Good moments the Testing page added (0.10.0)
int testGoodCount = 0

; Undo log of what ApplyStory() did, so ResetStory() can take it back while testing.
Form[] appliedForms
string[] appliedAV
float[] appliedAVValue
string[] appliedLabel ; display label for stat bonuses, e.g. "+5 Stamina "
int appliedCount = 0

; Family-tree abilities whose numbers are set in game (base + generation bonuses). SKSE's
; SetNthEffectMagnitude lasts only until the game closes, so OnGameLoaded() sets them again.
Spell[] scaledSpells
float[] scaledValue
int scaledCount = 0

; Menu actions stored per list entry
int ACT_NONE = -1
int ACT_RANDOM_STEP = -2
int ACT_RANDOM_ALL = -3
int ACT_BACK = -4
int ACT_SUMMARY = -5
int ACT_CONFIRM = -6
int ACT_START_OVER = -7
int ACT_STEP_INFO = -8 ; the step's title entry: shows what the step is about
int[] entryAction

; Wizard results
int GO_CLOSE = 0
int GO_NEXT = 1
int GO_BACK = 2
int GO_SUMMARY = 3

; ============================================================ start-up
Event OnInit()
	InitArrays()
	RegisterForSingleUpdate(3.0)
EndEvent

Function InitArrays()
	If !Choices
		Choices = new string[32]
	EndIf
	If !appliedForms
		appliedForms = new Form[128]
		appliedAV = new string[128]
		appliedAVValue = new float[128]
	EndIf
	If !appliedLabel
		appliedLabel = new string[128]
	EndIf
	If !entryAction
		entryAction = new int[128]
	EndIf
	If !scaledSpells
		scaledSpells = new Spell[16]
		scaledValue = new float[16]
	EndIf
EndFunction

; Called by WAY_PlayerAlias on every save load.
Function OnGameLoaded()
	InitArrays()
	If !Confirmed
		return
	EndIf
	int i = 0
	While i < scaledCount
		Spell s = scaledSpells[i]
		If s
			SetAllMagnitudes(s, scaledValue[i])
			If PlayerRef.HasSpell(s) ; re-add so the active effect picks up the number
				PlayerRef.RemoveSpell(s)
				PlayerRef.AddSpell(s, false)
			EndIf
		EndIf
		i += 1
	EndWhile
	RefreshSpeed()
	MarkBountyTargets()
EndFunction

; Jyggalag: a perk can't look into another quest's aliases, so the target of every running Jarl
; bounty quest (Skyrim.esm BQ01-BQ04, alias 7 "Bounty") goes into WAY_BountyTargetFaction, which
; the perk checks. Runs on every location change, save load and when the story is confirmed.
; Joining the faction changes nothing else (it has no relations).
Function MarkBountyTargets()
	If !Confirmed || !WAY_BountyTargetFaction
		return
	EndIf
	MarkBountyTarget(0x095125) ; BQ01
	MarkBountyTarget(0x0BD77F) ; BQ02
	MarkBountyTarget(0x0BD78C) ; BQ03
	MarkBountyTarget(0x0CBA9A) ; BQ04
EndFunction

Function MarkBountyTarget(int questId)
	Quest q = Game.GetFormFromFile(questId, "Skyrim.esm") as Quest
	If !q || !q.IsRunning()
		return
	EndIf
	ReferenceAlias target = q.GetAlias(7) as ReferenceAlias
	If !target
		return
	EndIf
	Actor a = target.GetActorReference()
	If a && !a.IsInFaction(WAY_BountyTargetFaction)
		a.AddToFaction(WAY_BountyTargetFaction)
	EndIf
EndFunction

; Sets a family-tree ability's number: every effect's magnitude, and for an effect that carries a
; perk (Orsimer, Khajiit), every perk entry's multiplier (2% -> 1.02).
Function SetAllMagnitudes(Spell s, float value)
	int n = s.GetNumEffects()
	int k = 0
	While k < n
		s.SetNthEffectMagnitude(k, value)
		MagicEffect fx = s.GetNthEffectMagicEffect(k)
		Perk p = None
		If fx
			p = fx.GetPerk()
		EndIf
		If p
			int entries = p.GetNumEntries()
			int j = 0
			While j < entries
				p.SetNthEntryValue(j, 0, 1.0 + value / 100.0)
				j += 1
			EndWhile
		EndIf
		k += 1
	EndWhile
EndFunction

; Move speed (SpeedMult) changes only show once the game recalculates movement; nudging carry
; weight forces that.
Function RefreshSpeed()
	PlayerRef.ModActorValue("CarryWeight", 0.1)
	PlayerRef.ModActorValue("CarryWeight", -0.1)
EndFunction

; Watches the start of a new game. With the Alternate Perspective patch the pedestal in
; AP's start room opens the creator, so we only wait. Anywhere else (or once the player
; leaves AP's start room without finishing), the journal goes into the player's pack.
Event OnUpdate()
	If Confirmed || JournalGiven
		return
	EndIf
	Cell here = PlayerRef.GetParentCell()
	If !here
		RegisterForSingleUpdate(2.0)
		return
	EndIf
	If IsAPPatchInstalled() && here == GetAPStartCell()
		RegisterForSingleUpdate(2.0)
		return
	EndIf
	If !Game.IsFightingControlsEnabled() ; e.g. the Helgen cart ride
		RegisterForSingleUpdate(5.0)
		return
	EndIf
	GiveJournal()
EndEvent

Function GiveJournal()
	JournalGiven = true
	If PlayerRef.GetItemCount(WAY_JournalBook) == 0
		PlayerRef.AddItem(WAY_JournalBook, 1, true)
		Debug.Notification("A worn journal titled \"Who Are You?\" is in your pack.")
	EndIf
EndFunction

Cell Function GetAPStartCell()
	If Game.GetModByName(AP_PLUGIN) == 255
		return None
	EndIf
	return Game.GetFormFromFile(AP_START_CELL, AP_PLUGIN) as Cell
EndFunction

; True when the AP patch is active: looks up the pedestal it places (local ID 0x800). Works the same
; for ESL and regular plugins, unlike GetModByName/GetLightModByName.
bool Function IsAPPatchInstalled()
	return Game.GetFormFromFile(0x800, AP_PATCH) != None
EndFunction

; ============================================================ options.json access
bool Function LoadData()
	int fresh = JValue.readFromFile(OPTIONS_PATH)
	If !fresh || !JValue.isMap(fresh)
		Debug.MessageBox("[Who Are You?]\nCould not read " + OPTIONS_PATH + ".\nIs JContainers installed and the mod deployed?")
		return false
	EndIf
	data = JValue.releaseAndRetain(data, fresh, "WhoAreYou")
	return true
EndFunction

int Function StepCount()
	return JArray.count(JMap.getObj(data, "steps"))
EndFunction

int Function GetStep(int i)
	return JArray.getObj(JMap.getObj(data, "steps"), i)
EndFunction

; DISPLAY TEXT RULE: everything the player sees comes from a "label" field in options.json. Labels
; end in an invisible space, so they never match another mod's identical word: Papyrus keeps one
; case-insensitive copy of every string ("Imperial" -> "IMPERIAL"). Never display "name"/"title".
string Function Shown(int obj, string labelKey, string fallbackKey)
	string s = JMap.getStr(obj, labelKey)
	If s == ""
		s = JMap.getStr(obj, fallbackKey) + " "
	EndIf
	return s
EndFunction

string Function StepTitle(int i)
	return Shown(GetStep(i), "label", "title")
EndFunction

; Title entry at the top of a step's list, e.g. "== Parents - the female line == ".
string Function StepHead(int i)
	string s = JMap.getStr(GetStep(i), "head_label")
	If s == ""
		s = "== " + JMap.getStr(GetStep(i), "title") + " == "
	EndIf
	return s
EndFunction

; Short step name with its colon for the summary list, e.g. "Moment 3: " (keeps rows on one line).
string Function StepShort(int i)
	string s = JMap.getStr(GetStep(i), "short_label")
	If s == ""
		s = JMap.getStr(GetStep(i), "short") + ": "
	EndIf
	return s
EndFunction

int Function StepList(int i)
	return JMap.getObj(JMap.getObj(data, "lists"), JMap.getStr(GetStep(i), "list"))
EndFunction

int Function FindOption(int list, string optionId)
	If optionId == ""
		return -1
	EndIf
	int n = JArray.count(list)
	int i = 0
	While i < n
		If JMap.getStr(JArray.getObj(list, i), "id") == optionId
			return i
		EndIf
		i += 1
	EndWhile
	return -1
EndFunction

; Display name of the option chosen for step i, or "" (used by the MCM too).
string Function ChoiceName(int i)
	int list = StepList(i)
	int idx = FindOption(list, Choices[i])
	If idx < 0
		return ""
	EndIf
	return Shown(JArray.getObj(list, idx), "label", "name")
EndFunction

; Full description of the option chosen for step i, or "" (MCM).
string Function ChoiceDesc(int i)
	int list = StepList(i)
	int idx = FindOption(list, Choices[i])
	If idx < 0
		return ""
	EndIf
	return JMap.getStr(JArray.getObj(list, idx), "desc")
EndFunction

; How many bonuses the chosen option for step i actually has built so far (MCM).
int Function ChoiceEffectCount(int i)
	int list = StepList(i)
	int idx = FindOption(list, Choices[i])
	If idx < 0
		return 0
	EndIf
	return JArray.count(JMap.getObj(JArray.getObj(list, idx), "effects"))
EndFunction

; How much of the chosen option's design is built (MCM): "all", "part", "none", or "nothing"
; (a choice with no bonuses by design, e.g. no prejudice).
string Function ChoiceStatus(int i)
	int list = StepList(i)
	int idx = FindOption(list, Choices[i])
	If idx < 0
		return "none"
	EndIf
	string s = JMap.getStr(JArray.getObj(list, idx), "status")
	If s == ""
		return "none"
	EndIf
	return s
EndFunction

; Does the chosen option for step i have a script bonus of this kind (e.g. "cast_speed")? (MCM)
bool Function ChoiceHasScript(int i, string what)
	int list = StepList(i)
	int idx = FindOption(list, Choices[i])
	If idx < 0
		return false
	EndIf
	int effs = JMap.getObj(JArray.getObj(list, idx), "effects")
	int n = JArray.count(effs)
	int k = 0
	While k < n
		int eff = JArray.getObj(effs, k)
		If JMap.getStr(eff, "type") == "script" && JMap.getStr(eff, "what") == what
			return true
		EndIf
		k += 1
	EndWhile
	return false
EndFunction

; The casting-speed bonus is in the story, but WhoAreYou.dll isn't loaded (MCM).
bool Function CastSpeedMissing()
	return Story().CastSpeedMissing()
EndFunction

; The bonuses ApplyStory actually gave the character (MCM "Active bonuses").
int Function AppliedCount()
	return appliedCount
EndFunction

string Function AppliedLabel(int i)
	If i < 0 || i >= appliedCount
		return ""
	EndIf
	If appliedLabel[i] == HIDDEN_LABEL
		return ""
	ElseIf appliedLabel[i] != ""
		return appliedLabel[i]
	EndIf
	If appliedForms[i]
		Spell s = appliedForms[i] as Spell
		int f = -1
		If s
			f = Story().FearAbility.Find(s)
		EndIf
		If f >= 0 && Story().FearStageOf(f) == 3
			return s.GetName() + " (conquered) " ; Stage 3: the Conquered perk is on
		ElseIf f >= 0 && !PlayerRef.HasSpell(s)
			return s.GetName() + " (overcome) " ; Stage 3: the fear's penalty was removed
		EndIf
		return appliedForms[i].GetName()
	EndIf
	int amount = appliedAVValue[i] as int
	return amount + " " + appliedAV[i] + " "
EndFunction

; May option `opt` be picked for step `stepIdx`?
; - chain follow-ups need their earlier moment picked in an EARLIER step
; - a defining moment can't be picked twice
bool Function IsAllowed(int stepIdx, int opt)
	string optId = JMap.getStr(opt, "id")
	string req = JMap.getStr(opt, "requires")
	If req != "" && !ChosenBefore(req, stepIdx)
		return false
	EndIf
	string listName = JMap.getStr(GetStep(stepIdx), "list")
	If listName == "good" || listName == "bad"
		int n = StepCount()
		int i = 0
		While i < n
			If i != stepIdx && Choices[i] == optId
				return false
			EndIf
			i += 1
		EndWhile
	EndIf
	return true
EndFunction

bool Function ChosenBefore(string optId, int stepIdx)
	int i = 0
	While i < stepIdx
		If Choices[i] == optId
			return true
		EndIf
		i += 1
	EndWhile
	return false
EndFunction

; Drops later picks that are no longer allowed (e.g. a follow-up whose earlier moment changed).
Function DropInvalidChoices()
	int n = StepCount()
	int i = 0
	While i < n
		If Choices[i] != ""
			int list = StepList(i)
			int idx = FindOption(list, Choices[i])
			If idx < 0 || !IsAllowed(i, JArray.getObj(list, idx))
				Choices[i] = ""
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

bool Function RandomizeStep(int stepIdx)
	int list = StepList(stepIdx)
	int n = JArray.count(list)
	int[] allowed = Utility.CreateIntArray(n, -1)
	int count = 0
	int i = 0
	While i < n
		If IsAllowed(stepIdx, JArray.getObj(list, i))
			allowed[count] = i
			count += 1
		EndIf
		i += 1
	EndWhile
	If count == 0
		return false
	EndIf
	Choices[stepIdx] = JMap.getStr(JArray.getObj(list, allowed[Utility.RandomInt(0, count - 1)]), "id")
	return true
EndFunction

Function RandomizeEverything()
	int n = StepCount()
	int i = 0
	While i < n
		Choices[i] = ""
		i += 1
	EndWhile
	i = 0
	While i < n
		RandomizeStep(i)
		i += 1
	EndWhile
EndFunction

int Function FirstOpenStep()
	int n = StepCount()
	int i = 0
	While i < n
		If Choices[i] == ""
			return i
		EndIf
		i += 1
	EndWhile
	return n
EndFunction

; ============================================================ the wizard
Function OpenCreator()
	If busy
		return
	EndIf
	If Confirmed
		Debug.MessageBox("Your past has already been written.")
		return
	EndIf
	InitArrays()
	If !LoadData()
		return
	EndIf
	busy = true
	DropInvalidChoices()
	int n = StepCount()
	int stepIdx = FirstOpenStep()
	bool running = true
	While running
		int go
		If stepIdx >= n
			go = ShowSummary()
			If go == GO_BACK
				stepIdx = n - 1
			ElseIf go >= 100 ; jump to a step to change it
				stepIdx = go - 100
			ElseIf go == GO_NEXT ; story confirmed
				running = false
			ElseIf go == GO_CLOSE
				running = false
			EndIf
		Else
			go = ShowStep(stepIdx)
			If go == GO_NEXT
				stepIdx = NextStepAfter(stepIdx)
			ElseIf go == GO_BACK
				If stepIdx > 0
					stepIdx -= 1
				EndIf
			ElseIf go == GO_SUMMARY
				stepIdx = n
			Else
				running = false
			EndIf
		EndIf
	EndWhile
	busy = false
	If !Confirmed
		Debug.Notification("Your past is saved. Open the journal again to continue.")
	EndIf
EndFunction

; After a pick, go to the next unanswered step; if everything is answered, to the summary.
int Function NextStepAfter(int stepIdx)
	DropInvalidChoices()
	int n = StepCount()
	int i = stepIdx + 1
	While i < n
		If Choices[i] == ""
			return i
		EndIf
		i += 1
	EndWhile
	return FirstOpenStep()
EndFunction

UIListMenu Function NewMenu()
	UIListMenu menu = UIExtensions.GetMenu("UIListMenu", true) as UIListMenu
	int i = 0
	While i < entryAction.Length
		entryAction[i] = ACT_NONE
		i += 1
	EndWhile
	return menu
EndFunction

int Function AddEntry(UIListMenu menu, string text, int actionCode, int parentEntry = -1, bool hasChildren = false)
	int e = menu.AddEntryItem(text, parentEntry, -1, hasChildren)
	If e >= 0 && e < entryAction.Length
		entryAction[e] = actionCode
	EndIf
	return e
EndFunction

; Opens the menu and returns the actionCode of the picked entry, or ACT_NONE if closed with Esc/Tab.
; OpenMenu()'s return value is NOT used: UIListMenu treats a pick whose callback is -1 (the default)
; like "Back" and returns 0 even though something was picked. GetResultInt() is -1 only when the
; menu was closed without a pick.
int Function RunMenu(UIListMenu menu)
	menu.OpenMenu()
	int e = menu.GetResultInt()
	If e < 0 || e >= entryAction.Length
		return ACT_NONE
	EndIf
	return entryAction[e]
EndFunction

int Function ShowStep(int stepIdx)
	int n = StepCount()
	int list = StepList(stepIdx)
	int count = JArray.count(list)
	While true
		; The list menu can't show plain (non-selectable) text, so every entry is something to act
		; on. The step's title goes in a notification; the current pick is marked on its own entry.
		Debug.Notification((stepIdx + 1) + "/" + n + " - * marks your current pick")
		UIListMenu menu = NewMenu()
		; Title entry: says which step this is (e.g. which part of the family line); selecting it
		; explains the step.
		AddEntry(menu, StepHead(stepIdx), ACT_STEP_INFO)
		string currentId = Choices[stepIdx]
		; options, grouped when they carry a "group"
		string[] groupNames = Utility.CreateStringArray(16, "")
		int[] groupEntry = Utility.CreateIntArray(16, -1)
		int groups = 0
		int i = 0
		While i < count
			int opt = JArray.getObj(list, i)
			If IsAllowed(stepIdx, opt)
				string group = JMap.getStr(opt, "group")
				int parentEntry = -1
				If group != ""
					int g = groupNames.Find(group)
					If g < 0 && groups < 16
						g = groups
						groupNames[g] = group
						groupEntry[g] = AddEntry(menu, Shown(opt, "group_label", "group"), ACT_NONE, -1, true)
						groups += 1
					EndIf
					parentEntry = groupEntry[g]
				EndIf
				string entryText = Shown(opt, "label", "name")
				If currentId != "" && JMap.getStr(opt, "id") == currentId
					entryText = "* " + entryText
				EndIf
				AddEntry(menu, entryText, i, parentEntry)
			EndIf
			i += 1
		EndWhile
		AddEntry(menu, "-- Pick one at random", ACT_RANDOM_STEP)
		AddEntry(menu, "-- Randomize everything", ACT_RANDOM_ALL)
		If FirstOpenStep() >= n
			AddEntry(menu, "-- Go to the summary", ACT_SUMMARY)
		EndIf
		If stepIdx > 0
			AddEntry(menu, "<< Back", ACT_BACK)
		EndIf

		int act = RunMenu(menu)
		If act >= 0
			int picked = JArray.getObj(list, act)
			If ShowDetails(picked)
				Choices[stepIdx] = JMap.getStr(picked, "id")
				return GO_NEXT
			EndIf
		ElseIf act == ACT_RANDOM_STEP
			RandomizeStep(stepIdx)
			Debug.Notification(StepShort(stepIdx) + ChoiceName(stepIdx))
			return GO_NEXT
		ElseIf act == ACT_RANDOM_ALL
			RandomizeEverything()
			return GO_SUMMARY
		ElseIf act == ACT_SUMMARY
			return GO_SUMMARY
		ElseIf act == ACT_BACK
			return GO_BACK
		ElseIf act == ACT_STEP_INFO
			Debug.MessageBox(StepTitle(stepIdx) + "\n\n" + JMap.getStr(GetStep(stepIdx), "help"))
			WaitForMessageBox()
		ElseIf act == ACT_NONE && menu.GetResultInt() < 0
			return GO_CLOSE ; Esc / Tab closes the creator; choices so far are kept
		EndIf
		; "Back" in the details pop-up: show the step again
	EndWhile
	return GO_CLOSE
EndFunction

; Shows an option's name and full description in a plain message box (OK), then asks with a fixed
; pop-up "Take this into your past?" - Choose this / Back. Returns true if the player chooses it.
; The description is ONE whole string from options.json; never split text into words in Papyrus
; (the VM keeps one case-insensitive copy of every string: "body" -> "BODY").
bool Function ShowDetails(int opt)
	Debug.MessageBox(Shown(opt, "label", "name") + "\n\n" + JMap.getStr(opt, "desc"))
	WaitForMessageBox()
	If WAY_DetailsMsg
		return WAY_DetailsMsg.Show() == 0
	EndIf
	UIListMenu menu = NewMenu() ; fallback if the pop-up record is missing
	AddEntry(menu, ">> Choose this", ACT_CONFIRM)
	AddEntry(menu, "<< Back", ACT_BACK)
	return RunMenu(menu) == ACT_CONFIRM
EndFunction

; Waits until a Debug.MessageBox has been opened and closed again.
Function WaitForMessageBox()
	int tries = 20
	While !UI.IsMenuOpen("MessageBoxMenu") && tries > 0
		Utility.WaitMenuMode(0.1)
		tries -= 1
	EndWhile
	While UI.IsMenuOpen("MessageBoxMenu")
		Utility.WaitMenuMode(0.2)
	EndWhile
EndFunction

; Returns GO_NEXT when confirmed, GO_BACK, GO_CLOSE, or 100 + step index to change a step.
int Function ShowSummary()
	int n = StepCount()
	While true
		; Every entry is something to act on (select a line to change that step).
		Debug.Notification("Your past: select a line to change it.")
		UIListMenu menu = NewMenu()
		int i = 0
		While i < n
			AddEntry(menu, StepShort(i) + ChoiceName(i), 100 + i)
			i += 1
		EndWhile
		AddEntry(menu, ">> Confirm - this is who I am", ACT_CONFIRM)
		AddEntry(menu, "-- Randomize everything", ACT_RANDOM_ALL)
		AddEntry(menu, "-- Start over", ACT_START_OVER)
		AddEntry(menu, "<< Back", ACT_BACK)
		int act = RunMenu(menu)
		If act >= 100
			return act
		ElseIf act == ACT_CONFIRM
			If AskYesNo(WAY_ConfirmMsg, "Write your past? It can't be changed afterwards.")
				ApplyStory()
				return GO_NEXT
			EndIf
		ElseIf act == ACT_RANDOM_ALL
			RandomizeEverything()
		ElseIf act == ACT_START_OVER
			If AskYesNo(WAY_StartOverMsg, "Clear every choice and start over?")
				ClearChoices()
				return 100
			EndIf
		ElseIf act == ACT_BACK
			return GO_BACK
		ElseIf menu.GetResultInt() < 0
			return GO_CLOSE
		EndIf
	EndWhile
	return GO_CLOSE
EndFunction

; A fixed Skyrim pop-up with the question and only two buttons, Yes (0) and No (1).
bool Function AskYesNo(Message popup, string question)
	If popup
		return popup.Show() == 0
	EndIf
	Debug.Notification(question) ; fallback if the pop-up record is missing
	UIListMenu menu = NewMenu()
	AddEntry(menu, ">> Yes", ACT_CONFIRM)
	AddEntry(menu, "<< No", ACT_BACK)
	return RunMenu(menu) == ACT_CONFIRM
EndFunction

Function ClearChoices()
	int i = 0
	While i < Choices.Length
		Choices[i] = ""
		i += 1
	EndWhile
EndFunction

; ============================================================ Testing page: Good moments (0.10.0)
; Gives a Good moment's whole starting bonus as the story would (its effects in options.json), logged
; like the story's own, so Reset my story removes it.
bool Function TestGoodAdded(string oid)
	return testGood && testGood.Find(oid) >= 0
EndFunction

Function TestAddGood(string oid)
	If TestGoodAdded(oid)
		return
	ElseIf Choices && Choices.Find(oid) >= 0
		Debug.Notification("That moment is already in your story.")
		return
	ElseIf !data && !LoadData()
		return
	EndIf
	int list = JMap.getObj(JMap.getObj(data, "lists"), "good")
	int idx = FindOption(list, oid)
	If idx < 0
		return
	EndIf
	If !testGood
		testGood = new string[64]
	EndIf
	If testGoodCount < testGood.Length
		testGood[testGoodCount] = oid
		testGoodCount += 1
	EndIf
	int effects = JMap.getObj(JArray.getObj(list, idx), "effects")
	int k = 0
	int ec = JArray.count(effects)
	While k < ec
		ApplyEffect(JArray.getObj(effects, k), 0)
		k += 1
	EndWhile
	RefreshSpeed()
	Debug.Notification("Added for testing: " + JMap.getStr(JArray.getObj(list, idx), "name"))
EndFunction

; ============================================================ applying the story
Function ApplyStory()
	int n = StepCount()
	int i = 0
	While i < n
		int list = StepList(i)
		int idx = FindOption(list, Choices[i])
		If idx >= 0
			int effects = JMap.getObj(JArray.getObj(list, idx), "effects")
			int k = 0
			int ec = JArray.count(effects)
			While k < ec
				ApplyEffect(JArray.getObj(effects, k), i)
				k += 1
			EndWhile
		EndIf
		i += 1
	EndWhile
	RefreshSpeed()
	Confirmed = true
	Story().UpdateInjuryWatch() ; the injuries' moment parts (jumps, shouts, spells, crafting...)
	MarkBountyTargets()
	WAY_StoryWritten.SetValue(1)
	PlayerRef.RemoveItem(WAY_JournalBook, PlayerRef.GetItemCount(WAY_JournalBook), true)
	Debug.Notification("Your past has been written.")
EndFunction

; eff: one entry of an option's "effects"; stepIdx: the step that option was picked in. A race
; appears in up to 8 family-tree steps, but its ability is added once (the first time) with the
; total for the whole tree.
Function ApplyEffect(int eff, int stepIdx)
	string kind = JMap.getStr(eff, "type")
	If kind == "spell"
		Spell s = JMap.getForm(eff, "form") as Spell
		If !s
			WarnMissing(eff)
		ElseIf JMap.getStr(eff, "when") == "parent" && JMap.getStr(GetStep(stepIdx), "gen") != "parents"
			; e.g. Argonian water breathing: only from a parent pick
		ElseIf !PlayerRef.HasSpell(s)
			If JMap.getStr(eff, "scale") == "family"
				float total = FamilyTotal(Choices[stepIdx], JMap.getInt(eff, "base"))
				SetAllMagnitudes(s, total)
				If scaledCount < scaledSpells.Length
					scaledSpells[scaledCount] = s
					scaledValue[scaledCount] = total
					scaledCount += 1
				EndIf
				PlayerRef.AddSpell(s, false)
				LogForm(s)
				appliedLabel[appliedCount - 1] = s.GetName() + " +" + (total as int) + JMap.getStr(eff, "unit") + " "
			Else
				PlayerRef.AddSpell(s, false)
				LogForm(s)
				If JMap.getInt(eff, "hidden") == 1 ; a helper (e.g. the kill watcher): not listed in the MCM
					appliedLabel[appliedCount - 1] = HIDDEN_LABEL
				EndIf
			EndIf
		EndIf
	ElseIf kind == "perk"
		Perk p = JMap.getForm(eff, "form") as Perk
		If !p
			WarnMissing(eff)
		ElseIf !PlayerRef.HasPerk(p)
			PlayerRef.AddPerk(p)
			LogForm(p)
		EndIf
	ElseIf kind == "av"
		string avName = JMap.getStr(eff, "av")
		float value = JMap.getFlt(eff, "value")
		PlayerRef.SetActorValue(avName, PlayerRef.GetBaseActorValue(avName) + value)
		If appliedCount < appliedAV.Length
			appliedAV[appliedCount] = avName
			appliedAVValue[appliedCount] = value
			appliedLabel[appliedCount] = JMap.getStr(eff, "label")
			appliedCount += 1
		EndIf
	ElseIf kind == "script"
		; step 3: run by WAY_PlayerAlias (persuasion, container finds, kills, drinks, books)
		float amount = JMap.getFlt(eff, "value")
		If JMap.getStr(eff, "scale") == "family"
			If ChosenBefore(Choices[stepIdx], stepIdx)
				return ; a race counts once, with the whole tree's total
			EndIf
			amount = FamilyTotal(Choices[stepIdx], JMap.getInt(eff, "base"))
		EndIf
		Story().AddBonus(JMap.getStr(eff, "what"), amount, JMap.getStr(eff, "who"), JMap.getObj(eff, "races"))
	EndIf
	; other effect types arrive in later stages
EndFunction

WAY_PlayerAlias Function Story()
	return GetAlias(0) as WAY_PlayerAlias
EndFunction

; A race's family-tree total: its base (2) once, plus the generation bonus of every pick of it
; (ancestors +1, great-grandparents +2, grandparents +3, parents +4). Decision 1, option (a).
float Function FamilyTotal(string raceId, int base)
	int total = base
	int n = StepCount()
	int i = 0
	While i < n
		If Choices[i] == raceId
			total += JMap.getInt(GetStep(i), "gen_bonus")
		EndIf
		i += 1
	EndWhile
	return total as float
EndFunction

Function LogForm(Form f)
	If appliedCount < appliedForms.Length
		appliedForms[appliedCount] = f
		appliedCount += 1
	EndIf
EndFunction

Function WarnMissing(int eff)
	Debug.Trace("[Who Are You?] Effect form not found: " + JMap.getStr(eff, "form"))
	Debug.Notification("Who Are You?: a bonus could not be found (see options.json).")
EndFunction

; Testing aid (MCM): undo everything ApplyStory did and clear the choices.
Function ResetStory()
	int i = 0
	While i < appliedCount
		If appliedForms[i] as Spell
			PlayerRef.RemoveSpell(appliedForms[i] as Spell)
		ElseIf appliedForms[i] as Perk
			PlayerRef.RemovePerk(appliedForms[i] as Perk)
		ElseIf appliedAV[i] != ""
			PlayerRef.SetActorValue(appliedAV[i], PlayerRef.GetBaseActorValue(appliedAV[i]) - appliedAVValue[i])
		EndIf
		appliedForms[i] = None
		appliedAV[i] = ""
		appliedAVValue[i] = 0.0
		appliedLabel[i] = ""
		i += 1
	EndWhile
	appliedCount = 0
	i = 0
	While i < scaledCount
		scaledSpells[i] = None
		scaledValue[i] = 0.0
		i += 1
	EndWhile
	scaledCount = 0
	i = 0
	While testGood && i < testGood.Length
		testGood[i] = "" ; Good moments the Testing page added (undone above with the rest)
		i += 1
	EndWhile
	testGoodCount = 0
	Story().ClearBonuses()
	RefreshSpeed()
	ClearChoices()
	Confirmed = false
	WAY_StoryWritten.SetValue(0)
	JournalGiven = false
	GiveJournal()
EndFunction
