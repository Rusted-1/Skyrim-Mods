Scriptname WAY_WatchEffect extends ActiveMagicEffect
{Who Are You? - the hidden effect the watcher cloak (WAY_AbWatcher) puts on everyone near the
player. It tells WAY_PlayerAlias what the player hits people with and whom the player kills
(Azura, Boethiah, Molag Bal, the fears), who starts fighting (fears "while fighting them"), and puts animals the player attacked - and the player's own animal
companions - into WAY_ProvokedFaction, which Kynareth's calm leaves alone.}

Actor Property PlayerRef Auto
WAY_PlayerAlias Property Story Auto
Faction Property WAY_ProvokedFaction Auto
Keyword Property ActorTypeAnimal Auto

Actor target
Actor lastHitter ; 0.27.1: who hit this one last (the player, a summon, anyone)
; 0.32.0 (Vaermina's pact): seen asleep, never fought, and hostile to the player before anything happened
bool seenAsleep = false
bool fought = false
bool hostileAtStart = false

Event OnEffectStart(Actor akTarget, Actor akCaster)
	target = akTarget
	hostileAtStart = target.IsHostileToActor(PlayerRef)
	fought = target.IsInCombat()
	seenAsleep = target.GetSleepState() == 3
	Story.NoteBeast(target) ; 0.28.0: Conquered wolves, bears and werewolves make the wild ones friendly
	If target.IsPlayerTeammate() && target.HasKeyword(ActorTypeAnimal)
		Provoke() ; a companion dog must keep fighting for the player
	EndIf
	If target.IsInCombat()
		Story.NoteFoe(target) ; already fighting when the player came near
	EndIf
	Story.NoteSummon(target) ; a conquered fear may make the player's summons stronger
EndEvent

; 0.32.0: going to bed (sleep starts a moment after sitting down) and getting up again
Event OnSit(ObjectReference akFurniture)
	Utility.Wait(5.0)
	If target && target.GetSleepState() == 3
		seenAsleep = true
	EndIf
EndEvent

Event OnGetUp(ObjectReference akFurniture)
	seenAsleep = false
EndEvent

Event OnCombatStateChanged(Actor akTarget, int aeCombatState)
	If aeCombatState != 0
		fought = true
	EndIf
	If aeCombatState == 1 && target
		Story.NoteFoe(target) ; the alias keeps only enemies a fear cares about
	EndIf
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked)
	If akAggressor as Actor
		lastHitter = akAggressor as Actor
	EndIf
	If target && akAggressor && akAggressor != PlayerRef && target.IsPlayerTeammate()
		Story.Chains().AllyHit(target, akAggressor as Actor) ; Bending the world Mastery's thorns (0.14.0)
	EndIf
	If akAggressor != PlayerRef || !target
		return
	EndIf
	If Story.IsConquerSpell(akSource)
		return ; 0.26.0: the mod's own Burning Sun, sun blast and fleeing: no reactions to them
	EndIf
	If akSource as Weapon || akSource as Spell || akSource as Scroll
		Story.NoteHit(target, akSource)
		Story.ConquerHit(target) ; Stage 5a: Burning Sun on vampires, the Forsworn fleeing
	EndIf
	Story.Chains().PlayerHit(target, akSource, abPowerAttack) ; the Good chains' perks (0.13.0)
	If target.HasKeyword(ActorTypeAnimal)
		Provoke()
	EndIf
EndEvent

Event OnDying(Actor akKiller)
	If akKiller == PlayerRef && target
		Story.OnPlayerKill(target)
	EndIf
	; Stage 5b (0.27.0): your summons' kills (Conquered daedra, undead). 0.27.1: the game may name the player as the
	; killer when a summon struck last, so the last one to hit counts too (SummonKill checks it's your summon).
	Actor by = akKiller
	If (!by || by == PlayerRef) && lastHitter && lastHitter != PlayerRef
		by = lastHitter
	EndIf
	If target && Story.ConquerLogOn()
		Story.ConquerLog("death: " + target.GetDisplayName() + ", killer " + NameOf(akKiller) + ", last hit by " + NameOf(lastHitter))
	EndIf
	If by && by != PlayerRef && target
		Story.SummonKill(target, by)
	EndIf
	If target
		Story.BanditBodyDied(target) ; the bandit fear's loot cut, whoever killed them
		If akKiller == PlayerRef
			Story.VaerminaKill(target, target.GetSleepState() == 3 || (seenAsleep && !fought), hostileAtStart) ; 0.32.0
		EndIf
		Story.SpiderVenom(target) ; 0.29.0: Conquered spiders' bottles of Frostbite Venom (waits a second: last)
	EndIf
EndEvent

string Function NameOf(Actor a)
	If !a
		return "none"
	ElseIf a == PlayerRef
		return "you"
	EndIf
	return a.GetDisplayName()
EndFunction

Function Provoke()
	If !target.IsInFaction(WAY_ProvokedFaction)
		target.AddToFaction(WAY_ProvokedFaction)
	EndIf
EndFunction
