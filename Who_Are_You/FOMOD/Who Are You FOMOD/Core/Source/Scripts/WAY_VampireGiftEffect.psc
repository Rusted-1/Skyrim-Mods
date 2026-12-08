Scriptname WAY_VampireGiftEffect extends ActiveMagicEffect
{0.24.1: A vampire friend B Mastery. On a vampire who gave up the fight (WAY_ChainAuras.VampireTurn): they stop
fighting, wait until the player's fight is over, walk up to the player, give a gift and leave (fade away).
No lines (Rusted-1, 2026-12-08). The gift lists are looked up by their permanent IDs in Skyrim.esm.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = Game.GetPlayer()
	If !akTarget || akTarget.IsDead()
		return
	EndIf
	; out of every faction (so nobody, the player's followers included, sees an enemy) and unaggressive
	akTarget.StopCombat()
	akTarget.RemoveFromAllFactions()
	akTarget.SetActorValue("Aggression", 0.0)
	akTarget.StopCombatAlarm()
	akTarget.EvaluatePackage()
	Debug.Notification(akTarget.GetDisplayName() + " lowers their guard and stops fighting.")
	WAY_Native.Log("A vampire friend: " + akTarget.GetDisplayName() + " gave up the fight")
	int waited = 0
	While player.IsInCombat() && waited < 180 && !akTarget.IsDead()
		Utility.Wait(1.0)
		waited += 1
	EndWhile
	If akTarget.IsDead()
		return
	EndIf
	akTarget.StopCombat()
	akTarget.PathToReference(player, 0.6)
	If akTarget.IsDead()
		return
	EndIf
	If akTarget.GetDistance(player) < 500.0
		Form gift = Game.GetFormFromFile(0x068525, "Skyrim.esm") ; LItemGems
		If Utility.RandomInt(1, 100) <= 50
			gift = Game.GetFormFromFile(0x101072, "Skyrim.esm")   ; LItemEnchJewelryAll
		EndIf
		player.AddItem(gift, 1)
		Debug.Notification(akTarget.GetDisplayName() + " gives you a gift and slips away.")
		WAY_Native.Log("A vampire friend: " + akTarget.GetDisplayName() + " gave a gift")
	Else
		WAY_Native.Log("A vampire friend: " + akTarget.GetDisplayName() + " couldn't reach you")
	EndIf
	Utility.Wait(2.0)
	akTarget.Disable(true)
	akTarget.Delete()
EndEvent
