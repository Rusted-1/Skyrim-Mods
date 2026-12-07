Scriptname WAY_SecondHeartEffect extends ActiveMagicEffect
{Who Are You? - Stage 4 build 4b (0.18.0): the Shooting star's Second Heart. While this effect lasts
(5 seconds) the player is a ghost: attacks and projectiles pass through. Ending the effect, even after
a save and load, makes them solid again.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	akTarget.SetGhost(true)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	akTarget.SetGhost(false)
EndEvent
