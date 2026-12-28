Scriptname WAY_Balance Hidden
{Who Are You? - the balance numbers (Tools/balance.json). Written by Tools/build_plugins.py: do not edit,
change Tools/balance.json (Docs/Balance_Editor.html) and build again.}

; ---- WAY_PlayerAlias: given again on every game load (WAY_PlayerAlias.LoadBalance)
int[] Function FearOvercomeAt() global
	int[] a = new int[13]
	a[0] = 50
	a[1] = 30
	a[2] = 10
	a[3] = 40
	a[4] = 20
	a[5] = 15
	a[6] = 10
	a[7] = 10
	a[8] = 5
	a[9] = 20
	a[10] = 50
	a[11] = 30
	a[12] = 15
	return a
EndFunction

int[] Function FearConquerAt() global
	int[] a = new int[13]
	a[0] = 100
	a[1] = 90
	a[2] = 30
	a[3] = 80
	a[4] = 60
	a[5] = 35
	a[6] = 35
	a[7] = 30
	a[8] = 20
	a[9] = 55
	a[10] = 100
	a[11] = 80
	a[12] = 30
	return a
EndFunction

int[] Function SummonBoostHealthPct() global
	int[] a = new int[9]
	a[0] = 0
	a[1] = 0
	a[2] = 0
	a[3] = 0
	a[4] = 30
	a[5] = 25
	a[6] = 40
	a[7] = 0
	a[8] = 0
	return a
EndFunction

int[] Function SummonBoostStaminaPct() global
	int[] a = new int[9]
	a[0] = 0
	a[1] = 0
	a[2] = 0
	a[3] = 0
	a[4] = 0
	a[5] = 25
	a[6] = 0
	a[7] = 0
	a[8] = 0
	return a
EndFunction

int Function ConquerBanditBonus() global
	return 50
EndFunction

int Function FusChance() global
	return 10
EndFunction

int Function ForgeDaggerChance() global
	return 25
EndFunction

int Function ForgeFireChance() global
	return 10
EndFunction

int Function MagicFireChance() global
	return 10
EndFunction

float Function HarvestLoss() global
	return 25.0
EndFunction

int Function AlchemyMishapChance() global
	return 10
EndFunction

int[] Function InjuryScriptValue() global
	int[] a = new int[15]
	a[0] = 0
	a[1] = 0
	a[2] = 0
	a[3] = 0
	a[4] = 0
	a[5] = 0
	a[6] = 0
	a[7] = 0
	a[8] = 0
	a[9] = -15
	a[10] = 0
	a[11] = 0
	a[12] = -25
	a[13] = 0
	a[14] = 0
	return a
EndFunction

; ---- WAY_GoodChains: given again on every game load (WAY_GoodChains.LoadBalance)
int[] Function ChainGoal() global
	int[] a = new int[24]
	a[0] = 20
	a[1] = 15
	a[2] = 20000
	a[3] = 100
	a[4] = 100
	a[5] = 100
	a[6] = 100
	a[7] = 100
	a[8] = 100
	a[9] = 100
	a[10] = 300
	a[11] = 100
	a[12] = 100
	a[13] = 100
	a[14] = 100
	a[15] = 30
	a[16] = 50
	a[17] = 300
	a[18] = 100
	a[19] = 50
	a[20] = 50
	a[21] = 100
	a[22] = 100
	a[23] = 100
	return a
EndFunction

int[] Function ChainGoalA() global
	int[] a = new int[24]
	a[0] = 0
	a[1] = 0
	a[2] = 0
	a[3] = 0
	a[4] = 250
	a[5] = 250
	a[6] = 220
	a[7] = 250
	a[8] = 250
	a[9] = 200
	a[10] = 500
	a[11] = 200
	a[12] = 200
	a[13] = 250
	a[14] = 200
	a[15] = 50
	a[16] = 100
	a[17] = 500
	a[18] = 250
	a[19] = 100
	a[20] = 100
	a[21] = 200
	a[22] = 200
	a[23] = 200
	return a
EndFunction

int[] Function ChainGoalB() global
	int[] a = new int[24]
	a[0] = 0
	a[1] = 0
	a[2] = 0
	a[3] = 0
	a[4] = 250
	a[5] = 250
	a[6] = 220
	a[7] = 250
	a[8] = 250
	a[9] = 200
	a[10] = 500
	a[11] = 200
	a[12] = 200
	a[13] = 250
	a[14] = 200
	a[15] = 50
	a[16] = 100
	a[17] = 500
	a[18] = 250
	a[19] = 100
	a[20] = 100
	a[21] = 200
	a[22] = 200
	a[23] = 200
	return a
EndFunction

string[] Function ChainTextA() global
	string[] a = new string[24]
	a[0] = ""
	a[1] = ""
	a[2] = ""
	a[3] = ""
	a[4] = "You have learned that preserving your undead can lead to the best outcomes, build them up, make them better. Make them more. Summoned and raised undead last 1.5 times as long, have 30% more health and armor, and deal 10% more damage. You also gain +20 Magic."
	a[5] = "You have figured out that shooting someone a lot usually works at killing them quickly. You shoot bows 25% faster, deal 10% more damage, when you shoot you fire two arrows at once, but it only costs one to fire."
	a[6] = "Your potions are prized above others. All brewed potions are 20% more powerful, and drinking one also restores 5 stamina, health, and magic to you."
	a[7] = "Two-handed weapons are the stuff. The big swings never cease to make you smile. Deal 30% more damage with two-handed weapons, 15% chance to paralyze an enemy for 10 seconds when you hit them. You also have a 5% chance to send them flying when you hit them."
	a[8] = "You find that shock spells can do funny things to the human body. Hitting an enemy with a shock spell can paralyze them for 5 seconds. 10% chance of this happening."
	a[9] = "Making the most amount of potions and preserving materials is a solid strategy. Potions are 50% stronger, and you now brew 3x more."
	a[10] = "That rock inside you has started to get warm. Spells cost 15% less to cast, and gain +10 magic."
	a[11] = "Your punches hit far faster than they used to, unarmed attacks swing 15% faster and unarmed power attacks cost 5% less stamina."
	a[12] = "The undead make for great practice. Deal 10% more damage to them, and attack 5% faster while a hostile one is within 5 meters of you."
	a[13] = "You find that annoying your enemies with frost spells is really funny. Frost spells now make the enemy move 15% slower for 10 seconds."
	a[14] = "You figured out a way to make your gear lighter and save materials. Armor you wear weighs half of what it usually does, and when you make something at a forge, each kind of material has a 25% chance to come back."
	a[15] = "Your Thu'ums recharge 25% faster, and every Word of Power you learn from a wall gives you 25% of a Speech level instead of 5%. Your Thu'ums also deal 5% more damage."
	a[16] = "You've figured out vamps ain't so tough. You deal 15% more damage to them and harvest 2X the amount of vampire dust."
	a[17] = "You gain +50 carry weight and can now run and fast travel when over-encumbered, running that way is 30% slower than usual."
	a[18] = "You find that the faster something is on fire the faster it goes away. Fire spells cast 10% faster and when dual wielding fire spells you move 10% faster and they cost 10% less when dual wielding."
	a[19] = "Getting in and getting out fast you find is the best way to get something done. Move 25% faster when sneaking and are an additional 5% harder to detect."
	a[20] = "Lock-picking is an art, a way to express yourself. Locks are 20% easier to pick, and you are 50% harder to detect when lock-picking."
	a[21] = "Making someone believe something for longer is the best way to go about things. Illusion spells last for 25% longer, and cast 5% faster."
	a[22] = "Drawing out the spells and making them last is your preference. Alteration spells last for 25% longer and cost 10% less, Magelight lasts an additional 20% longer."
	a[23] = "Your control and understanding of the daedra has made you and whatever you summon a force to be respected. Daedra summons have 25% more health and stamina, and deal 15% more damage."
	return a
EndFunction

string[] Function ChainTextB() global
	string[] a = new string[24]
	a[0] = ""
	a[1] = ""
	a[2] = ""
	a[3] = ""
	a[4] = "You have learned that throwing as many bodies at a problem is a great solution. You gain +2 to your summon limit, and raising a corpse with a novice or apprentice spell also raises two weak skeletons for 30 seconds. In combat, your magic regenerates 10% faster for each of your undead, and every 10 seconds there is a 10% chance a skeleton rises to help you for 30 seconds."
	a[5] = "Each shot is like a ballista shot, nailing the target exactly where you want it. Your arrows ignore 15% of the target's armor, and your bows deal 5% more damage."
	a[6] = "What better way to stop a target than by making them sicker than Peryite? Poisons deal 30% more damage, last for 15% longer. Enemies that die to your poisons vomit poison upon death, affecting all other enemies in a 5 meter radius with that poison."
	a[7] = "One-handed weapons are easier to swing and handle. Deal 25% more damage with one-handed weapons, when using a shield gain 15% more armor, when dual wielding deal an additional 15% more damage, if you have a spell in one hand, that spell charges 15% faster and you swing 10% faster."
	a[8] = "Your ability to maximize the output of your spells is shocking. Shock spells cost 10% less, cast 5% faster, when dual wielding the cost is reduced by an additional 10%."
	a[9] = "Your ability to find more ingredients never ceases to amaze. Every plant you harvest gives 2X the ingredients, with a 10% chance of 3X, and containers and bodies hold 50% more ingredients."
	a[10] = "The rock inside of you feels heavy. Damage spells deal 15% more damage, and all spells last 15% longer."
	a[11] = "Hit them hard. Unarmed attacks deal 15% more damage and swing 5% faster."
	a[12] = "The undead are wary of your presence. While a hostile one is within 5 meters of you, it moves and attacks 5% slower and you take 10% less damage of every kind."
	a[13] = "You like the snow a lot more now. When entering combat a friendly frost atronach spawns next to you and helps you for 30 seconds. Frost spells cost 15% less to cast."
	a[14] = "Your blades and armor are valued above most others. Any weapon or armor you make at a forge comes out Epic, and your improvements are 10% stronger."
	a[15] = "Your Thu'ums deal 25% more damage and throw all targets off their feet for 5 seconds. They also recharge 5% faster."
	a[16] = "Your good looks put vampires to shame, you take 10% less damage from them, and hostile vampires within 30 meters move 5% slower."
	a[17] = "All items under 10 pounds now weigh only 1 pound in your pack. You can fast travel when over-encumbered."
	a[18] = "You like setting things on fire. Fire spells cost 15% less, and in combat you heal 5 health every 2 seconds for each enemy within 20 meters that is on fire."
	a[19] = "Slow and steady wins the race. You move 5% faster when sneaking, and are 20% harder to detect."
	a[20] = "Open damn you. When a lockpick breaks, there is a 5% chance the lock opens anyway."
	a[21] = "A quick and thoughtful distraction usually wins the day. Illusion spells cost 20% less to cast, and those that work on an area cover a 10% bigger area."
	a[22] = "Engagements are shockingly short in practice, so having more powerful spells is far more helpful. Alteration spells are 20% stronger, and while an Alteration armor spell (Oakflesh and the like) is on you, any enemy that hits you takes 15 points of damage."
	a[23] = "Chaos and unpredictability rule the battle. Unlock the spell Minor Oblivion Gate, with a max of one gate open at a time. Summoning daedra also costs 15% less, and those spells cast 10% faster."
	return a
EndFunction

int[] Function ChainScriptValue() global
	int[] a = new int[51]
	a[0] = 1
	a[1] = 1
	a[2] = 25
	a[3] = 1
	a[4] = 30
	a[5] = 3
	a[6] = 1
	a[7] = 1
	a[8] = 10
	a[9] = 15
	a[10] = 5
	a[11] = 20
	a[12] = 1
	a[13] = 50
	a[14] = 50
	a[15] = 10
	a[16] = 40
	a[17] = 30
	a[18] = 10
	a[19] = 15
	a[20] = 15
	a[21] = 30
	a[22] = 5
	a[23] = 5
	a[24] = 10
	a[25] = 5
	a[26] = 15
	a[27] = 20
	a[28] = 1
	a[29] = 1
	a[30] = 1
	a[31] = 1
	a[32] = 1
	a[33] = 2
	a[34] = 10
	a[35] = 1
	a[36] = 1
	a[37] = 1
	a[38] = 1
	a[39] = 10
	a[40] = 30
	a[41] = 35
	a[42] = 10
	a[43] = 1
	a[44] = 5
	a[45] = 1
	a[46] = 1
	a[47] = 80
	a[48] = 1
	a[49] = 1
	a[50] = 10
	return a
EndFunction

int Function HitBanisherFinish() global
	return 25
EndFunction

int Function HitShockStunA() global
	return 10
EndFunction

int Function HitShockStunAM() global
	return 20
EndFunction

int Function HitShockBlast() global
	return 15
EndFunction

int Function HitShockKill() global
	return 2
EndFunction

int Function HitShockRise() global
	return 5
EndFunction

int Function HitFlyChance() global
	return 5
EndFunction

int Function HitPrankStun() global
	return 15
EndFunction

int Function HitFrostExplode() global
	return 20
EndFunction

int Function HitShockTouchStun() global
	return 5
EndFunction

; ---- WAY_ChainAuras: given again on every game load (WAY_ChainAuras.LoadBalance)
int Function AuraHeartPct() global
	return 10
EndFunction

int Function AuraMagelightPct() global
	return 5
EndFunction

int Function AuraBreathPct() global
	return 10
EndFunction

int Function AuraLockBreakOpenPct() global
	return 5
EndFunction

int Function AuraVampirePersuadePct() global
	return 10
EndFunction

int Function AuraFoxyHelp() global
	return 10
EndFunction

int Function AuraComebackPct() global
	return 25
EndFunction

int Function AuraSoulChance() global
	return 50
EndFunction

int Function AuraSkeletonChance() global
	return 10
EndFunction

int Function AuraWordXpPct() global
	return 25
EndFunction

; ---- WAY_Army: given again on every game load (WAY_Army.LoadBalance)
int Function SwarmRisePct() global
	return 30
EndFunction

int Function SwarmAuraPct() global
	return 10
EndFunction

; ---- the balance numbers the scripts use directly (owner__number)
int Function bad_the_bandit_raid__conq_flee_chance() global
	return 20
EndFunction
int Function bad_the_forsworn_ambush__conq_flee_chance() global
	return 10
EndFunction
int Function bad_the_vampire_in_the_nursery__conq_explode_chance() global
	return 10
EndFunction
int Function family_tree__favored() global
	return 6
EndFunction
int Function family_tree__fifty_fifty() global
	return 3
EndFunction
int Function family_tree__genetic_soup() global
	return 1
EndFunction
int Function family_tree__how() global
	return 1
EndFunction
int Function family_tree__intertwined() global
	return 2
EndFunction
int Function family_tree__outlier() global
	return 1
EndFunction
int Function family_tree__pure_blood() global
	return 8
EndFunction
int Function good_bending_the_world__bm_to_magicka() global
	return 80
EndFunction
int Function good_born_to_smith__a_refund_chance() global
	return 25
EndFunction
int Function good_born_to_smith__refund_chance() global
	return 25
EndFunction
int Function good_reading_the_dragon_tongue__word_xp() global
	return 5
EndFunction
int Function good_the_freezing_argonian__am_duration() global
	return 15
EndFunction
int Function good_the_freezing_argonian__b_duration() global
	return 15
EndFunction
int Function good_the_freezing_argonian__duration() global
	return 10
EndFunction
int Function good_the_ice_cream_prank__b_area() global
	return 10
EndFunction
int Function good_the_ice_cream_prank__bm_area() global
	return 25
EndFunction
int Function good_the_ingredient_hunter__am_keep_chance() global
	return 50
EndFunction
int Function good_the_ingredient_hunter__keep_chance() global
	return 50
EndFunction
int Function good_the_useful_lockpick__bm_open_chance() global
	return 10
EndFunction
