Scriptname WAY_AuraTurnEffect extends ActiveMagicEffect
{Who Are You? - Rage against the dead's Mastery aura (Stage 4 step 3b build 2a): a hostile undead that
comes within 3 m of the player has a Chance % to be turned (vanilla Turn Undead: it flees for 30 s).
One roll each time it comes that close. The effect's conditions pick hostile undead only.}

Actor Property PlayerRef Auto
Spell Property TurnSpell Auto
{WAY_SpChainTurn: vanilla Turn Undead (any level) delivered to a Target Actor.}
int Property Chance = 5 Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget && !akTarget.IsDead() && Utility.RandomInt(1, 100) <= Chance
		TurnSpell.Cast(PlayerRef, akTarget)
	EndIf
EndEvent
