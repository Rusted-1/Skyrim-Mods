Scriptname WAY_PlayerAlias extends ReferenceAlias
{Who Are You? - the player alias on WAY_CreatorQuest.
- On every save load it asks the creator to re-apply the family-tree numbers: SKSE's
  SetNthEffectMagnitude only changes a spell until the game closes.
- On every location change it lets the creator mark the targets of running bounty quests
  (Jyggalag's perk).}

Event OnPlayerLoadGame()
	(GetOwningQuest() as WAY_Creator).OnGameLoaded()
EndEvent

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	(GetOwningQuest() as WAY_Creator).MarkBountyTargets()
EndEvent
