Scriptname WAY_AuraStompEffect extends ActiveMagicEffect
{Who Are You? - Conquered: Spiders (Stage 5 build 5a, 0.26.0): a hostile small frostbite spider the player's
1.5 m cloak reaches is stepped on and dies at once (the player's kill, so it counts like any other).
The effect's conditions pick hostile small frostbite spiders only.}

Actor Property PlayerRef Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget && !akTarget.IsDead() && !akTarget.IsEssential()
		akTarget.Kill(PlayerRef)
		If WAY_Native.ResearchLogOn()
			WAY_Native.Log("Conquered spiders: stepped on " + akTarget.GetDisplayName())
		EndIf
	EndIf
EndEvent
