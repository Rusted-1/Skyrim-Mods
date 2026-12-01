Scriptname WAY_Pedestal extends ObjectReference
{Who Are You? - the pedestal in Alternate Perspective's start room. Activating it opens the creator.
Attach to activator WAY_PedestalActivator.}

WAY_Creator Property Creator Auto
Actor Property PlayerRef Auto

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == PlayerRef
		Creator.OpenCreator()
	EndIf
EndEvent
