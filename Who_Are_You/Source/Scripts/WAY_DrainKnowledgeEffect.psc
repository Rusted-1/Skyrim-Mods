Scriptname WAY_DrainKnowledgeEffect extends ActiveMagicEffect
{Who Are You? - Hermaeus Mora's Drain Knowledge. The beam's damage is the spell itself; this adds the
knowledge: every Every seconds the player's beam stays on a living target (not undead, not a Dwemer
machine), a random skill gets XpPercent % of a level (WAY_PlayerAlias.DrainKnowledgeTick).}

WAY_PlayerAlias Property Story Auto
Actor Property PlayerRef Auto
Keyword Property ActorTypeUndead Auto
Keyword Property ActorTypeDwarven Auto
float Property Every = 5.0 Auto
float Property XpPercent = 5.0 Auto

Actor target

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akCaster == PlayerRef && akTarget && akTarget != PlayerRef && !akTarget.IsDead() \
			&& !akTarget.HasKeyword(ActorTypeUndead) && !akTarget.HasKeyword(ActorTypeDwarven)
		target = akTarget
		RegisterForSingleUpdate(Every)
	EndIf
EndEvent

Event OnUpdate()
	If target && !target.IsDead()
		Story.DrainKnowledgeTick(XpPercent)
		RegisterForSingleUpdate(Every)
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	target = None
	UnregisterForUpdate()
EndEvent
