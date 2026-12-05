Scriptname WAY_PlayerAlias extends ReferenceAlias
{Who Are You? - the player alias on WAY_CreatorQuest. On every save load it asks the creator to
re-apply the family-tree numbers: SKSE's SetNthEffectMagnitude only changes a spell until the game
closes, so the "Heritage" abilities must get their numbers again each time.}

Event OnPlayerLoadGame()
	(GetOwningQuest() as WAY_Creator).OnGameLoaded()
EndEvent
