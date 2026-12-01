Scriptname WAY_Journal extends ObjectReference
{Who Are You? - the "Who Are You?" journal. Reading it closes the book and opens the creator.
Attach to book WAY_JournalBook.}

WAY_Creator Property Creator Auto

Event OnRead()
	; Closing all menus (book + inventory) so the creator's list menu can open.
	Game.DisablePlayerControls(false, false, false, false, false, true, false, false, 0)
	Game.EnablePlayerControls(false, false, false, false, false, true, false, false, 0)
	Utility.Wait(0.2)
	Creator.OpenCreator()
EndEvent
