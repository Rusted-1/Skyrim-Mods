Scriptname WAY_PowerEffect extends ActiveMagicEffect
{Who Are You? - the effect of the bloodline powers: asks WAY_PlayerAlias to place the summons.
Power 1 = Spider Call (Spider Daedra), 2 = Raise Bones (Lich).}

WAY_PlayerAlias Property Story Auto
int Property Power Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akCaster == Story.PlayerRef
		Story.UsePower(Power)
	EndIf
EndEvent
