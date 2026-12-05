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
{The option details pop-up: text from the TextSlot aliases, buttons "Choose this" (0) / "Back" (1).}
MiscObject Property WAY_TextCarrier Auto
{Hidden item; renamed copies of it carry the pop-up's text.}
Message Property WAY_ConfirmMsg Auto
{Yes (0) / No (1) pop-up; the question comes from the TextSlot0 (WAY_Title) alias.}
ReferenceAlias Property TextSlot0 Auto
{WAY_Title}
ReferenceAlias Property TextSlot1 Auto
ReferenceAlias Property TextSlot2 Auto
ReferenceAlias Property TextSlot3 Auto
ReferenceAlias Property TextSlot4 Auto

string Property OPTIONS_PATH = "Data/SKSE/Plugins/WhoAreYou/options.json" AutoReadOnly
string Property AP_PLUGIN = "AlternatePerspective.esp" AutoReadOnly
string Property AP_PATCH = "WhoAreYou - Alternate Perspective.esp" AutoReadOnly
int Property AP_START_CELL = 0x2C1D00 AutoReadOnly

; ============================================================ saved state
string[] Property Choices Auto Hidden ; one option id per step, "" = not chosen yet
bool Property Confirmed = false Auto Hidden
bool Property JournalGiven = false Auto Hidden

bool busy = false
int data = 0 ; JContainers handle for options.json
ObjectReference[] textCarriers ; hidden, disabled references held by the TextSlot aliases

; Undo log of what ApplyStory() did, so ResetStory() can take it back while testing.
Form[] appliedForms
string[] appliedAV
float[] appliedAVValue
string[] appliedLabel ; display label for stat bonuses, e.g. "+5 Stamina "
int appliedCount = 0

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

; The bonuses ApplyStory actually gave the character (MCM "Active bonuses").
int Function AppliedCount()
	return appliedCount
EndFunction

string Function AppliedLabel(int i)
	If i < 0 || i >= appliedCount
		return ""
	EndIf
	If appliedForms[i]
		return appliedForms[i].GetName()
	EndIf
	If appliedLabel[i] != ""
		return appliedLabel[i]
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

; Shows an option's full text in a standard Skyrim pop-up with two buttons, "Choose this" and
; "Back" (mouse and controller). Returns true if the player chooses it.
; The text comes PRE-SPLIT from options.json ("chunks"). Never split text into words in Papyrus:
; the VM keeps one case-insensitive copy of every string, so single words pick up other scripts'
; capitals ("body" -> "BODY").
bool Function ShowDetails(int opt)
	If WAY_DetailsMsg && FillTextSlots(opt)
		return WAY_DetailsMsg.Show() == 0
	EndIf
	; Fallback if the text slots can't be filled: plain message box with the text, then a
	; two-entry menu holding only the two buttons.
	Debug.MessageBox(Shown(opt, "label", "name") + "\n\n" + JMap.getStr(opt, "desc"))
	WaitForMessageBox()
	UIListMenu menu = NewMenu()
	AddEntry(menu, ">> Choose this", ACT_CONFIRM)
	AddEntry(menu, "<< Back", ACT_BACK)
	return RunMenu(menu) == ACT_CONFIRM
EndFunction

; Puts the option's title and text pieces into the pop-up's text slots. False = use the fallback.
bool Function FillTextSlots(int opt)
	If !SetSlotText(0, Shown(opt, "label", "name"))
		return false
	EndIf
	int chunks = JMap.getObj(opt, "chunks")
	int count = JArray.count(chunks)
	int i = 1
	While i < 5
		string text = " "
		If i - 1 < count
			text = JArray.getStr(chunks, i - 1)
		EndIf
		If !SetSlotText(i, text)
			return false
		EndIf
		i += 1
	EndWhile
	return true
EndFunction

; Text slot `slot` (0 = WAY_Title, 1-4 = WAY_Text1-4) shows `text`: the hidden carrier reference
; held by that alias is renamed to it. Returns false if anything is missing or the rename didn't take.
bool Function SetSlotText(int slot, string text)
	If !WAY_TextCarrier
		return false
	EndIf
	ReferenceAlias slotAlias = TextSlot0
	If slot == 1
		slotAlias = TextSlot1
	ElseIf slot == 2
		slotAlias = TextSlot2
	ElseIf slot == 3
		slotAlias = TextSlot3
	ElseIf slot == 4
		slotAlias = TextSlot4
	EndIf
	If !slotAlias
		return false
	EndIf
	If !textCarriers
		textCarriers = new ObjectReference[5]
	EndIf
	If !textCarriers[slot]
		textCarriers[slot] = PlayerRef.PlaceAtMe(WAY_TextCarrier, 1, true, true) ; persistent, disabled
		If !textCarriers[slot]
			return false
		EndIf
	EndIf
	If slotAlias.GetReference() != textCarriers[slot]
		slotAlias.ForceRefTo(textCarriers[slot])
	EndIf
	textCarriers[slot].SetDisplayName(text, true)
	return text == " " || textCarriers[slot].GetDisplayName() == text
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
			If AskYesNo("Write your past? It can't be changed afterwards.")
				ApplyStory()
				return GO_NEXT
			EndIf
		ElseIf act == ACT_RANDOM_ALL
			RandomizeEverything()
		ElseIf act == ACT_START_OVER
			If AskYesNo("Clear every choice and start over?")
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

; A Skyrim pop-up with the question and only two buttons, Yes and No.
bool Function AskYesNo(string question)
	If WAY_ConfirmMsg && SetSlotText(0, question)
		return WAY_ConfirmMsg.Show() == 0
	EndIf
	; Fallback: the question as a notification, then a menu holding only Yes and No.
	Debug.Notification(question)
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
				ApplyEffect(JArray.getObj(effects, k))
				k += 1
			EndWhile
		EndIf
		i += 1
	EndWhile
	Confirmed = true
	WAY_StoryWritten.SetValue(1)
	PlayerRef.RemoveItem(WAY_JournalBook, PlayerRef.GetItemCount(WAY_JournalBook), true)
	Debug.Notification("Your past has been written.")
EndFunction

Function ApplyEffect(int eff)
	string kind = JMap.getStr(eff, "type")
	If kind == "spell"
		Spell s = JMap.getForm(eff, "form") as Spell
		If !s
			WarnMissing(eff)
		ElseIf !PlayerRef.HasSpell(s)
			PlayerRef.AddSpell(s, false)
			LogForm(s)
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
	EndIf
	; other effect types arrive in later stages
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
	ClearChoices()
	Confirmed = false
	WAY_StoryWritten.SetValue(0)
	JournalGiven = false
	GiveJournal()
EndFunction
