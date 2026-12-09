Scriptname SKI_ConfigBase extends Quest
{COMPILE-ONLY STUB. SkyUI ships SKI_ConfigBase compiled only (inside SkyUI_SE.bsa).
Signatures copied from the real SKI_ConfigBase.pex; the game always uses SkyUI's real script.
Never ship this file or its .pex.}

string Property ModName Auto
string[] Property Pages Auto

int Property TOP_TO_BOTTOM
	int Function Get()
		return 1
	EndFunction
EndProperty

int Property LEFT_TO_RIGHT
	int Function Get()
		return 2
	EndFunction
EndProperty

Event OnConfigInit()
EndEvent
Event OnPageReset(string a_page)
EndEvent
Event OnConfigOpen()
EndEvent
Event OnConfigClose()
EndEvent
Event OnSelectST()
EndEvent
Event OnOptionSelect(int a_option)
EndEvent
Event OnOptionHighlight(int a_option)
EndEvent
Event OnHighlightST()
EndEvent

Function SetCursorFillMode(int a_fillMode)
EndFunction
int Function AddHeaderOption(string a_text, int a_flags)
	return 0
EndFunction
int Function AddTextOption(string a_text, string a_value, int a_flags)
	return 0
EndFunction
int Function AddToggleOption(string a_text, bool a_checked, int a_flags)
	return 0
EndFunction
int Function AddEmptyOption()
	return 0
EndFunction
Function AddTextOptionST(string a_stateName, string a_text, string a_value, int a_flags)
EndFunction
bool Function ShowMessage(string a_message, bool a_withCancel, string a_acceptLabel, string a_cancelLabel)
	return false
EndFunction
Function ForcePageReset()
EndFunction
Function SetInfoText(string a_text)
EndFunction
; 0.33.0: key map options (names checked against the real SKI_ConfigBase.pex in SkyUI_SE.bsa)
Event OnOptionKeyMapChange(int a_option, int a_keyCode, string a_conflictControl, string a_conflictName)
EndEvent
int Function AddKeyMapOption(string a_text, int a_keyCode, int a_flags = 0)
	return 0
EndFunction
Function SetKeyMapOptionValue(int a_option, int a_keyCode, bool a_noUpdate = false)
EndFunction
