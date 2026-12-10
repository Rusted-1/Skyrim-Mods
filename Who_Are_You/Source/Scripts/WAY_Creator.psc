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
int ACT_FAMILY_INFO = -9 ; the summary's "Family:" entry (Stage 7): what the family's modifiers give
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
			f = Story().FearAbilities.Find(s)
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
		WorkOutFamily() ; Stage 7: name the family's unique modifiers, once the tree is filled in
		If famShape != ""
			AddEntry(menu, "Family: " + famShape, ACT_FAMILY_INFO)
		EndIf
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
		ElseIf act == ACT_FAMILY_INFO
			Debug.MessageBox(FamilyDetails())
			WaitForMessageBox()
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

; ============================================================ Stage 7 (0.34.0): the family tree's unique modifiers
; Worked out from the 8 tree picks (and your own race) when the story is applied; FamilyTotal adds them to the
; race totals, and the MCM's labels name them, e.g. "Heritage: Nord +30% (Pure Blood +8)".
; Pure Blood: all 8 one race, +8 (nothing else). Intertwined: the male line all one race and the female line all
; another, +2 to both (not Favored or 50-50). Favored: one line all one race, +6. 50-50: 4 and 4 of two races,
; mixed between the lines, +3 to both. Outlier: 7 one race and one parent another, +1 to that parent's race.
; Genetic Soup: all 8 different, +1 to each. How?: your race is neither parent's, +1 to each parent's race.
string[] famRace  ; a race id that gets a modifier
int[] famBonus
string[] famNote  ; e.g. "Favored +6, How? +1"
int famCount = 0
string famShape = "" ; the modifiers' names, e.g. "Favored, How? "
string[] famMsg      ; 0.35.0: one notification per modifier, e.g. "Family bonus Pure Blood unlocked: +8 to your Nord bonus."
int famMsgCount = 0

; 0.35.0 (Rusted-1: "a notification to the player to let them know they have one of these perks").
Function ShowFamilyNotes()
	int i = 0
	While famMsg && i < famMsgCount
		Debug.Notification(famMsg[i])
		i += 1
	EndWhile
EndFunction

; A tree race's name with its trailing space ("Nord "), for the notifications.
string Function RaceName(string raceId)
	int list = JMap.getObj(JMap.getObj(data, "lists"), "races")
	int idx = FindOption(list, raceId)
	If idx < 0
		return "family "
	EndIf
	return Shown(JArray.getObj(list, idx), "label", "name")
EndFunction

Function WorkOutFamily()
	famRace = new string[16]
	famBonus = new int[16]
	famNote = new string[16]
	famCount = 0
	famShape = ""
	famMsg = new string[8]
	famMsgCount = 0
	string[] male = new string[4]
	string[] female = new string[4]
	string[] all = new string[8]
	int nm = 0
	int nf = 0
	int n = StepCount()
	int i = 0
	While i < n && Choices && i < Choices.Length
		string side = JMap.getStr(GetStep(i), "side") ; tree steps only, ancestors first, parents last
		If side == "m" && nm < 4
			male[nm] = Choices[i]
			all[nm] = Choices[i]
			nm += 1
		ElseIf side == "f" && nf < 4
			female[nf] = Choices[i]
			all[4 + nf] = Choices[i]
			nf += 1
		EndIf
		i += 1
	EndWhile
	If nm != 4 || nf != 4 || all.Find("") >= 0
		return ; not every tree pick made yet
	EndIf
	; 0.38.0: the modifiers from Tools/balance.json (family_tree)
	int pure = WAY_Balance.family_tree__pure_blood()
	int twined = WAY_Balance.family_tree__intertwined()
	int favored = WAY_Balance.family_tree__favored()
	int fifty = WAY_Balance.family_tree__fifty_fifty()
	int outlier = WAY_Balance.family_tree__outlier()
	int soupMod = WAY_Balance.family_tree__genetic_soup()
	int how = WAY_Balance.family_tree__how()
	string father = male[3]
	string mother = female[3]
	bool maleAll = male[1] == male[0] && male[2] == male[0] && male[3] == male[0]
	bool femaleAll = female[1] == female[0] && female[2] == female[0] && female[3] == female[0]
	If maleAll && femaleAll && male[0] == female[0]
		AddFamilyMod(male[0], pure, "Pure Blood ")
		AddShape("Pure Blood ", "+" + pure + " to your " + RaceName(male[0]) + "bonus. ")
	ElseIf maleAll && femaleAll
		AddFamilyMod(male[0], twined, "Intertwined ")
		AddFamilyMod(female[0], twined, "Intertwined ")
		AddShape("Intertwined ", "+" + twined + " to your " + RaceName(male[0]) + "and " + RaceName(female[0]) + "bonuses. ")
	Else
		If maleAll
			AddFamilyMod(male[0], favored, "Favored ")
			AddShape("Favored ", "+" + favored + " to your " + RaceName(male[0]) + "bonus. ")
		ElseIf femaleAll
			AddFamilyMod(female[0], favored, "Favored ")
			AddShape("Favored ", "+" + favored + " to your " + RaceName(female[0]) + "bonus. ")
		EndIf
		string other = ""
		i = 1
		While i < 8 && other == ""
			If all[i] != all[0]
				other = all[i]
			EndIf
			i += 1
		EndWhile
		If CountIn(all, all[0]) == 4 && CountIn(all, other) == 4
			AddFamilyMod(all[0], fifty, "50-50 ")
			AddFamilyMod(other, fifty, "50-50 ")
			AddShape("50-50 ", "+" + fifty + " to your " + RaceName(all[0]) + "and " + RaceName(other) + "bonuses. ")
		EndIf
		If CountIn(all, father) == 1 && CountIn(all, mother) == 7
			AddFamilyMod(father, outlier, "Outlier ")
			AddShape("Outlier ", "+" + outlier + " to your " + RaceName(father) + "bonus, from your father. ")
		ElseIf CountIn(all, mother) == 1 && CountIn(all, father) == 7
			AddFamilyMod(mother, outlier, "Outlier ")
			AddShape("Outlier ", "+" + outlier + " to your " + RaceName(mother) + "bonus, from your mother. ")
		EndIf
		bool soup = true
		i = 0
		While i < 8
			If CountIn(all, all[i]) != 1
				soup = false
			EndIf
			i += 1
		EndWhile
		If soup
			i = 0
			While i < 8
				AddFamilyMod(all[i], soupMod, "Genetic Soup ")
				i += 1
			EndWhile
			AddShape("Genetic Soup ", "+" + soupMod + " to all eight race bonuses. ")
		EndIf
	EndIf
	string mine = PlayerTreeRace()
	If mine != father && mine != mother
		If father == mother
			AddFamilyMod(father, 2 * how, "How? ")
			AddShape("How? ", "+" + (2 * how) + " to your " + RaceName(father) + "bonus, +" + how + " from each parent. ")
		Else
			AddFamilyMod(father, how, "How? ")
			AddFamilyMod(mother, how, "How? ")
			AddShape("How? ", "+" + how + " to your " + RaceName(father) + "and " + RaceName(mother) + "bonuses. ")
		EndIf
	EndIf
	If famShape != "" && WAY_Native.ResearchLogOn()
		WAY_Native.Log("Family: " + famShape + "(your race: " + mine + ")")
	EndIf
EndFunction

int Function CountIn(string[] picks, string raceId)
	int c = 0
	int i = 0
	While i < picks.Length
		If picks[i] == raceId
			c += 1
		EndIf
		i += 1
	EndWhile
	return c
EndFunction

Function AddFamilyMod(string raceId, int amount, string modName)
	int i = famRace.Find(raceId)
	If i < 0
		If famCount >= famRace.Length
			return
		EndIf
		i = famCount
		famRace[i] = raceId
		famNote[i] = ""
		famCount += 1
	EndIf
	famBonus[i] = famBonus[i] + amount
	If famNote[i] != ""
		famNote[i] = famNote[i] + ", "
	EndIf
	famNote[i] = famNote[i] + modName + "+" + amount
EndFunction

; modName: e.g. "Pure Blood "; note: what it gives, for the notification when the story is written.
Function AddShape(string modName, string note)
	If famMsgCount < famMsg.Length
		famMsg[famMsgCount] = "Family bonus " + modName + "unlocked: " + note
		famMsgCount += 1
	EndIf
	If famShape != ""
		famShape = famShape + ", "
	EndIf
	famShape = famShape + modName
EndFunction

int Function FamilyBonus(string raceId)
	If !famRace
		return 0
	EndIf
	int i = famRace.Find(raceId)
	If i < 0 || i >= famCount
		return 0
	EndIf
	return famBonus[i]
EndFunction

; " (Pure Blood +8)" for the MCM label, or "".
string Function FamilyNote(string raceId)
	If !famRace
		return ""
	EndIf
	int i = famRace.Find(raceId)
	If i < 0 || i >= famCount
		return ""
	EndIf
	return " (" + famNote[i] + ")"
EndFunction

string Function FamilyShape()
	return famShape
EndFunction

; The summary's "Family:" entry: each race the modifiers add to, e.g. "Nord: +8 (Pure Blood +8)".
string Function FamilyDetails()
	string text = "Your family: " + famShape + "\n"
	int list = JMap.getObj(JMap.getObj(data, "lists"), "races")
	int i = 0
	While i < famCount
		int idx = FindOption(list, famRace[i])
		If idx >= 0
			text = text + "\n" + Shown(JArray.getObj(list, idx), "label", "name") + "+" + famBonus[i] + " (" + famNote[i] + ")"
		EndIf
		i += 1
	EndWhile
	return text
EndFunction

; Your own race as a tree race id ("race_nord"; a vampire counts as the race underneath), or "" for a race from
; another mod (then it's neither parent's race).
string Function PlayerTreeRace()
	Race mine = PlayerRef.GetRace()
	int list = JMap.getObj(JMap.getObj(data, "lists"), "races")
	int count = JArray.count(list)
	Race counted = None
	If WAY_Native.Loaded()
		counted = WAY_Native.PeopleRace(mine) ; 0.37.0: a DLC or mod race a compatibility file counts as one of the ten
	EndIf
	int i = 0
	While i < count
		int opt = JArray.getObj(list, i)
		int races = JMap.getObj(opt, "game_races")
		If JArray.findForm(races, mine) >= 0 || (counted && JArray.findForm(races, counted) >= 0)
			return JMap.getStr(opt, "id")
		EndIf
		i += 1
	EndWhile
	return ""
EndFunction

; Testing page (0.34.0): rewrite the family tree as one shape, built around your own race (P) and other races
; (X, Y, Z...), and apply the story again with the rest of your choices kept. Before the story is written it only
; fills in the tree. shape: 0 Pure Blood, 1 Intertwined, 2 Favored, 3 50-50, 4 Outlier, 5 Genetic Soup, 6 How?
Function TestFamilyShape(int shape)
	If !data && !LoadData()
		return
	EndIf
	string p = PlayerTreeRace()
	If p == ""
		p = "race_nord"
	EndIf
	string[] o = new string[10] ; the other races, in the list's order
	int list = JMap.getObj(JMap.getObj(data, "lists"), "races")
	int no = 0
	int i = 0
	While i < JArray.count(list)
		string id = JMap.getStr(JArray.getObj(list, i), "id")
		If id != p && no < 10
			o[no] = id
			no += 1
		EndIf
		i += 1
	EndWhile
	; male line, then female line, ancestors first (the 4th of each is the parent)
	string[] picks = new string[8]
	If shape == 0
		FillPicks(picks, p, p, p, p, p, p, p, p)
	ElseIf shape == 1
		FillPicks(picks, p, p, p, p, o[0], o[0], o[0], o[0])
	ElseIf shape == 2
		FillPicks(picks, p, p, p, p, o[0], o[1], o[0], p)
	ElseIf shape == 3
		FillPicks(picks, p, o[0], p, o[0], o[0], p, o[0], p)
	ElseIf shape == 4
		FillPicks(picks, p, p, p, p, p, p, p, o[0])
	ElseIf shape == 5
		FillPicks(picks, o[0], o[1], o[2], p, o[3], o[4], o[5], o[6])
	Else
		FillPicks(picks, p, o[1], o[2], o[0], o[1], o[2], p, o[0])
	EndIf
	bool was = Confirmed
	string[] keep = Utility.CreateStringArray(Choices.Length, "")
	i = 0
	While i < Choices.Length
		keep[i] = Choices[i]
		i += 1
	EndWhile
	If was
		ResetStory()
		i = 0
		While i < keep.Length
			Choices[i] = keep[i]
			i += 1
		EndWhile
	EndIf
	int nm = 0
	int nf = 0
	i = 0
	While i < StepCount() && i < Choices.Length
		string side = JMap.getStr(GetStep(i), "side")
		If side == "m" && nm < 4
			Choices[i] = picks[nm]
			nm += 1
		ElseIf side == "f" && nf < 4
			Choices[i] = picks[4 + nf]
			nf += 1
		EndIf
		i += 1
	EndWhile
	If was
		ApplyStory()
	Else
		WorkOutFamily()
	EndIf
	If famMsgCount == 0
		Debug.Notification("Family test: no family bonus. ")
	ElseIf !was
		ShowFamilyNotes() ; when the story is applied again, ApplyStory shows them
	EndIf
EndFunction

Function FillPicks(string[] picks, string m1, string m2, string m3, string m4, string f1, string f2, string f3, string f4)
	picks[0] = m1
	picks[1] = m2
	picks[2] = m3
	picks[3] = m4
	picks[4] = f1
	picks[5] = f2
	picks[6] = f3
	picks[7] = f4
EndFunction

; ============================================================ applying the story
Function ApplyStory()
	WorkOutFamily() ; Stage 7: before the race totals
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
	ShowFamilyNotes() ; Stage 7: Pure Blood, Favored and the rest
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
				appliedLabel[appliedCount - 1] = s.GetName() + " +" + (total as int) + JMap.getStr(eff, "unit") + FamilyNote(Choices[stepIdx]) + " "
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
	int total = base + FamilyBonus(raceId) ; Stage 7: the family's unique modifiers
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
