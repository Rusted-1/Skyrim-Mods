Scriptname WAY_MCM extends SKI_ConfigBase
{Who Are You? - Mod Configuration Menu: shows the player's story, plus testing tools.
Attach to quest WAY_MCMQuest.}

WAY_Creator Property Creator Auto

bool openCreatorOnClose = false

Event OnConfigInit()
	ModName = "Who Are You?"
	Pages = new string[1]
	Pages[0] = "Your Story"
EndEvent

; Two-column layout: question in the left column, answer in the right column of the same row.
; (One option per row with the answer as its value made long questions and answers overlap.)
Event OnPageReset(string a_page)
	SetCursorFillMode(LEFT_TO_RIGHT)
	If !Creator.LoadData()
		AddHeaderOption("options.json could not be read", 0)
		return
	EndIf
	If Creator.Confirmed
		AddHeaderOption("Your story", 0)
	Else
		AddHeaderOption("Your story (not written yet)", 0)
	EndIf
	AddEmptyOption()
	int n = Creator.StepCount()
	int i = 0
	While i < n
		string choice = Creator.ChoiceName(i)
		If choice == ""
			choice = "-"
		EndIf
		AddTextOption(Creator.StepTitle(i), "", 0)
		AddTextOption(choice, "", 0)
		i += 1
	EndWhile
	AddEmptyOption()
	AddEmptyOption()
	AddHeaderOption("Testing", 0)
	AddEmptyOption()
	If Creator.Confirmed
		AddTextOptionST("ResetStory", "Reset my story", "", 0)
	Else
		AddTextOptionST("OpenCreator", "Open the creator", "", 0)
	EndIf
EndEvent

State ResetStory
	Event OnSelectST()
		If ShowMessage("Remove every bonus from your story and start the creator over?", true, "$Accept", "$Cancel")
			Creator.ResetStory()
			ForcePageReset()
		EndIf
	EndEvent
	Event OnHighlightST()
		SetInfoText("Testing only: removes the bonuses your story gave and returns the journal.")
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
EndEvent

Event OnUpdate()
	Creator.OpenCreator()
EndEvent
