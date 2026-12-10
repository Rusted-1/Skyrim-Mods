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
	a[6] = "Your potions are prized above others. All brewed potions are 20% more powerful and always restore 5 stamina, health, and magic to you."
	a[7] = "Two-handed weapons are the stuff. The big swings never cease to make you smile. Deal 30% more damage with two-handed weapons, 15% chance to paralyze an enemy for 10 seconds when you hit them. You also have a 5% chance to send them flying when you hit them."
	a[8] = "You find that shock spells can do funny things to the human body. Hitting an enemy with a shock spell can paralyze them for 5 seconds. 10% chance of this happening."
	a[9] = "Making the most amount of potions and preserving materials is a solid strategy. Potions are 50% stronger, and you now brew 3x more."
	a[10] = "That rock inside you has started to get warm. Spells cost 15% less to cast, and gain +10 magic."
	a[11] = "Your punches hit far faster than they used to, unarmed attacks swing 15% faster and cost 5% less stamina."
	a[12] = "The undead make for great practice. Deal 10% more damage to them and attack them 5% faster."
	a[13] = "You find that annoying your enemies with frost spells is really funny. Frost spells now slow the enemy by 15% in both movement and attack."
	a[14] = "You figured out a way to make your gear lighter and save materials. Armor you smith weighs half of what it usually does, and you have a 25% chance to refund a material."
	a[15] = "Your Thu'ums recharge 25% faster, and you gain 5x the Speech experience from the word walls. You also deal 5% more damage with them."
	a[16] = "You've figured out vamps ain't so tough. You deal 15% more damage to them and harvest 2X the amount of vampire dust."
	a[17] = "You gain +50 carry weight and can now run and fast travel when over-encumbered, running costs 5x as much stamina as before."
	a[18] = "You find that the faster something is on fire the faster it goes away. Fire spells cast 10% faster and when dual wielding fire spells you move 10% faster and they cost 10% less when dual wielding."
	a[19] = "Getting in and getting out fast you find is the best way to get something done. Move 25% faster when sneaking and are an additional 5% harder to detect."
	a[20] = "Lock-picking is an art, a way to express yourself. Locks are 20% easier to break, and you are harder to detect when lock-picking."
	a[21] = "Making someone believe something for longer is the best way to go about things. Illusion spells last for 25% longer, and take 5% less time to cast."
	a[22] = "Drawing out the spells and making them last is your preference. Alteration spells last for 25% longer and cost 10% less, Magelight lasts an additional 20% longer."
	a[23] = "Your control and understanding of the daedra has made you and whatever you summon a force to be respected. Daedra summons have 25% more health, stamina, and deal 15% more damage."
	return a
EndFunction

string[] Function ChainTextB() global
	string[] a = new string[24]
	a[0] = ""
	a[1] = ""
	a[2] = ""
	a[3] = ""
	a[4] = "You have learned that throwing as many bodies at a problem is a great solution. You gain +2 to your summon limit, summon double of any novice to apprentice undead summon, magic regenerates 10% faster for any allied undead in combat. When in combat, 10% chance every 10 seconds a weak skeleton archer or melee unit will spawn in for 30 seconds."
	a[5] = "Each shot is like a ballista shot, nailing the target exactly where you want it. Gain 15% more armor penetration, deal 5% more damage with both bows and arrows."
	a[6] = "What better way to stop a target than by making them sicker than Peryite? Poisons deal 30% more damage, last for 15% longer. Enemies that die to your poisons vomit poison upon death, affecting all other enemies in a 5 meter radius with that poison."
	a[7] = "One-handed weapons are easier to swing and handle. Deal 25% more damage with one-handed weapons, when using a shield gain 15% more armor, when dual wielding deal an additional 15% more damage, if you have a spell in one hand, that spell charges 15% faster and you swing 10% faster."
	a[8] = "Your ability to maximize the output of your spells is shocking. Shock spells cost 10% less, cast 5% faster, when dual wielding the cost is reduced by an additional 10%."
	a[9] = "Your ability to find more ingredients never ceases to amaze. You always pick 2X more ingredients with a 10% chance of picking 3X."
	a[10] = "The rock inside of you feels heavy. Spells deal 15% more damage and last for 15% longer."
	a[11] = "Hit them hard. Unarmed attacks deal 15% more damage and swing 5% faster."
	a[12] = "The undead are wary of your presence. They move and attack 5% slower in your presence and deal 10% less damage to you."
	a[13] = "You like the snow a lot more now. When entering combat a friendly frost atronach spawns next to you and helps you in combat. Frost spells cost 15% less to cast."
	a[14] = "Your blades and armor are valued above most others. Any gear you smith is 1.5 times as strong and you can improve gear 10% stronger."
	a[15] = "Your Thu'ums deal 25% more damage and throw all targets off their feet for 5 seconds. They also recharge 5% faster."
	a[16] = "Your good looks put vampires to shame, when fighting them you take 10% less damage and they move 5% slower."
	a[17] = "All items under 10 pounds now weigh only 1 pound. You can fast travel when over-encumbered."
	a[18] = "You like setting things on fire. Fire spells cost 15% less and you heal 5 health for every enemy that is on fire."
	a[19] = "Slow and steady wins the race. You move 5% faster when sneaking, but are 20% harder to see."
	a[20] = "Open damn you. Breaking a lockpick has a 5% chance to automatically break the lock."
	a[21] = "A quick and thoughtful distraction usually wins the day. Illusion spells cost 20% less to cast, can be cast 10% farther."
	a[22] = "Engagements are shockingly short in practice, so having more powerful spells is far more helpful. Alteration spells are 20% stronger, any spell that affects you also applies thorns, any enemy that hits you takes 15 points of damage."
	a[23] = "Chaos and unpredictability rule the battle. Unlock the spell Minor Oblivion Gate, also summoning Daedra costs 15% less and they cast 10% faster. Max of one on the battlefield."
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

; ---- WAY_Army: given again on every game load (WAY_Army.LoadBalance)
int Function SwarmRisePct() global
	return 30
EndFunction

int Function SwarmAuraPct() global
	return 10
EndFunction

; ---- every balance number, for the scripts that use one directly
int Function attraction__persuade() global
	return 10
EndFunction
int Function attraction__prices() global
	return 5
EndFunction
int Function bad_a_weak_stomach__speed() global
	return 5
EndFunction
int Function bad_alchemy_disaster__harvest_loss() global
	return 25
EndFunction
int Function bad_alchemy_disaster__mishap_chance() global
	return 10
EndFunction
int Function bad_alchemy_disaster__potions() global
	return 25
EndFunction
int Function bad_allergic_to_the_sun__speed() global
	return 15
EndFunction
int Function bad_allergic_to_the_sun__stamina_regen() global
	return 20
EndFunction
int Function bad_can_t_swim__rain_speed() global
	return 15
EndFunction
int Function bad_can_t_swim__swim_speed() global
	return 50
EndFunction
int Function bad_captured_by_the_falmer__conq_damage() global
	return 10
EndFunction
int Function bad_captured_by_the_falmer__conq_poison() global
	return 10
EndFunction
int Function bad_captured_by_the_falmer__conquer() global
	return 90
EndFunction
int Function bad_captured_by_the_falmer__overcome() global
	return 30
EndFunction
int Function bad_captured_by_the_falmer__poison_taken() global
	return 10
EndFunction
int Function bad_down_the_stairs__speed() global
	return 15
EndFunction
int Function bad_foxy_passes_away__damage() global
	return 5
EndFunction
int Function bad_headbutting_rocks__damage_taken() global
	return 5
EndFunction
int Function bad_headbutting_rocks__persuade() global
	return 25
EndFunction
int Function bad_headbutting_rocks__prices() global
	return 25
EndFunction
int Function bad_kidnapped_by_necromancers__conq_summon_cost() global
	return 15
EndFunction
int Function bad_kidnapped_by_necromancers__conq_summon_damage() global
	return 10
EndFunction
int Function bad_kidnapped_by_necromancers__conq_summon_damage_taken() global
	return 10
EndFunction
int Function bad_kidnapped_by_necromancers__conquer() global
	return 100
EndFunction
int Function bad_kidnapped_by_necromancers__damage_dealt() global
	return 10
EndFunction
int Function bad_kidnapped_by_necromancers__overcome() global
	return 50
EndFunction
int Function bad_magic_makes_you_sick__fire_chance() global
	return 10
EndFunction
int Function bad_magic_makes_you_sick__spell_cost() global
	return 50
EndFunction
int Function bad_melted_the_forge__dagger_chance() global
	return 25
EndFunction
int Function bad_melted_the_forge__fire_chance() global
	return 10
EndFunction
int Function bad_melted_the_forge__smithing_xp() global
	return 25
EndFunction
int Function bad_the_bandit_raid__conq_chest_gold() global
	return 50
EndFunction
int Function bad_the_bandit_raid__conq_damage() global
	return 10
EndFunction
int Function bad_the_bandit_raid__conq_flee_chance() global
	return 20
EndFunction
int Function bad_the_bandit_raid__conq_speed() global
	return 10
EndFunction
int Function bad_the_bandit_raid__conquer() global
	return 100
EndFunction
int Function bad_the_bandit_raid__damage_taken() global
	return 10
EndFunction
int Function bad_the_bandit_raid__overcome() global
	return 50
EndFunction
int Function bad_the_bear_attack__conq_damage_taken() global
	return 10
EndFunction
int Function bad_the_bear_attack__conquer() global
	return 35
EndFunction
int Function bad_the_bear_attack__damage_taken() global
	return 15
EndFunction
int Function bad_the_bear_attack__overcome() global
	return 15
EndFunction
int Function bad_the_belly_flop__stamina_regen() global
	return 15
EndFunction
int Function bad_the_dwemer_trap__stamina_regen() global
	return 12
EndFunction
int Function bad_the_forsworn_ambush__conq_armor() global
	return 15
EndFunction
int Function bad_the_forsworn_ambush__conq_damage() global
	return 10
EndFunction
int Function bad_the_forsworn_ambush__conq_damage_taken() global
	return 10
EndFunction
int Function bad_the_forsworn_ambush__conq_flee_chance() global
	return 10
EndFunction
int Function bad_the_forsworn_ambush__conq_speed() global
	return 15
EndFunction
int Function bad_the_forsworn_ambush__conquer() global
	return 80
EndFunction
int Function bad_the_forsworn_ambush__damage_dealt() global
	return 5
EndFunction
int Function bad_the_forsworn_ambush__damage_taken() global
	return 15
EndFunction
int Function bad_the_forsworn_ambush__overcome() global
	return 30
EndFunction
int Function bad_the_fus_mishap__chance() global
	return 10
EndFunction
int Function bad_the_haunted_house__conq_damage() global
	return 20
EndFunction
int Function bad_the_haunted_house__conq_summon_cost() global
	return 15
EndFunction
int Function bad_the_haunted_house__conq_summon_damage_taken() global
	return 10
EndFunction
int Function bad_the_haunted_house__conq_summon_speed() global
	return 5
EndFunction
int Function bad_the_haunted_house__conquer() global
	return 35
EndFunction
int Function bad_the_haunted_house__damage_dealt() global
	return 10
EndFunction
int Function bad_the_haunted_house__overcome() global
	return 10
EndFunction
int Function bad_the_melted_magician__conq_spell_cost() global
	return 20
EndFunction
int Function bad_the_melted_magician__conq_spells() global
	return 5
EndFunction
int Function bad_the_melted_magician__conquer() global
	return 55
EndFunction
int Function bad_the_melted_magician__overcome() global
	return 20
EndFunction
int Function bad_the_melted_magician__spell_cost() global
	return 15
EndFunction
int Function bad_the_snapped_bowstring__attack_speed() global
	return 15
EndFunction
int Function bad_the_snapped_bowstring__damage() global
	return 5
EndFunction
int Function bad_the_spider_in_your_stomach__conq_damage_taken() global
	return 20
EndFunction
int Function bad_the_spider_in_your_stomach__conquer() global
	return 80
EndFunction
int Function bad_the_spider_in_your_stomach__damage_taken() global
	return 10
EndFunction
int Function bad_the_spider_in_your_stomach__overcome() global
	return 40
EndFunction
int Function bad_the_spider_in_your_stomach__venom() global
	return 15
EndFunction
int Function bad_the_thalmor_interrogation__conq_damage() global
	return 25
EndFunction
int Function bad_the_thalmor_interrogation__conquer() global
	return 30
EndFunction
int Function bad_the_thalmor_interrogation__damage_taken() global
	return 20
EndFunction
int Function bad_the_thalmor_interrogation__overcome() global
	return 15
EndFunction
int Function bad_the_thalmor_interrogation__speed() global
	return 5
EndFunction
int Function bad_the_vampire_in_the_nursery__conq_damage() global
	return 10
EndFunction
int Function bad_the_vampire_in_the_nursery__conq_explode_chance() global
	return 10
EndFunction
int Function bad_the_vampire_in_the_nursery__conquer() global
	return 30
EndFunction
int Function bad_the_vampire_in_the_nursery__damage_dealt() global
	return 10
EndFunction
int Function bad_the_vampire_in_the_nursery__damage_taken() global
	return 5
EndFunction
int Function bad_the_vampire_in_the_nursery__overcome() global
	return 10
EndFunction
int Function bad_the_werewolf_rampage__conq_damage() global
	return 15
EndFunction
int Function bad_the_werewolf_rampage__conq_damage_taken() global
	return 15
EndFunction
int Function bad_the_werewolf_rampage__conquer() global
	return 20
EndFunction
int Function bad_the_werewolf_rampage__damage_dealt() global
	return 10
EndFunction
int Function bad_the_werewolf_rampage__damage_taken() global
	return 15
EndFunction
int Function bad_the_werewolf_rampage__overcome() global
	return 5
EndFunction
int Function bad_trapped_in_a_cave__conq_speed() global
	return 10
EndFunction
int Function bad_trapped_in_a_cave__conquer() global
	return 30
EndFunction
int Function bad_trapped_in_a_cave__overcome() global
	return 10
EndFunction
int Function bad_trapped_in_a_cave__speed() global
	return 5
EndFunction
int Function bad_trying_to_breathe_water__speed() global
	return 10
EndFunction
int Function bad_trying_to_breathe_water__stamina_regen() global
	return 20
EndFunction
int Function bad_wolves_took_your_sister__conq_damage() global
	return 10
EndFunction
int Function bad_wolves_took_your_sister__conq_speed() global
	return 15
EndFunction
int Function bad_wolves_took_your_sister__conquer() global
	return 60
EndFunction
int Function bad_wolves_took_your_sister__damage_dealt() global
	return 10
EndFunction
int Function bad_wolves_took_your_sister__overcome() global
	return 20
EndFunction
int Function birth_a_bad_home__bonus() global
	return 5
EndFunction
int Function birth_born_in_a_library__magicka_regen() global
	return 5
EndFunction
int Function birth_born_in_a_library__speech() global
	return 5
EndFunction
int Function birth_born_mid_battle__bonus() global
	return 5
EndFunction
int Function birth_you_fell_right_out__speed() global
	return 5
EndFunction
int Function creature_daedroth__fire_resist() global
	return 5
EndFunction
int Function creature_daedroth__unarmed() global
	return 5
EndFunction
int Function creature_dark_seducer_mazken__persuade() global
	return 5
EndFunction
int Function creature_dark_seducer_mazken__same_sex() global
	return 5
EndFunction
int Function creature_dragon__fire_resist() global
	return 5
EndFunction
int Function creature_dragon__fire_spells() global
	return 5
EndFunction
int Function creature_dragon_priest__shout_recovery() global
	return 5
EndFunction
int Function creature_dragon_priest__shouts() global
	return 5
EndFunction
int Function creature_frost_dragon__frost_resist() global
	return 5
EndFunction
int Function creature_frost_dragon__frost_spells() global
	return 5
EndFunction
int Function creature_giant__power_attacks() global
	return 5
EndFunction
int Function creature_giant__speed() global
	return 5
EndFunction
int Function creature_golden_saint_aureal__intimidation() global
	return 5
EndFunction
int Function creature_golden_saint_aureal__opposite_sex() global
	return 5
EndFunction
int Function creature_hagraven__cast_speed() global
	return 5
EndFunction
int Function creature_lich__magicka_regen() global
	return 5
EndFunction
int Function creature_spider_daedra__speed() global
	return 5
EndFunction
int Function creature_troll__health_regen() global
	return 5
EndFunction
int Function creature_troll__melee() global
	return 5
EndFunction
int Function creature_werebear__damage_taken() global
	return 5
EndFunction
int Function creature_werebear__speed() global
	return 5
EndFunction
int Function creature_werewolf__unarmed() global
	return 5
EndFunction
int Function creature_winged_twilight__bows() global
	return 5
EndFunction
int Function creature_winged_twilight__fall_damage() global
	return 5
EndFunction
int Function creature_xivilai__fire_resist() global
	return 5
EndFunction
int Function creature_xivilai__melee() global
	return 5
EndFunction
int Function daedric_azura__recharge() global
	return 5
EndFunction
int Function daedric_azura__twilight_damage() global
	return 10
EndFunction
int Function daedric_boethiah__persuade() global
	return 5
EndFunction
int Function daedric_clavicus_vile__buy() global
	return 5
EndFunction
int Function daedric_clavicus_vile__speech_xp() global
	return 5
EndFunction
int Function daedric_hermaeus_mora__drain_xp() global
	return 5
EndFunction
int Function daedric_hermaeus_mora__skill_xp() global
	return 5
EndFunction
int Function daedric_hircine__animal_damage() global
	return 5
EndFunction
int Function daedric_hircine__animal_damage_taken() global
	return 5
EndFunction
int Function daedric_jyggalag__outlaw_damage() global
	return 5
EndFunction
int Function daedric_malacath__power_attack_cost() global
	return 5
EndFunction
int Function daedric_malacath__power_attacks() global
	return 5
EndFunction
int Function daedric_mehrunes_dagon__destruction() global
	return 5
EndFunction
int Function daedric_mehrunes_dagon__two_handed_power() global
	return 5
EndFunction
int Function daedric_mephala__poison_duration() global
	return 5
EndFunction
int Function daedric_mephala__poison_strength() global
	return 5
EndFunction
int Function daedric_meridia__undead_damage() global
	return 5
EndFunction
int Function daedric_meridia__undead_damage_taken() global
	return 5
EndFunction
int Function daedric_molag_bal__intimidation() global
	return 5
EndFunction
int Function daedric_nocturnal__sneak_speed() global
	return 5
EndFunction
int Function daedric_nocturnal__thief() global
	return 5
EndFunction
int Function daedric_peryite__resist() global
	return 5
EndFunction
int Function daedric_sanguine__persuade() global
	return 5
EndFunction
int Function divine_akatosh__dragon_damage_taken() global
	return 5
EndFunction
int Function divine_akatosh__magicka_regen() global
	return 5
EndFunction
int Function divine_arkay__health_regen() global
	return 5
EndFunction
int Function divine_dibella__persuade() global
	return 5
EndFunction
int Function divine_dibella__speech_xp() global
	return 5
EndFunction
int Function divine_julianos__magic_resist() global
	return 5
EndFunction
int Function divine_julianos__magicka_regen() global
	return 5
EndFunction
int Function divine_mara__persuade() global
	return 5
EndFunction
int Function divine_mara__restoration_cost() global
	return 5
EndFunction
int Function divine_mara__restoration_power() global
	return 5
EndFunction
int Function divine_stendarr__block() global
	return 5
EndFunction
int Function divine_stendarr__daedra_damage() global
	return 5
EndFunction
int Function divine_talos__ghost_chance() global
	return 10
EndFunction
int Function divine_talos__shouts() global
	return 5
EndFunction
int Function divine_zenithar__buy() global
	return 5
EndFunction
int Function divine_zenithar__sell() global
	return 5
EndFunction
int Function family_tree__favored() global
	return 6
EndFunction
int Function family_tree__fifty_fifty() global
	return 3
EndFunction
int Function family_tree__gen_ancestors() global
	return 1
EndFunction
int Function family_tree__gen_grandparents() global
	return 3
EndFunction
int Function family_tree__gen_great_grandparents() global
	return 2
EndFunction
int Function family_tree__gen_parents() global
	return 4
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
int Function family_tree__race_base() global
	return 2
EndFunction
int Function good_a_vampire_friend__a_damage() global
	return 15
EndFunction
int Function good_a_vampire_friend__a_goal() global
	return 100
EndFunction
int Function good_a_vampire_friend__am_damage() global
	return 20
EndFunction
int Function good_a_vampire_friend__am_speed() global
	return 10
EndFunction
int Function good_a_vampire_friend__b_goal() global
	return 100
EndFunction
int Function good_a_vampire_friend__b_slow() global
	return 5
EndFunction
int Function good_a_vampire_friend__b_taken() global
	return 10
EndFunction
int Function good_a_vampire_friend__bm_persuade() global
	return 10
EndFunction
int Function good_a_vampire_friend__damage() global
	return 15
EndFunction
int Function good_a_vampire_friend__goal() global
	return 50
EndFunction
int Function good_a_vampire_friend__taken() global
	return 10
EndFunction
int Function good_a_werewolf_best_friend__a_stamina_regen() global
	return 15
EndFunction
int Function good_a_werewolf_best_friend__goal() global
	return 15
EndFunction
int Function good_a_werewolf_best_friend__swing() global
	return 10
EndFunction
int Function good_around_the_world__intimidate() global
	return 5
EndFunction
int Function good_around_the_world__persuade() global
	return 8
EndFunction
int Function good_arrow_through_the_window__a_damage() global
	return 10
EndFunction
int Function good_arrow_through_the_window__a_draw() global
	return 25
EndFunction
int Function good_arrow_through_the_window__a_goal() global
	return 250
EndFunction
int Function good_arrow_through_the_window__am_draw() global
	return 30
EndFunction
int Function good_arrow_through_the_window__b_armor_pen() global
	return 15
EndFunction
int Function good_arrow_through_the_window__b_damage() global
	return 5
EndFunction
int Function good_arrow_through_the_window__b_goal() global
	return 250
EndFunction
int Function good_arrow_through_the_window__bm_arrow_damage() global
	return 10
EndFunction
int Function good_arrow_through_the_window__bm_damage() global
	return 30
EndFunction
int Function good_arrow_through_the_window__bm_disarm_chance() global
	return 30
EndFunction
int Function good_arrow_through_the_window__bm_knockdown_chance() global
	return 20
EndFunction
int Function good_arrow_through_the_window__bm_slow() global
	return 15
EndFunction
int Function good_arrow_through_the_window__bm_slow_chance() global
	return 15
EndFunction
int Function good_arrow_through_the_window__damage() global
	return 10
EndFunction
int Function good_arrow_through_the_window__goal() global
	return 100
EndFunction
int Function good_arrow_through_the_window__knockdown_chance() global
	return 8
EndFunction
int Function good_banisher_of_daedra__finish_health() global
	return 25
EndFunction
int Function good_banisher_of_daedra__taken() global
	return 5
EndFunction
int Function good_bending_the_world__a_cost() global
	return 10
EndFunction
int Function good_bending_the_world__a_duration() global
	return 25
EndFunction
int Function good_bending_the_world__a_goal() global
	return 200
EndFunction
int Function good_bending_the_world__a_magelight() global
	return 20
EndFunction
int Function good_bending_the_world__am_cost() global
	return 25
EndFunction
int Function good_bending_the_world__am_duration() global
	return 30
EndFunction
int Function good_bending_the_world__am_magelight() global
	return 50
EndFunction
int Function good_bending_the_world__am_mark() global
	return 5
EndFunction
int Function good_bending_the_world__b_goal() global
	return 200
EndFunction
int Function good_bending_the_world__b_magnitude() global
	return 20
EndFunction
int Function good_bending_the_world__bm_magic_resist() global
	return 25
EndFunction
int Function good_bending_the_world__bm_magnitude() global
	return 30
EndFunction
int Function good_bending_the_world__bm_to_magicka() global
	return 80
EndFunction
int Function good_bending_the_world__cost() global
	return 5
EndFunction
int Function good_bending_the_world__goal() global
	return 100
EndFunction
int Function good_bending_the_world__magnitude() global
	return 15
EndFunction
int Function good_born_to_smith__a_goal() global
	return 200
EndFunction
int Function good_born_to_smith__a_refund_chance() global
	return 25
EndFunction
int Function good_born_to_smith__b_goal() global
	return 200
EndFunction
int Function good_born_to_smith__b_improve() global
	return 10
EndFunction
int Function good_born_to_smith__bm_improve() global
	return 30
EndFunction
int Function good_born_to_smith__goal() global
	return 100
EndFunction
int Function good_born_to_smith__refund_chance() global
	return 25
EndFunction
int Function good_born_to_sneak__a_detection() global
	return 5
EndFunction
int Function good_born_to_sneak__a_goal() global
	return 100
EndFunction
int Function good_born_to_sneak__a_speed() global
	return 25
EndFunction
int Function good_born_to_sneak__am_burst() global
	return 20
EndFunction
int Function good_born_to_sneak__am_detection() global
	return 10
EndFunction
int Function good_born_to_sneak__am_speed() global
	return 35
EndFunction
int Function good_born_to_sneak__b_detection() global
	return 20
EndFunction
int Function good_born_to_sneak__b_goal() global
	return 100
EndFunction
int Function good_born_to_sneak__b_speed() global
	return 5
EndFunction
int Function good_born_to_sneak__bm_detection() global
	return 30
EndFunction
int Function good_born_to_sneak__bm_speed() global
	return 5
EndFunction
int Function good_born_to_sneak__detection() global
	return 15
EndFunction
int Function good_born_to_sneak__goal() global
	return 50
EndFunction
int Function good_born_to_sneak__speed() global
	return 10
EndFunction
int Function good_east_empire_sailor__breath() global
	return 10
EndFunction
int Function good_east_empire_sailor__buy() global
	return 10
EndFunction
int Function good_east_empire_sailor__sell() global
	return 5
EndFunction
int Function good_east_empire_sailor__swim_speed() global
	return 10
EndFunction
int Function good_feared_by_the_daedra__damage() global
	return 25
EndFunction
int Function good_feared_by_the_daedra__taken() global
	return 10
EndFunction
int Function good_fire_and_flame__a_cast() global
	return 10
EndFunction
int Function good_fire_and_flame__a_dual_cost() global
	return 10
EndFunction
int Function good_fire_and_flame__a_dual_speed() global
	return 10
EndFunction
int Function good_fire_and_flame__a_goal() global
	return 250
EndFunction
int Function good_fire_and_flame__am_cast() global
	return 30
EndFunction
int Function good_fire_and_flame__am_cost() global
	return 40
EndFunction
int Function good_fire_and_flame__am_damage() global
	return 15
EndFunction
int Function good_fire_and_flame__am_dual_cast() global
	return 35
EndFunction
int Function good_fire_and_flame__am_dual_damage() global
	return 10
EndFunction
int Function good_fire_and_flame__b_cost() global
	return 15
EndFunction
int Function good_fire_and_flame__b_goal() global
	return 250
EndFunction
int Function good_fire_and_flame__bm_cast() global
	return 10
EndFunction
int Function good_fire_and_flame__bm_damage() global
	return 30
EndFunction
int Function good_fire_and_flame__bm_duration() global
	return 25
EndFunction
int Function good_fire_and_flame__damage() global
	return 50
EndFunction
int Function good_fire_and_flame__fire_resist() global
	return 20
EndFunction
int Function good_fire_and_flame__goal() global
	return 100
EndFunction
int Function good_foxy__help_chance() global
	return 10
EndFunction
int Function good_foxy_s_spirit__bite_slow() global
	return 20
EndFunction
int Function good_heart_and_soul_healing__a_cost() global
	return 10
EndFunction
int Function good_heart_and_soul_healing__a_heal() global
	return 15
EndFunction
int Function good_heart_and_soul_healing__a_restore_chance() global
	return 50
EndFunction
int Function good_heart_and_soul_healing__cost() global
	return 5
EndFunction
int Function good_heart_and_soul_healing__goal() global
	return 20000
EndFunction
int Function good_joining_the_vigilants__damage() global
	return 10
EndFunction
int Function good_joining_the_vigilants__taken() global
	return 5
EndFunction
int Function good_kinship_with_the_dead__a_damage() global
	return 10
EndFunction
int Function good_kinship_with_the_dead__a_duration() global
	return 50
EndFunction
int Function good_kinship_with_the_dead__a_goal() global
	return 250
EndFunction
int Function good_kinship_with_the_dead__a_health_armor() global
	return 30
EndFunction
int Function good_kinship_with_the_dead__am_aura() global
	return 25
EndFunction
int Function good_kinship_with_the_dead__b_goal() global
	return 250
EndFunction
int Function good_kinship_with_the_dead__b_magicka_regen() global
	return 10
EndFunction
int Function good_kinship_with_the_dead__b_skeleton_chance() global
	return 10
EndFunction
int Function good_kinship_with_the_dead__bm_aura() global
	return 10
EndFunction
int Function good_kinship_with_the_dead__bm_rise_chance() global
	return 30
EndFunction
int Function good_kinship_with_the_dead__goal() global
	return 100
EndFunction
int Function good_mechanical_defenders__bonus() global
	return 5
EndFunction
int Function good_one_with_the_snow__a_goal() global
	return 250
EndFunction
int Function good_one_with_the_snow__a_slow() global
	return 15
EndFunction
int Function good_one_with_the_snow__am_cast() global
	return 20
EndFunction
int Function good_one_with_the_snow__am_cost() global
	return 30
EndFunction
int Function good_one_with_the_snow__am_slow() global
	return 60
EndFunction
int Function good_one_with_the_snow__atronach_damage() global
	return 15
EndFunction
int Function good_one_with_the_snow__atronach_taken() global
	return 10
EndFunction
int Function good_one_with_the_snow__b_cost() global
	return 15
EndFunction
int Function good_one_with_the_snow__b_goal() global
	return 250
EndFunction
int Function good_one_with_the_snow__bm_explode_chance() global
	return 20
EndFunction
int Function good_one_with_the_snow__bm_frost_resist() global
	return 30
EndFunction
int Function good_one_with_the_snow__bm_slow() global
	return 20
EndFunction
int Function good_one_with_the_snow__damage() global
	return 20
EndFunction
int Function good_one_with_the_snow__frost_resist() global
	return 25
EndFunction
int Function good_one_with_the_snow__goal() global
	return 100
EndFunction
int Function good_pockets_and_pouches__a_goal() global
	return 500
EndFunction
int Function good_pockets_and_pouches__a_run_slow() global
	return 30
EndFunction
int Function good_pockets_and_pouches__am_run_slow() global
	return 15
EndFunction
int Function good_pockets_and_pouches__b_goal() global
	return 500
EndFunction
int Function good_pockets_and_pouches__goal() global
	return 300
EndFunction
int Function good_rage_against_the_dead__a_attack_speed() global
	return 5
EndFunction
int Function good_rage_against_the_dead__a_damage() global
	return 10
EndFunction
int Function good_rage_against_the_dead__a_goal() global
	return 200
EndFunction
int Function good_rage_against_the_dead__am_armor_pen() global
	return 30
EndFunction
int Function good_rage_against_the_dead__am_damage() global
	return 40
EndFunction
int Function good_rage_against_the_dead__am_speed() global
	return 10
EndFunction
int Function good_rage_against_the_dead__b_goal() global
	return 200
EndFunction
int Function good_rage_against_the_dead__b_slow() global
	return 5
EndFunction
int Function good_rage_against_the_dead__b_taken() global
	return 10
EndFunction
int Function good_rage_against_the_dead__bm_damage() global
	return 10
EndFunction
int Function good_rage_against_the_dead__bm_slow() global
	return 15
EndFunction
int Function good_rage_against_the_dead__bm_taken() global
	return 30
EndFunction
int Function good_rage_against_the_dead__bm_turn_chance() global
	return 5
EndFunction
int Function good_rage_against_the_dead__damage() global
	return 15
EndFunction
int Function good_rage_against_the_dead__goal() global
	return 100
EndFunction
int Function good_rage_against_the_dead__light_chance() global
	return 10
EndFunction
int Function good_reading_the_dragon_tongue__a_damage() global
	return 5
EndFunction
int Function good_reading_the_dragon_tongue__a_goal() global
	return 50
EndFunction
int Function good_reading_the_dragon_tongue__a_recovery() global
	return 25
EndFunction
int Function good_reading_the_dragon_tongue__am_damage() global
	return 10
EndFunction
int Function good_reading_the_dragon_tongue__am_recovery() global
	return 50
EndFunction
int Function good_reading_the_dragon_tongue__b_damage() global
	return 25
EndFunction
int Function good_reading_the_dragon_tongue__b_goal() global
	return 50
EndFunction
int Function good_reading_the_dragon_tongue__b_recovery() global
	return 5
EndFunction
int Function good_reading_the_dragon_tongue__bm_damage() global
	return 50
EndFunction
int Function good_reading_the_dragon_tongue__goal() global
	return 30
EndFunction
int Function good_reading_the_dragon_tongue__shout_damage() global
	return 15
EndFunction
int Function good_reading_the_dragon_tongue__shout_recovery() global
	return 25
EndFunction
int Function good_scamps_for_chores__a_damage() global
	return 15
EndFunction
int Function good_scamps_for_chores__a_goal() global
	return 200
EndFunction
int Function good_scamps_for_chores__a_health_stamina() global
	return 25
EndFunction
int Function good_scamps_for_chores__am_damage() global
	return 30
EndFunction
int Function good_scamps_for_chores__am_duration() global
	return 25
EndFunction
int Function good_scamps_for_chores__am_health() global
	return 40
EndFunction
int Function good_scamps_for_chores__b_cast() global
	return 10
EndFunction
int Function good_scamps_for_chores__b_cost() global
	return 15
EndFunction
int Function good_scamps_for_chores__b_goal() global
	return 200
EndFunction
int Function good_scamps_for_chores__cost() global
	return 15
EndFunction
int Function good_scamps_for_chores__duration() global
	return 5
EndFunction
int Function good_scamps_for_chores__goal() global
	return 100
EndFunction
int Function good_struck_by_lightning__a_goal() global
	return 250
EndFunction
int Function good_struck_by_lightning__a_paralyze_chance() global
	return 10
EndFunction
int Function good_struck_by_lightning__am_explode_chance() global
	return 15
EndFunction
int Function good_struck_by_lightning__am_helper_chance() global
	return 5
EndFunction
int Function good_struck_by_lightning__am_kill_chance() global
	return 2
EndFunction
int Function good_struck_by_lightning__am_paralyze_chance() global
	return 20
EndFunction
int Function good_struck_by_lightning__b_cast() global
	return 5
EndFunction
int Function good_struck_by_lightning__b_cost() global
	return 10
EndFunction
int Function good_struck_by_lightning__b_dual_cost() global
	return 10
EndFunction
int Function good_struck_by_lightning__b_goal() global
	return 250
EndFunction
int Function good_struck_by_lightning__bm_cast() global
	return 20
EndFunction
int Function good_struck_by_lightning__bm_cost() global
	return 20
EndFunction
int Function good_struck_by_lightning__bm_damage() global
	return 20
EndFunction
int Function good_struck_by_lightning__bm_healthy_damage() global
	return 15
EndFunction
int Function good_struck_by_lightning__comeback_health() global
	return 25
EndFunction
int Function good_struck_by_lightning__damage() global
	return 20
EndFunction
int Function good_struck_by_lightning__goal() global
	return 100
EndFunction
int Function good_struck_by_lightning__paralyze_chance() global
	return 5
EndFunction
int Function good_struck_by_lightning__shock_resist() global
	return 25
EndFunction
int Function good_the_atronach_returns__fire_resist() global
	return 5
EndFunction
int Function good_the_dragon_dreams__a_breath() global
	return 10
EndFunction
int Function good_the_dragon_dreams__a_damage() global
	return 15
EndFunction
int Function good_the_dragon_dreams__damage() global
	return 20
EndFunction
int Function good_the_dragon_dreams__goal() global
	return 20
EndFunction
int Function good_the_dragon_dreams__taken() global
	return 15
EndFunction
int Function good_the_freezing_argonian__a_goal() global
	return 220
EndFunction
int Function good_the_freezing_argonian__a_potency() global
	return 20
EndFunction
int Function good_the_freezing_argonian__am_duration() global
	return 15
EndFunction
int Function good_the_freezing_argonian__am_potency() global
	return 30
EndFunction
int Function good_the_freezing_argonian__b_duration() global
	return 15
EndFunction
int Function good_the_freezing_argonian__b_goal() global
	return 220
EndFunction
int Function good_the_freezing_argonian__b_potency() global
	return 30
EndFunction
int Function good_the_freezing_argonian__duration() global
	return 10
EndFunction
int Function good_the_freezing_argonian__goal() global
	return 100
EndFunction
int Function good_the_freezing_argonian__potency() global
	return 15
EndFunction
int Function good_the_ice_cream_prank__a_cast() global
	return 5
EndFunction
int Function good_the_ice_cream_prank__a_duration() global
	return 25
EndFunction
int Function good_the_ice_cream_prank__a_goal() global
	return 200
EndFunction
int Function good_the_ice_cream_prank__am_duration() global
	return 50
EndFunction
int Function good_the_ice_cream_prank__b_area() global
	return 10
EndFunction
int Function good_the_ice_cream_prank__b_cost() global
	return 20
EndFunction
int Function good_the_ice_cream_prank__b_goal() global
	return 200
EndFunction
int Function good_the_ice_cream_prank__bm_area() global
	return 25
EndFunction
int Function good_the_ice_cream_prank__bm_cost() global
	return 25
EndFunction
int Function good_the_ice_cream_prank__bm_paralyze_chance() global
	return 15
EndFunction
int Function good_the_ice_cream_prank__cast() global
	return 5
EndFunction
int Function good_the_ice_cream_prank__cost() global
	return 10
EndFunction
int Function good_the_ice_cream_prank__goal() global
	return 100
EndFunction
int Function good_the_ingredient_hunter__a_goal() global
	return 200
EndFunction
int Function good_the_ingredient_hunter__a_potency() global
	return 50
EndFunction
int Function good_the_ingredient_hunter__am_keep_chance() global
	return 50
EndFunction
int Function good_the_ingredient_hunter__b_goal() global
	return 200
EndFunction
int Function good_the_ingredient_hunter__b_more_ingredients() global
	return 50
EndFunction
int Function good_the_ingredient_hunter__b_triple_chance() global
	return 10
EndFunction
int Function good_the_ingredient_hunter__bm_quad_chance() global
	return 30
EndFunction
int Function good_the_ingredient_hunter__bm_quint_chance() global
	return 10
EndFunction
int Function good_the_ingredient_hunter__bm_triple_chance() global
	return 50
EndFunction
int Function good_the_ingredient_hunter__double_chance() global
	return 50
EndFunction
int Function good_the_ingredient_hunter__goal() global
	return 100
EndFunction
int Function good_the_ingredient_hunter__keep_chance() global
	return 50
EndFunction
int Function good_the_ingredient_hunter__potency() global
	return 25
EndFunction
int Function good_the_lonely_khajiit_ghost__a_undead_taken() global
	return 30
EndFunction
int Function good_the_lonely_khajiit_ghost__frost_resist() global
	return 10
EndFunction
int Function good_the_lonely_khajiit_ghost__goal() global
	return 100
EndFunction
int Function good_the_lonely_khajiit_ghost__undead_taken() global
	return 15
EndFunction
int Function good_the_runaway_atronach__fire_resist() global
	return 15
EndFunction
int Function good_the_shooting_star__a_cost() global
	return 15
EndFunction
int Function good_the_shooting_star__a_goal() global
	return 500
EndFunction
int Function good_the_shooting_star__am_cast() global
	return 15
EndFunction
int Function good_the_shooting_star__am_cost() global
	return 20
EndFunction
int Function good_the_shooting_star__am_magicka_regen() global
	return 25
EndFunction
int Function good_the_shooting_star__b_damage() global
	return 15
EndFunction
int Function good_the_shooting_star__b_duration() global
	return 15
EndFunction
int Function good_the_shooting_star__b_goal() global
	return 500
EndFunction
int Function good_the_shooting_star__bm_damage() global
	return 25
EndFunction
int Function good_the_shooting_star__bm_duration() global
	return 30
EndFunction
int Function good_the_shooting_star__cast() global
	return 10
EndFunction
int Function good_the_shooting_star__cost() global
	return 15
EndFunction
int Function good_the_shooting_star__goal() global
	return 300
EndFunction
int Function good_the_shooting_star__heart_health() global
	return 10
EndFunction
int Function good_the_shooting_star__heart_magicka_regen() global
	return 200
EndFunction
int Function good_the_useful_lockpick__a_detection() global
	return 50
EndFunction
int Function good_the_useful_lockpick__a_goal() global
	return 100
EndFunction
int Function good_the_useful_lockpick__a_lockpick() global
	return 20
EndFunction
int Function good_the_useful_lockpick__am_lockpick() global
	return 35
EndFunction
int Function good_the_useful_lockpick__b_goal() global
	return 100
EndFunction
int Function good_the_useful_lockpick__b_open_chance() global
	return 5
EndFunction
int Function good_the_useful_lockpick__bm_open_chance() global
	return 10
EndFunction
int Function good_the_useful_lockpick__goal() global
	return 50
EndFunction
int Function good_the_useful_lockpick__lockpick() global
	return 10
EndFunction
int Function good_the_useful_lockpick__more_lockpicks() global
	return 50
EndFunction
int Function good_throwing_hands__a_goal() global
	return 200
EndFunction
int Function good_throwing_hands__a_stamina() global
	return 5
EndFunction
int Function good_throwing_hands__a_swing() global
	return 15
EndFunction
int Function good_throwing_hands__am_damage() global
	return 10
EndFunction
int Function good_throwing_hands__am_speed() global
	return 20
EndFunction
int Function good_throwing_hands__am_stamina() global
	return 20
EndFunction
int Function good_throwing_hands__am_swing() global
	return 30
EndFunction
int Function good_throwing_hands__b_damage() global
	return 15
EndFunction
int Function good_throwing_hands__b_goal() global
	return 200
EndFunction
int Function good_throwing_hands__b_swing() global
	return 5
EndFunction
int Function good_throwing_hands__bm_armor_pen() global
	return 10
EndFunction
int Function good_throwing_hands__bm_damage() global
	return 50
EndFunction
int Function good_throwing_hands__bm_paralyze_chance() global
	return 10
EndFunction
int Function good_throwing_hands__bm_power_damage() global
	return 20
EndFunction
int Function good_throwing_hands__bm_slow() global
	return 20
EndFunction
int Function good_throwing_hands__damage() global
	return 15
EndFunction
int Function good_throwing_hands__goal() global
	return 100
EndFunction
int Function good_watching_the_fighters__a_damage() global
	return 30
EndFunction
int Function good_watching_the_fighters__a_fly_chance() global
	return 5
EndFunction
int Function good_watching_the_fighters__a_goal() global
	return 250
EndFunction
int Function good_watching_the_fighters__a_paralyze_chance() global
	return 15
EndFunction
int Function good_watching_the_fighters__am_damage() global
	return 20
EndFunction
int Function good_watching_the_fighters__am_slow() global
	return 20
EndFunction
int Function good_watching_the_fighters__b_armor() global
	return 15
EndFunction
int Function good_watching_the_fighters__b_cast() global
	return 15
EndFunction
int Function good_watching_the_fighters__b_damage() global
	return 25
EndFunction
int Function good_watching_the_fighters__b_dual_damage() global
	return 15
EndFunction
int Function good_watching_the_fighters__b_goal() global
	return 250
EndFunction
int Function good_watching_the_fighters__b_swing() global
	return 10
EndFunction
int Function good_watching_the_fighters__bm_stamina_regen() global
	return 15
EndFunction
int Function good_watching_the_fighters__goal() global
	return 100
EndFunction
int Function good_watching_the_fighters__speed() global
	return 5
EndFunction
int Function good_watching_the_fighters__swing() global
	return 10
EndFunction
int Function home_black_marsh__resist() global
	return 3
EndFunction
int Function home_cyrodiil__buy() global
	return 2
EndFunction
int Function home_cyrodiil__sell() global
	return 2
EndFunction
int Function home_elsweyr__sneak_speed() global
	return 3
EndFunction
int Function home_hammerfell__two_handed() global
	return 3
EndFunction
int Function home_high_rock__light_armor() global
	return 3
EndFunction
int Function home_morrowind__fire_resist() global
	return 3
EndFunction
int Function home_skyrim__frost_resist() global
	return 3
EndFunction
int Function home_summerset_isle__magicka_regen() global
	return 3
EndFunction
int Function home_valenwood__animal_damage() global
	return 3
EndFunction
int Function prej_none__armor() global
	return 5
EndFunction
int Function prej_none__block() global
	return 5
EndFunction
int Function prej_none__healing_cost() global
	return 5
EndFunction
int Function prej_none__persuade() global
	return 5
EndFunction
int Function prejudice__damage() global
	return 5
EndFunction
int Function prejudice__intimidate() global
	return 5
EndFunction
int Function prejudice__taken() global
	return 2
EndFunction
int Function prejudice__trade() global
	return 5
EndFunction
int Function youth_a_lord_s_helper__persuade() global
	return 5
EndFunction
int Function youth_budding_alchemist__ingredients() global
	return 10
EndFunction
int Function youth_budding_alchemist__potions() global
	return 10
EndFunction
int Function youth_inspired_by_a_wizard__cast_speed() global
	return 5
EndFunction
int Function youth_inspired_by_a_wizard__spell_cost() global
	return 5
EndFunction
int Function youth_market_guard_in_training__armor_weight() global
	return 10
EndFunction
int Function youth_market_guard_in_training__speed() global
	return 8
EndFunction
int Function youth_minor_clerk__book_xp() global
	return 25
EndFunction
int Function youth_minor_clerk__scrolls() global
	return 15
EndFunction
int Function youth_saved_by_a_healer__healing() global
	return 15
EndFunction
int Function youth_saved_by_a_healer__healing_cost() global
	return 5
EndFunction
int Function youth_street_thief__gold() global
	return 5
EndFunction
int Function youth_street_thief__pickpocket() global
	return 10
EndFunction
int Function youth_student_of_the_dwemer__recharge() global
	return 3
EndFunction
int Function youth_student_of_the_dwemer__smithing() global
	return 7
EndFunction
