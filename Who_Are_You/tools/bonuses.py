"""Who Are You? - Stage 2 bonus table: the ONE place that says which choice gives which bonus.

build_plugins.py turns it into magic effects + abilities inside WhoAreYou.esp.
build_options.py links each option in options.json to its ability and marks how much of the
option's design is built ('status': all / part / none -> shown honestly in the MCM).

Numbers follow Docs/Stage2_Bonus_Spec.md:
  - percentages are percent, Health/Stamina/Magicka numbers are points (decision 8)
  - a race's 2% counts ONCE, plus the generation bonus of every family-tree pick of that race
    (ancestors +1, great-grandparents +2, grandparents +3, parents +4)  (decision 1 = option a)

Every percentage and goal the player sees comes from Tools/balance.json: N('key') for the number the game uses,
T('...{key}...') for the text that shows it (Tools/balance.py). Never type one of those numbers in here.
"""
from balance import N, T

# ---- the mod's own visible magic effects -------------------------------------------------
# key: (editor id, vanilla template to copy, actor value override or None, name, description)
# Descriptions are what Magic > Active Effects shows; <mag> is replaced by the game.
EFFECTS = {
    'fortify_stamina': ('WAY_FxFortifyStamina', 'EnchFortifyStaminaConstantSelf', None, 'Fortify Stamina',
                        'Your stamina is increased by <mag> points.'),
    'fortify_health':  ('WAY_FxFortifyHealth', 'EnchFortifyHealthConstantSelf', None, 'Fortify Health',
                        'Your health is increased by <mag> points.'),
    'resist_frost':    ('WAY_FxResistFrost', 'EnchResistFrostConstantSelf', None, 'Resist Frost',
                        'You take <mag>% less frost damage.'),
    'resist_fire':     ('WAY_FxResistFire', 'EnchResistFireConstantSelf', None, 'Resist Fire',
                        'You take <mag>% less fire damage.'),
    'resist_magic':    ('WAY_FxResistMagic', 'EnchResistMagicConstantSelf', None, 'Resist Magic',
                        'You resist <mag>% of magic.'),
    'resist_poison':   ('WAY_FxResistPoison', 'EnchResistPoisonConstantSelf', None, 'Resist Poison',
                        'You resist <mag>% of poison.'),
    'resist_disease':  ('WAY_FxResistDisease', 'EnchResistDiseaseConstantSelf', None, 'Resist Disease',
                        'You resist <mag>% of disease.'),
    'fortify_magicka': ('WAY_FxFortifyMagicka', 'EnchFortifyMagickaConstantSelf', None, 'Fortify Magicka',
                        'Your magicka is increased by <mag> points.'),
    'regen_health':    ('WAY_FxRegenHealth', 'EnchFortifyHealRateConstantSelf', None, 'Regenerate Health',
                        'Health regenerates <mag>% faster.'),
    'regen_magicka':   ('WAY_FxRegenMagicka', 'EnchFortifyMagickaRateConstantSelf', None, 'Regenerate Magicka',
                        'Magicka regenerates <mag>% faster.'),
    # Vanilla's shout effect uses fractions (Amulet of Talos: 0.2 = 20% faster), so its text can't
    # use <mag>. Only Dragon Priest uses it; change this text if another option ever does.
    'shout_recovery':  ('WAY_FxShoutRecovery', 'EnchFortifyShoutTimerConstantSelf', None, 'Shout Recovery',
                        T('Shouts recharge {creature_dragon_priest.shout_recovery}% faster.')),
    # Skyrim has no visible "fortify speed" effect: copy Fortify Health and point it at SpeedMult (30).
    'speed':           ('WAY_FxSpeed', 'EnchFortifyHealthConstantSelf', 30, 'Swiftness',
                        'You move <mag>% faster.'),
    'water_breathing': ('WAY_FxWaterBreathing', 'EnchWaterbreathingConstantSelf', None, 'Waterbreathing',
                        'You can breathe underwater.'),
}
EFFECT_SCALE = {'shout_recovery': 0.01}  # game magnitude = our number x this (5 -> 0.05)

# A helper effect that is never shown: a tiny carry-weight change in the same conditioned ability
# makes Skyrim recalculate move speed the moment you start or stop sneaking.
EFFECTS['carry_nudge'] = ('WAY_FxCarryNudge', 'EnchFortifyCarryConstantSelf', None, 'Movement Refresh', '')
# Fear penalties (Stage 3): hidden copies used with NEGATIVE magnitudes (EFFECT_SCALE). The fear's
# carrier effect describes the whole penalty in Active Effects, so these never show on their own.
EFFECTS['fear_stamina'] = ('WAY_FxFearStamina', 'EnchFortifyStaminaConstantSelf', None, 'Shaken Stamina', '')
EFFECTS['fear_magicka'] = ('WAY_FxFearMagicka', 'EnchFortifyMagickaConstantSelf', None, 'Shaken Magicka', '')
EFFECTS['fear_speed'] = ('WAY_FxFearSpeed', 'EnchFortifyHealthConstantSelf', 30, 'Shaken Pace', '')
EFFECT_SCALE.update({'fear_stamina': -1, 'fear_magicka': -1, 'fear_speed': -1})
# Conquered perks (Stage 3 step 2): the same, positive. The Conquered carrier describes them.
EFFECTS['boost_stamina'] = ('WAY_FxBoostStamina', 'EnchFortifyStaminaConstantSelf', None, 'Steeled Stamina', '')
EFFECTS['boost_magicka'] = ('WAY_FxBoostMagicka', 'EnchFortifyMagickaConstantSelf', None, 'Steeled Magicka', '')
EFFECTS['boost_speed'] = ('WAY_FxBoostSpeed', 'EnchFortifyHealthConstantSelf', 30, 'Steeled Pace', '')
ALWAYS_HIDDEN = {'carry_nudge', 'fear_stamina', 'fear_magicka', 'fear_speed',
                 'boost_stamina', 'boost_magicka', 'boost_speed'}
# Injuries (Stage 3 step 3): Stamina regeneration and carry weight down, weapon speed. Hidden too;
# the injury's carrier describes them.
EFFECTS['hurt_stamina_rate'] = ('WAY_FxHurtStaminaRate', 'EnchFortifyStaminaRateConstantSelf', None, 'Short Breath', '')
EFFECTS['hurt_carry'] = ('WAY_FxHurtCarry', 'EnchFortifyCarryConstantSelf', None, 'Weak Back', '')
# WeaponSpeedMult (85), as vanilla Quick Shot (bows) and Dual Flurry (melee) change it: 0 counts as
# 1.0, and a Value Modifier of 0.85 makes it 0.85 = 15% slower. Magnitudes are given as is.
EFFECTS['weapon_speed'] = ('WAY_FxWeaponSpeed', 'EnchFortifyHealthConstantSelf', 85, 'Stiff Fingers', '')
EFFECT_SCALE.update({'hurt_stamina_rate': -1, 'hurt_carry': -1})
ALWAYS_HIDDEN |= {'hurt_stamina_rate', 'hurt_carry', 'weapon_speed'}
# Sun damage (0.9.2): a constant Value Modifier on Health is a rate (vanilla AbRestoreHealth heals
# <mag> per second); made detrimental it hurts <mag> per second, and Fire Resistance lowers it.
EFFECTS['sun_burn'] = ('WAY_FxSunBurn', 'AbRestoreHealth', None, 'Sunburn', '')
EFFECT_DATA = {'sun_burn': {'flags_on': 0x4, 'flags_off': 0x2, 'resist': 41}}   # detrimental, not Recover; FireResist
ALWAYS_HIDDEN |= {'sun_burn'}
SPEED_KEYS = {'speed', 'fear_speed', 'boost_speed'}   # a conditioned speed effect gets the carry nudge

# ==========================================================================================
# PERKS (step 2). A choice's perk rides on a "carrier" effect inside the choice's ability, so it
# shows under Active Effects with its own text (and the Hide option covers it like the rest).
# Modelled on vanilla perks: Overdraw / Armsman / Barbarian (Mod Attack Damage x1.2), Augmented
# Flames (Mod Spell Magnitude x1.25), Haggling / Allure (prices), Intimidation, Agile Defender /
# Juggernaut (armor rating), Shield Wall, Light Fingers, Stealth, Alchemist, Poisoner, Regeneration,
# Soul Squeezer, smithing perks, Conditioning, the standing stones (skill rate), Ileth vs Dragons.
# Skyrim MULTIPLIES perk bonuses together: two +5% perks give +10.25%, not +10%.
# ==========================================================================================

# condition functions (indices as Skyrim.esm uses them; checked with Tools/perk_dump.py)
F = {'GetCurrentTime': 18, 'GetIsRace': 69, 'GetIsSex': 70, 'GetInFaction': 71, 'GetIsID': 72,
     'IsSneaking': 286, 'HasKeyword': 560, 'HasBeenEaten': 127, 'GetDead': 46, 'GetEquippedItemType': 597, 'IsAdvanceSkill': 681,
     'SpellHasKeyword': 693, 'SpellHasCastingPerk': 713,
     'GetGlobalValue': 74, 'IsInInterior': 300,   # both checked in vanilla MGEF/SPEL conditions
     'GetDistance': 1,                            # parameter: a reference (the player)
     # injuries (indices from CommonLibSSE-NG's TESCondition.h; the weather ones as vanilla uses them)
     'IsSwimming': 185, 'IsRaining': 62, 'IsPleasant': 266, 'IsCloudy': 267, 'GetInWorldspace': 310,
     'HasMagicEffect': 214, 'IsPowerAttacking': 673}
# entry point: (index, number of condition tabs). Tab 0 is always the perk owner (you).
EP = {'buy_price': (8, 2),            # tab 1 merchant
      'skill_use': (22, 1),
      'power_attack_stamina': (27, 2),  # tab 1 weapon
      'power_attack_damage': (28, 3),   # tab 1 weapon, 2 target
      'spell_magnitude': (29, 3),       # tab 1 spell, 2 target
      'spell_duration': (30, 3),        # tab 1 spell, 2 target
      'armor_weight': (32, 2),          # tab 1 armor
      'attack_damage': (35, 3),         # tab 1 weapon, 2 target
      'incoming_damage': (36, 3),       # tab 1 attacker, 2 attacker's weapon
      'spell_cost': (38, 2),            # tab 1 spell
      'block': (39, 1),
      'incoming_spell': (41, 2),        # tab 1 the incoming effect
      'intimidation': (43, 2),          # tab 1 the person you talk to
      'soul_gem_recharge': (49, 2),
      'hit_spell': (51, 3),             # tab 1 weapon, 2 target
      'pickpocket': (56, 3),
      'fall_damage': (58, 1),           # like Cushioned
      'detection': (57, 2),
      'lockpick': (59, 2),
      'sell_price': (60, 2),            # tab 1 merchant
      'alchemy': (66, 1),
      'smithing': (76, 2),              # tab 1 item
      'armor_rating': (85, 2),          # tab 1 armor
      'target_armor': (37, 3),          # tab 1 weapon, 2 target; like Bone Breaker (x0.75 = ignores 25%)
      'summon_count': (68, 2),          # tab 1 spell; like Twin Souls (which SETS 2)
      'activate': (14, 2)}              # tab 1 what you look at; a button with a script (like the Ring of Namira)
FUNC = {'set': 1, 'add': 2, 'mul': 3, 'spell': 10, 'activate': 9}

def c(func, p1=0, op='==', value=1.0, OR=False):
    """One condition. p1 may be an editor id from Skyrim.esm (resolved by build_plugins)."""
    return (F[func], p1, op, float(value), OR)

# Conditions an ability effect can carry (third item of an effect): all must be true.
EFFECT_CONDITIONS = {'sneaking': [c('IsSneaking')]}

def any_of(func, items):
    """Either of these. Skyrim reads OR as "or the NEXT condition", so the last one is AND: that
    way a following condition still applies to the whole group (vanilla does the same)."""
    items = list(items)
    return [c(func, x, OR=(n < len(items) - 1)) for n, x in enumerate(items)]

def E(ep, value, func='mul', t0=(), t1=(), t2=(), prio=0):
    """One perk entry. value: the multiplier for 'mul' (1.05 = +5%), points for 'add', a spell
    editor id for 'spell'. prio: entries of one entry point run from low to high priority."""
    return {'ep': ep, 'func': func, 'value': value, 'tabs': [list(t0), list(t1), list(t2)], 'prio': prio}

def up(pct):   return round(1 + pct / 100.0, 4)
def down(pct): return round(1 - pct / 100.0, 4)

KW = lambda *names: any_of('HasKeyword', names)

# ---- Stage 9 (0.37.0): kinds. WhoAreYou.dll gives these keywords at every game start to the races and magic
# effects of every loaded plugin that fit (Plugin/src/compat.cpp, Docs/Stage9_Compatibility_Spec.md; the rules
# and the vanilla forms are in COMPAT, at the end). The perks check "the vanilla form OR the kind", so nothing
# vanilla depends on the DLL.
KIND_KEYWORD = {'spider': 'WAY_KindSpider', 'wolf': 'WAY_KindWolf', 'bear': 'WAY_KindBear', 'falmer': 'WAY_KindFalmer',
                'werewolf': 'WAY_KindWerewolf', 'frost_atronach': 'WAY_KindFrostAtronach',
                'small_animal': 'WAY_KindSmallAnimal', 'fleeing_animal': 'WAY_KindFleeingAnimal',
                'nord': 'WAY_PeopleNord', 'imperial': 'WAY_PeopleImperial', 'breton': 'WAY_PeopleBreton',
                'redguard': 'WAY_PeopleRedguard', 'orsimer': 'WAY_PeopleOrsimer', 'dunmer': 'WAY_PeopleDunmer',
                'bosmer': 'WAY_PeopleBosmer', 'altmer': 'WAY_PeopleAltmer', 'khajiit': 'WAY_PeopleKhajiit',
                'argonian': 'WAY_PeopleArgonian',
                'summon_daedra': 'WAY_SummonDaedra', 'summon_undead': 'WAY_SummonUndead',
                'falmer_poison': 'WAY_FalmerPoison', 'spider_venom': 'WAY_SpiderVenom',
                'dragon_breath': 'WAY_DragonBreath', 'banish': 'WAY_Banish', 'thrown_light': 'WAY_ThrownLight'}
def kind(k, func='HasKeyword'):
    return c(func, KIND_KEYWORD[k])
def or_all(conds):
    """Any one of these conditions (the last one closes the group, as in any_of)."""
    conds = list(conds)
    return [cd[:4] + (n < len(conds) - 1,) + tuple(cd[5:]) for n, cd in enumerate(conds)]
MELEE = KW('WeapTypeSword', 'WeapTypeWarAxe', 'WeapTypeMace', 'WeapTypeDagger',
           'WeapTypeGreatsword', 'WeapTypeBattleaxe', 'WeapTypeWarhammer')
TWO_HANDED = KW('WeapTypeGreatsword', 'WeapTypeBattleaxe', 'WeapTypeWarhammer')
BOW = KW('WeapTypeBow')
UNARMED = [c('GetEquippedItemType', 0, '==', 0), c('GetEquippedItemType', 1, '==', 0)]  # both hands empty
DAMAGE_SPELL = any_of('SpellHasKeyword', ['MagicDamageFire', 'MagicDamageFrost', 'MagicDamageShock'])
DAMAGE_EFFECT = KW('MagicDamageFire', 'MagicDamageFrost', 'MagicDamageShock')
SCHOOL = lambda s: any_of('SpellHasCastingPerk', [s + p for p in ('Novice00', 'Apprentice25', 'Adept50',
                                                               'Expert75', 'Master100')])
# Dragon breath: in "incoming spell" the second tab is the SPELL, so GetIsID must name spells, not
# their magic effects (SSEEdit flagged the effect version in 0.4.0, and it could never match).
# Every Skyrim.esm spell that uses a dragon fire/frost breath or ball effect (Dragonrend is not breath).
DRAGON_BREATH_SPELLS = (['VoiceDragonFire%02d' % i for i in range(1, 6)] +
                        ['VoiceDragonFrost%02d' % i for i in range(1, 6)] +
                        ['VoiceDragonFireBall%02d' % i for i in range(1, 6)] +
                        ['VoiceDragonFrostBall%02d' % i for i in range(1, 6)] +
                        ['L_VoiceDragonFire01', 'L_VoiceDragonFrost01', 'L_VoiceDragonFireBall01',
                         'L_VoiceDragonFrostBall01'])
DRAGON_BREATH = or_all(any_of('GetIsID', DRAGON_BREATH_SPELLS) + [kind('dragon_breath')])   # + any mod's (0.37.0)
SPEECH, = (17,)
MALE, FEMALE = 0, 1

def damage_to(pct, target):
    """+pct% weapon, unarmed and damage-spell damage against targets matching `target`."""
    return [E('attack_damage', up(pct), t2=target),
            E('spell_magnitude', up(pct), t1=DAMAGE_SPELL, t2=target)]

def damage_from(pct, attacker):
    """pct% less weapon damage from attackers matching `attacker` (Skyrim can't tell who cast a spell)."""
    return [E('incoming_damage', down(pct), t1=attacker)]

def prices(pct, merchant=(), sell=None):
    """You buy pct% cheaper and sell pct% (or `sell`%) higher."""
    return [E('buy_price', down(pct), t1=merchant), E('sell_price', up(pct if sell is None else sell), t1=merchant)]

def sex_pairs(make, same):
    """Entries for 'the opposite sex' / 'the same sex': one per (your sex, their sex) pair."""
    out = []
    for me in (MALE, FEMALE):
        them = me if same else 1 - me
        out += make([c('GetIsSex', me)], [c('GetIsSex', them)])
    return out

def damage_to_sex(pct, same):
    return sex_pairs(lambda mine, theirs: [
        E('attack_damage', up(pct), t0=mine, t2=theirs),
        E('spell_magnitude', up(pct), t0=mine, t1=DAMAGE_SPELL, t2=theirs)], same)

TWILIGHT = [[c('GetCurrentTime', 0, '>=', 5), c('GetCurrentTime', 0, '<', 7)],
            [c('GetCurrentTime', 0, '>=', 18), c('GetCurrentTime', 0, '<', 20)]]

# The Vampire Lord's melee hits cast this on the target (vanilla absorb effects, 2 points each).
HIT_SPELLS = {'WAY_SpVampireLordDrain': ('Vampiric Drain', [('EnchAbsorbHealthFFContact', 2),
                                                            ('EnchAbsorbStaminaFFContact', 2),
                                                            ('EnchAbsorbMagickaFFContact', 2)])}

# option id -> (carrier effect name, Active Effects text, [perk entries])
PERKS = {
    'creature_dragon': ('Dragonfire', T('Fire spells you cast are {creature_dragon.fire_spells}% stronger.'),
        [E('spell_magnitude', up(N('creature_dragon.fire_spells')), t1=any_of('SpellHasKeyword', ['MagicDamageFire']))]),
    'creature_frost_dragon': ('Dragonfrost', T('Frost spells you cast are {creature_frost_dragon.frost_spells}% stronger.'),
        [E('spell_magnitude', up(N('creature_frost_dragon.frost_spells')), t1=any_of('SpellHasKeyword', ['MagicDamageFrost']))]),
    'creature_dragon_priest': ('Voice of the Priests', T('Your shouts are {creature_dragon_priest.shouts}% stronger.'),
        [E('spell_magnitude', up(N('creature_dragon_priest.shouts')), t1=any_of('SpellHasKeyword', ['MagicShout']))]),
    'creature_daedroth': ('Daedroth Fists', T('Unarmed attacks deal {creature_daedroth.unarmed}% more damage.'),
        [E('attack_damage', up(N('creature_daedroth.unarmed')), t0=UNARMED)]),
    'creature_xivilai': ('Xivilai Fury', T('Melee weapons deal {creature_xivilai.melee}% more damage.'),
        [E('attack_damage', up(N('creature_xivilai.melee')), t1=MELEE)]),
    'creature_winged_twilight': ('Twilight Wings', T('Bows deal {creature_winged_twilight.bows}% more damage, and you '
        'take {creature_winged_twilight.fall_damage}% less fall damage.'),
        [E('attack_damage', up(N('creature_winged_twilight.bows')), t1=BOW),
         E('fall_damage', down(N('creature_winged_twilight.fall_damage')))]),
    'creature_golden_saint_aureal': ('Aureal Presence',
        T('Intimidation is {creature_golden_saint_aureal.intimidation}% easier, and you deal '
          '{creature_golden_saint_aureal.opposite_sex}% more damage to the opposite sex.'),
        [E('intimidation', up(N('creature_golden_saint_aureal.intimidation')))] +
        damage_to_sex(N('creature_golden_saint_aureal.opposite_sex'), same=False)),
    'creature_dark_seducer_mazken': ('Mazken Charm', T('Persuasion is {creature_dark_seducer_mazken.persuade}% easier, '
        'and you deal {creature_dark_seducer_mazken.same_sex}% more damage to the same sex.'),
        damage_to_sex(N('creature_dark_seducer_mazken.same_sex'), same=True)),
    'creature_werewolf': ('Werewolf Claws', T('Unarmed attacks deal {creature_werewolf.unarmed}% more damage.'),
        [E('attack_damage', up(N('creature_werewolf.unarmed')), t0=UNARMED)]),
    'creature_vampire_lord': ('Vampiric Strikes',
        'Your melee hits drain 2 health, stamina and magicka from the target to you.',
        [E('hit_spell', 'WAY_SpVampireLordDrain', func='spell', t1=MELEE),
         E('hit_spell', 'WAY_SpVampireLordDrain', func='spell', t0=UNARMED)]),
    'creature_werebear': ('Werebear Hide', T('You take {creature_werebear.damage_taken}% less damage from weapons and '
        'damaging spells.'),
        [E('incoming_damage', down(N('creature_werebear.damage_taken'))),
         E('incoming_spell', down(N('creature_werebear.damage_taken')), t1=DAMAGE_EFFECT)]),
    'creature_giant': ('Giant Strength', T('Power attacks deal {creature_giant.power_attacks}% more damage.'),
        [E('power_attack_damage', up(N('creature_giant.power_attacks')))]),
    'creature_troll': ('Troll Strength', T('Melee attacks, armed or unarmed, deal {creature_troll.melee}% more damage.'),
        [E('attack_damage', up(N('creature_troll.melee')), t1=MELEE),
         E('attack_damage', up(N('creature_troll.melee')), t0=UNARMED)]),
    'divine_akatosh': ("Akatosh's Ward", T('You take {divine_akatosh.dragon_damage_taken}% less damage from dragons, '
        'including their breath.'),
        damage_from(N('divine_akatosh.dragon_damage_taken'), KW('ActorTypeDragon')) +
        [E('incoming_spell', down(N('divine_akatosh.dragon_damage_taken')), t1=DRAGON_BREATH)]),
    'divine_dibella': ("Dibella's Voice", T('Speech improves {divine_dibella.speech_xp}% faster, and persuasion is '
        '{divine_dibella.persuade}% easier.'),
        [E('skill_use', up(N('divine_dibella.speech_xp')), t0=[c('IsAdvanceSkill', SPEECH)])]),
    'divine_mara': ("Mara's Mercy",
        T('Restoration spells are {divine_mara.restoration_power}% stronger and cost {divine_mara.restoration_cost}% '
          'less, and persuading the opposite sex is {divine_mara.persuade}% easier.'),
        [E('spell_magnitude', up(N('divine_mara.restoration_power')), t1=SCHOOL('Restoration')),
         E('spell_cost', down(N('divine_mara.restoration_cost')), t1=SCHOOL('Restoration'))]),
    'divine_stendarr': ("Stendarr's Shield", T('You block {divine_stendarr.block}% more damage and deal '
        '{divine_stendarr.daedra_damage}% more damage to daedra.'),
        [E('block', up(N('divine_stendarr.block')))] + damage_to(N('divine_stendarr.daedra_damage'), KW('ActorTypeDaedra'))),
    'divine_talos': ("Talos' Voice", T('Your shouts are {divine_talos.shouts}% stronger, and each shout has a '
        '{divine_talos.ghost_chance}% chance to call a Nord ghost warrior in Ancient Nord armor to fight beside you '
        'for 30 seconds.'),
        [E('spell_magnitude', up(N('divine_talos.shouts')), t1=any_of('SpellHasKeyword', ['MagicShout']))]),
    'divine_zenithar': ("Zenithar's Trade", T('You buy {divine_zenithar.buy}% cheaper and sell {divine_zenithar.sell}% '
        'higher.'), prices(N('divine_zenithar.buy'), sell=N('divine_zenithar.sell'))),
    'daedric_azura': ("Azura's Twilight", T('You deal {daedric_azura.twilight_damage}% more damage from 5 to 7 am and '
        '6 to 8 pm, and killing an animal recharges your equipped enchanted weapons by {daedric_azura.recharge}%.'),
        [e for t in TWILIGHT for e in (E('attack_damage', up(N('daedric_azura.twilight_damage')), t0=t),
                                       E('spell_magnitude', up(N('daedric_azura.twilight_damage')), t0=t,
                                         t1=DAMAGE_SPELL))]),
    'daedric_boethiah': ("Boethiah's Command", T('Persuasion and intimidation are {daedric_boethiah.persuade}% easier, '
        'and every person you kill trains the weapon or magic skill you killed them with.'),
        [E('intimidation', up(N('daedric_boethiah.persuade')))]),
    'daedric_clavicus_vile': ("Clavicus Vile's Bargain", T('Speech improves {daedric_clavicus_vile.speech_xp}% faster, '
        'and you buy {daedric_clavicus_vile.buy}% cheaper.'),
        [E('skill_use', up(N('daedric_clavicus_vile.speech_xp')), t0=[c('IsAdvanceSkill', SPEECH)]),
         E('buy_price', down(N('daedric_clavicus_vile.buy')))]),
    'daedric_hermaeus_mora': ("Hermaeus Mora's Lore", T('All skills improve {daedric_hermaeus_mora.skill_xp}% faster.'),
        [E('skill_use', up(N('daedric_hermaeus_mora.skill_xp')))]),
    'daedric_hircine': ("Hircine's Hunt", T('You deal {daedric_hircine.animal_damage}% more damage to animals and take '
        '{daedric_hircine.animal_damage_taken}% less from them.'),
        damage_to(N('daedric_hircine.animal_damage'), KW('ActorTypeAnimal')) +
        damage_from(N('daedric_hircine.animal_damage_taken'), KW('ActorTypeAnimal'))),
    # Bounty targets: the creator puts the target of any running Jarl bounty quest (BQ01-BQ04, alias
    # "Bounty") into WAY_BountyTargetFaction, since a perk can't look into another quest's aliases.
    'daedric_jyggalag': ("Jyggalag's Order", T('You deal {daedric_jyggalag.outlaw_damage}% more damage to bandits, the '
        'Forsworn and bounty targets.'),
        damage_to(N('daedric_jyggalag.outlaw_damage'),
                  any_of('GetInFaction', ['BanditFaction', 'ForswornFaction', 'WAY_BountyTargetFaction']))),
    'daedric_malacath': ("Malacath's Might", T('Power attacks deal {daedric_malacath.power_attacks}% more damage and '
        'cost {daedric_malacath.power_attack_cost}% less stamina.'),
        [E('power_attack_damage', up(N('daedric_malacath.power_attacks'))),
         E('power_attack_stamina', down(N('daedric_malacath.power_attack_cost')))]),
    'daedric_mehrunes_dagon': ("Dagon's Ruin",
        T('Destruction spells are {daedric_mehrunes_dagon.destruction}% stronger, and two-handed power attacks deal '
          '{daedric_mehrunes_dagon.two_handed_power}% more damage.'),
        [E('spell_magnitude', up(N('daedric_mehrunes_dagon.destruction')), t1=SCHOOL('Destruction')),
         E('power_attack_damage', up(N('daedric_mehrunes_dagon.two_handed_power')), t1=TWO_HANDED)]),
    'daedric_mephala': ("Mephala's Venom", T('Poisons you make are {daedric_mephala.poison_strength}% stronger, and '
        'poisons last {daedric_mephala.poison_duration}% longer.'),
        [E('alchemy', up(N('daedric_mephala.poison_strength')),
           t0=[(501, 'MagicAlchHarmful', '==', 1.0, False), (500, 0, '==', 1.0, False)]),
         E('spell_duration', up(N('daedric_mephala.poison_duration')), t1=any_of('SpellHasKeyword', ['MagicAlchHarmful']))]),
    'daedric_meridia': ("Meridia's Light", T('You deal {daedric_meridia.undead_damage}% more damage to the undead and '
        'take {daedric_meridia.undead_damage_taken}% less from them.'),
        damage_to(N('daedric_meridia.undead_damage'), KW('ActorTypeUndead')) +
        damage_from(N('daedric_meridia.undead_damage_taken'), KW('ActorTypeUndead'))),
    'daedric_molag_bal': ("Molag Bal's Dominion", T('Intimidation is {daedric_molag_bal.intimidation}% easier, and '
        'enemies you kill are soul trapped if you carry an empty soul gem big enough for them.'),
        [E('intimidation', up(N('daedric_molag_bal.intimidation')))]),
    'daedric_nocturnal': ("Nocturnal's Shadow", T('Pickpocketing is {daedric_nocturnal.thief}% easier, and locks are '
        '{daedric_nocturnal.thief}% easier to pick.'),
        [E('pickpocket', N('daedric_nocturnal.thief'), func='add'), E('lockpick', up(N('daedric_nocturnal.thief')))]),
    'birth_a_bad_home': ('Hard Lessons',
        T('You are {birth_a_bad_home.bonus}% harder to detect, light armor gives {birth_a_bad_home.bonus}% more '
          'protection, and you block {birth_a_bad_home.bonus}% more damage.'),
        [E('detection', N('birth_a_bad_home.bonus'), func='add'),
         E('armor_rating', up(N('birth_a_bad_home.bonus')), t1=KW('ArmorLight') + [c('HasKeyword', 'ArmorShield', value=0)]),
         E('block', up(N('birth_a_bad_home.bonus')))]),
    'birth_born_mid_battle': ('Battle-Born',
        T('Heavy armor gives {birth_born_mid_battle.bonus}% more protection, and melee weapons deal '
          '{birth_born_mid_battle.bonus}% more damage.'),
        [E('armor_rating', up(N('birth_born_mid_battle.bonus')),
           t1=KW('ArmorHeavy') + [c('HasKeyword', 'ArmorShield', value=0)]),
         E('attack_damage', up(N('birth_born_mid_battle.bonus')), t1=MELEE)]),
    'birth_born_in_a_library': ('Well-Spoken', T('You buy {birth_born_in_a_library.speech}% cheaper and sell '
        '{birth_born_in_a_library.speech}% higher.'), prices(N('birth_born_in_a_library.speech'))),
    'home_cyrodiil': ('Imperial Markets', T('You buy {home_cyrodiil.buy}% cheaper and sell {home_cyrodiil.sell}% higher.'),
        prices(N('home_cyrodiil.buy'), sell=N('home_cyrodiil.sell'))),
    'home_high_rock': ('High Rock Leathers', T('Light armor gives {home_high_rock.light_armor}% more protection.'),
        [E('armor_rating', up(N('home_high_rock.light_armor')),
           t1=KW('ArmorLight') + [c('HasKeyword', 'ArmorShield', value=0)])]),
    'home_hammerfell': ('Hammerfell Steel', T('Two-handed weapons deal {home_hammerfell.two_handed}% more damage.'),
        [E('attack_damage', up(N('home_hammerfell.two_handed')), t1=TWO_HANDED)]),
    'home_valenwood': ('Valenwood Hunter', T('You deal {home_valenwood.animal_damage}% more damage to animals.'),
        damage_to(N('home_valenwood.animal_damage'), KW('ActorTypeAnimal'))),
    'youth_market_guard_in_training': ('Guard Training', T('Armor weighs {youth_market_guard_in_training.armor_weight}% '
        'less, so it slows you down less.'),
        [E('armor_weight', down(N('youth_market_guard_in_training.armor_weight')))]),
    'youth_street_thief': ('Quick Hands', T('Pickpocketing is {youth_street_thief.pickpocket}% easier, and you find '
        '{youth_street_thief.gold}% more gold in containers.'),
        [E('pickpocket', N('youth_street_thief.pickpocket'), func='add')]),
    'youth_budding_alchemist': ('Budding Alchemist',
        T('Potions you make are {youth_budding_alchemist.potions}% stronger, and you find '
          '{youth_budding_alchemist.ingredients}% more ingredients in containers.'),
        [E('alchemy', up(N('youth_budding_alchemist.potions')))]),
    'youth_inspired_by_a_wizard': ("Wizard's Example", T('All spells cost {youth_inspired_by_a_wizard.spell_cost}% less, '
        'and you cast them {youth_inspired_by_a_wizard.cast_speed}% faster.'),
        [E('spell_cost', down(N('youth_inspired_by_a_wizard.spell_cost')))]),
    'youth_a_lord_s_helper': ("Courtly Manners", T('Persuasion and intimidation are {youth_a_lord_s_helper.persuade}% '
        'easier.'),
        [E('intimidation', up(N('youth_a_lord_s_helper.persuade')))]),
    'youth_saved_by_a_healer': ("Healer's Gift", T('Healing spells heal {youth_saved_by_a_healer.healing}% more and cost '
        '{youth_saved_by_a_healer.healing_cost}% less.'),
        [E('spell_magnitude', up(N('youth_saved_by_a_healer.healing')), t1=any_of('SpellHasKeyword', ['MagicRestoreHealth'])),
         E('spell_cost', down(N('youth_saved_by_a_healer.healing_cost')),
           t1=any_of('SpellHasKeyword', ['MagicRestoreHealth']))]),
    'youth_student_of_the_dwemer': ('Dwemer Studies',
        T('You improve weapons and armor {youth_student_of_the_dwemer.smithing}% better, and soul gems recharge weapons '
          '{youth_student_of_the_dwemer.recharge}% more.'),
        [E('smithing', up(N('youth_student_of_the_dwemer.smithing'))),
         E('soul_gem_recharge', up(N('youth_student_of_the_dwemer.recharge')))]),
    # family-tree races: the base plus generation bonuses; the number is set in game (multiplier 1 + total/100)
    'race_orsimer': ('Orsimer Craft', 'Heavy armor gives <mag>% more protection, and smithing improvements are <mag>% better.',
        [E('armor_rating', up(N('family_tree.race_base')), t1=KW('ArmorHeavy') + [c('HasKeyword', 'ArmorShield', value=0)]),
         E('smithing', up(N('family_tree.race_base')))]),
    'race_khajiit': ('Khajiit Claws', 'Unarmed attacks deal <mag>% more damage.',
        [E('attack_damage', up(N('family_tree.race_base')), t0=UNARMED)]),
    # prejudice "No one" (Rusted-1's text): persuasion is a script (SCRIPTS); block, armor and healing are perks
    'prej_none': ('Fair-Minded', T('Persuasion is {prej_none.persuade}% easier, you block {prej_none.block}% more '
        'damage, armor gives {prej_none.armor}% more protection, and healing spells cost {prej_none.healing_cost}% less.'),
        [E('block', up(N('prej_none.block'))), E('armor_rating', up(N('prej_none.armor'))),
         E('spell_cost', down(N('prej_none.healing_cost')), t1=any_of('SpellHasKeyword', ['MagicRestoreHealth']))]),
}

# ---- attraction and prejudice: a people group = base numbers, a single race = doubled ---------
RACE_FORMS = {'nord': ['NordRace', 'NordRaceVampire'], 'imperial': ['ImperialRace', 'ImperialRaceVampire'],
              'breton': ['BretonRace', 'BretonRaceVampire'], 'redguard': ['RedguardRace', 'RedguardRaceVampire'],
              'orsimer': ['OrcRace', 'OrcRaceVampire'], 'dunmer': ['DarkElfRace', 'DarkElfRaceVampire'],
              'bosmer': ['WoodElfRace', 'WoodElfRaceVampire'], 'altmer': ['HighElfRace', 'HighElfRaceVampire'],
              'khajiit': ['KhajiitRace', 'KhajiitRaceVampire'], 'argonian': ['ArgonianRace', 'ArgonianRaceVampire']}
GROUPS = {'humans': ['nord', 'imperial', 'breton', 'redguard'], 'elves': ['orsimer', 'dunmer', 'bosmer', 'altmer'],
          'beasts': ['khajiit', 'argonian']}
WHO = {'humans': 'Humans', 'elves': 'Elves', 'beasts': 'Beastfolk', 'nord': 'Nords', 'imperial': 'Imperials',
       'breton': 'Bretons', 'redguard': 'Redguards', 'orsimer': 'Orsimer', 'dunmer': 'Dunmer', 'bosmer': 'Bosmer',
       'altmer': 'Altmer', 'khajiit': 'Khajiit', 'argonian': 'Argonians'}
# The numbers for a people group; build_options' option text uses the same table.
PREJ_BASE = {k: N('prejudice.' + k) for k in ('damage', 'taken', 'intimidate', 'trade')}
ATTR_BASE = {k: N('attraction.' + k) for k in ('persuade', 'prices')}   # persuasion: script (step 3), see SCRIPTS

for key in list(GROUPS) + list(RACE_FORMS):
    k = 1 if key in GROUPS else 2
    races = [f for r in GROUPS.get(key, [key]) for f in RACE_FORMS[r]]
    them = or_all(any_of('GetIsRace', races) + [kind(r) for r in GROUPS.get(key, [key])])   # + other mods' (0.37.0)
    n = {x: v * k for x, v in ATTR_BASE.items()}
    m = '*2' if k == 2 else ''
    PERKS['attr_' + key] = ('Fond of ' + WHO[key],
        T('Persuading %s is {attraction.persuade%s}%% easier, and you get {attraction.prices%s}%% better prices when '
          'trading with them.' % (WHO[key], m, m)), prices(n['prices'], them))
    n = {x: v * k for x, v in PREJ_BASE.items()}
    PERKS['prej_' + key] = ('Grudge against ' + WHO[key],
        T('You deal {prejudice.damage%s}%% more damage to %s and take {prejudice.taken%s}%% less weapon damage from them, '
          'and intimidating them is {prejudice.intimidate%s}%% easier. Persuading and trading with them are '
          '{prejudice.trade%s}%% harder.' % (m, WHO[key], m, m, m)),
        damage_to(n['damage'], them) + damage_from(n['taken'], them) +
        [E('intimidation', up(n['intimidate']), t1=them),
         E('buy_price', up(n['trade']), t1=them), E('sell_price', down(n['trade']), t1=them)])

# ==========================================================================================
# FEARS (Stage 3, Docs/Stage3_Fears_Spec.md). The penalty is the choice's ability + perk; it goes
# away when you overcome the fear (WAY_PlayerAlias removes the ability). Counting starts when the
# story is written; only the player's own kills count (decision 1). The order is the index the
# scripts use (WAY_PlayerAlias.Fear* arrays): never reorder, only append.
#   (key, option id, name in messages, overcome at, conquered at, needs "while fighting them"); the counts are
#   Tools/balance.json's <option id>.overcome / .conquer
# ==========================================================================================
FEARS = [(k, oid, name, N(oid + '.overcome'), N(oid + '.conquer'), fight) for k, oid, name, fight in [
    ('bandits',    'bad_the_bandit_raid',            'bandits',      True),
    ('falmer',     'bad_captured_by_the_falmer',     'the Falmer',   True),
    ('caves',      'bad_trapped_in_a_cave',          'caves',        False),  # caves/dungeons CLEARED
    ('spiders',    'bad_the_spider_in_your_stomach', 'spiders',      False),
    ('wolves',     'bad_wolves_took_your_sister',    'wolves',       True),
    ('bears',      'bad_the_bear_attack',            'bears',        False),
    ('daedra',     'bad_the_haunted_house',          'daedra',       False),
    ('vampires',   'bad_the_vampire_in_the_nursery', 'vampires',     False),
    ('werewolves', 'bad_the_werewolf_rampage',       'werewolves',   False),  # conquer = x3 (decision 5)
    ('magic',      'bad_the_melted_magician',        'magic users',  False),
    ('undead',     'bad_kidnapped_by_necromancers',  'the undead',   False),  # necromancers count 2
    ('forsworn',   'bad_the_forsworn_ambush',        'the Forsworn', True),
    ('thalmor',    'bad_the_thalmor_interrogation',  'the Thalmor',  True),   # Stage 8 (0.36.0): Rusted-1's numbers
]]
FEAR_INDEX = {f[0]: i for i, f in enumerate(FEARS)}
# MCM "Your fears" rows (end in a space: Papyrus pools strings case-insensitively).
FEAR_ROW = {
    'bandits': 'Bandits killed ', 'falmer': 'Falmer killed ', 'caves': 'Caves and dungeons cleared ',
    'spiders': 'Spiders killed ', 'wolves': 'Wolves killed ', 'bears': 'Bears killed ',
    'daedra': 'Daedra killed ', 'vampires': 'Vampires killed ', 'werewolves': 'Werewolves killed ',
    'magic': 'Magic users killed ', 'undead': 'Undead killed ', 'forsworn': 'Forsworn killed ',
    'thalmor': 'Thalmor killed ',
}
assert set(FEAR_ROW) == set(FEAR_INDEX)
# MCM testing tools (0.7.2): per fear, (button text, Skyrim.esm NPC to spawn, how many). Low-level or
# leveled enemies (Lvl...: they scale to the player). 'caves' has no enemy: its button goes to
# Swindler's Den (TEST_CAVE_CELL), a bandit camp that is also a cave you can clear.
FEAR_TEST = {
    'bandits':    ('Spawn 3 bandits ', 'EncBandit01Melee2HNordM', 3),
    'falmer':     ('Spawn 3 Falmer ', 'LvlFalmerMelee', 3),
    'caves':      ("Go to Swindler's Den ", None, 0),
    'spiders':    ('Spawn 3 frostbite spiders ', 'EncFrostbiteSpider', 3),
    'wolves':     ('Spawn 3 wolves ', 'EncWolf', 3),
    'bears':      ('Spawn a bear ', 'EncBear', 1),
    'daedra':     ('Spawn 2 flame atronachs ', 'EncAtronachFlame', 2),
    'vampires':   ('Spawn 2 vampires ', 'EncVampire00NordF', 2),
    'werewolves': ('Spawn a werewolf ', 'EncWerewolf01', 1),
    'magic':      ('Spawn 2 fire mages ', 'LvlWarlockFire', 2),
    'undead':     ('Spawn 3 skeletons ', 'EncSkeleton01Melee1H', 3),
    'forsworn':   ('Spawn 3 Forsworn ', 'EncForsworn01Melee1HBretonM04', 3),
    'thalmor':    ('Spawn 3 Thalmor ', 'EncThalmor01Melee1HM', 3),   # they attack (WAY_PlayerAlias.TestSpawnFor)
}
assert set(FEAR_TEST) == set(FEAR_INDEX)
TEST_CAVE_CELL = 'SwindlersDen01'
TEST_ADD = 5   # "Add 5 to the count"
def fight_global(key): return 'WAY_Fight_' + key
UNDERGROUND_GLOBAL = 'WAY_FearUnderground'
# What a kill counts as: (form type, Skyrim.esm editor id, how many kills it is). A Faction means
# "in it", a Race "is it", a Keyword "has it". 'caves' (Dungeons Cleared) and 'magic' (see
# WAY_PlayerAlias.IsMagicUser: a person who casts Destruction or Conjuration, or a Hagraven) are
# checked by the script itself.
FEAR_MATCH = {
    'bandits':    [('FACT', 'BanditFaction', 1)],
    'falmer':     [('RACE', 'FalmerRace', 1), ('FACT', 'FalmerFaction', 1)],
    'spiders':    [('RACE', r, 1) for r in ('FrostbiteSpiderRace', 'FrostbiteSpiderRaceLarge', 'FrostbiteSpiderRaceGiant')],
    'wolves':     [('RACE', 'WolfRace', 1)],
    'bears':      [('RACE', r, 1) for r in ('BearBrownRace', 'BearBlackRace', 'BearSnowRace')],
    'daedra':     [('KYWD', 'ActorTypeDaedra', 1)],
    'vampires':   [('KYWD', 'Vampire', 1), ('FACT', 'VampireFaction', 1)],   # the keyword covers Vampire Lords
    'werewolves': [('RACE', 'WerewolfBeastRace', 1)],
    'undead':     [('KYWD', 'ActorTypeUndead', 1), ('FACT', 'NecromancerFaction', 2)],
    'forsworn':   [('FACT', 'ForswornFaction', 1)],
    # Stage 8: the Thalmor (soldiers, wizards, justiciars, the Embassy, Ondolemar, Elenwen) and the College's
    # Thalmor (Ancano, Estormo). Not their prisoners.
    'thalmor':    [('FACT', 'ThalmorFaction', 1), ('FACT', 'MGThalmorFaction', 1)],
}
# DLC races (always loaded in Skyrim SE, but not masters of the plugin): looked up by the script.
FEAR_DLC = [('falmer', 'Dawnguard.esm', 0x01AACC, 1),        # FalmerFrozenVampRace
            ('werewolves', 'Dragonborn.esm', 0x01E17B, 1)]   # DLC2WerebearBeastRace
MAGIC_SCHOOLS = ['Destruction', 'Conjuration']                # necromancy is Conjuration
# "In caves or underground": indoors, in a location with one of these keywords.
UNDERGROUND = ['LocTypeDungeon', 'LocTypeMine', 'LocTypeDraugrCrypt', 'LocTypeFalmerHive',
               'LocTypeDwarvenAutomatons', 'LocTypeAnimalDen', 'LocTypeWarlockLair']
BANDIT_CAMP = 'LocTypeBanditCamp'
BANDIT_LOOT_CUT = 50     # % of what you take from bandit bodies and bandit-camp containers
# Only these kinds of loot are cut, so a quest item (a note, a key, a named weapon) is never taken.
# Gems are MiscObjects with this keyword.
GEM_KEYWORD = 'VendorItemGem'
BEAR_PARTS = ['BearClaws', 'BearPelt', 'BearCavePelt', 'BearSnowPelt']
DAEDRA_SUMMON_KEYWORDS = ['MagicSummonFire', 'MagicSummonFrost', 'MagicSummonShock']  # atronachs, Dremora Lord
EFFECT_CONDITIONS['underground'] = [c('IsInInterior'), c('GetGlobalValue', UNDERGROUND_GLOBAL)]
for _f in FEARS:
    if _f[5]:
        EFFECT_CONDITIONS['fight_' + _f[0]] = [c('GetGlobalValue', fight_global(_f[0]))]

BANDITS = [c('GetInFaction', 'BanditFaction')]
SPIDER_RACES = ['FrostbiteSpiderRace', 'FrostbiteSpiderRaceLarge', 'FrostbiteSpiderRaceGiant']
BEAR_RACES = ['BearBrownRace', 'BearBlackRace', 'BearSnowRace']
# 0.37.0: each also matches the DLC's and other mods' races of that kind (KIND_KEYWORD)
FALMER = or_all([c('GetIsRace', 'FalmerRace'), kind('falmer')])
SPIDERS = or_all(any_of('GetIsRace', SPIDER_RACES) + [kind('spider')])
WOLVES = or_all([c('GetIsRace', 'WolfRace'), kind('wolf')])
BEARS = or_all(any_of('GetIsRace', BEAR_RACES) + [kind('bear')])
DAEDRA = KW('ActorTypeDaedra')
VAMPIRES = [c('HasKeyword', 'Vampire', OR=True), c('GetInFaction', 'VampireFaction')]
WEREWOLVES = or_all([c('GetIsRace', 'WerewolfBeastRace'), kind('werewolf')])   # werebears too (0.37.0)
UNDEAD = KW('ActorTypeUndead')
FORSWORN = [c('GetInFaction', 'ForswornFaction')]
THALMOR = any_of('GetInFaction', ['ThalmorFaction', 'MGThalmorFaction'])
# "incoming spell": the second tab is the SPELL (see DRAGON_BREATH)
FALMER_POISON_SPELLS = ['crFalmerPoisonedWeapon%02d' % i for i in range(1, 6)]
SPIDER_VENOM_SPELLS = ['crSpider%02dPoison%s' % (i, k) for i in range(1, 4) for k in ('Bite', 'Spit')]
FALMER_POISON = or_all(any_of('GetIsID', FALMER_POISON_SPELLS) + [kind('falmer_poison')])
SPIDER_VENOM = or_all(any_of('GetIsID', SPIDER_VENOM_SPELLS) + [kind('spider_venom')])

def hurt_more(pct, attacker):
    # pct% more weapon damage from attackers matching `attacker`
    return [E('incoming_damage', up(pct), t1=attacker)]

def deal_less(pct, target):
    # pct% less weapon, unarmed and damage-spell damage against targets matching `target`
    return [E('attack_damage', down(pct), t2=target),
            E('spell_magnitude', down(pct), t1=DAMAGE_SPELL, t2=target)]

PERKS.update({
    'bad_the_bandit_raid': ('Fear of Bandits', T('You take {bad_the_bandit_raid.damage_taken}% more damage from bandits, '
        'and you take only half of the gold, gems, potions, ingredients and arrows you find on their bodies and in '
        'their camps. Kill {bad_the_bandit_raid.overcome} bandits to overcome it.'),
        hurt_more(N('bad_the_bandit_raid.damage_taken'), BANDITS)),
    'bad_captured_by_the_falmer': ('Fear of the Falmer', T('Falmer poisons hurt you {bad_captured_by_the_falmer.poison_taken}% '
        'more, and while you fight the Falmer you have 20 less Stamina and Magicka. Kill '
        '{bad_captured_by_the_falmer.overcome} Falmer to overcome it.'),
        [E('incoming_spell', up(N('bad_captured_by_the_falmer.poison_taken')), t1=FALMER_POISON)]),
    'bad_the_spider_in_your_stomach': ('Fear of Spiders', T('You take {bad_the_spider_in_your_stomach.damage_taken}% more '
        'damage from spiders, and their venom is {bad_the_spider_in_your_stomach.venom}% stronger on you. Kill '
        '{bad_the_spider_in_your_stomach.overcome} spiders to overcome it.'),
        hurt_more(N('bad_the_spider_in_your_stomach.damage_taken'), SPIDERS) +
        [E('incoming_spell', up(N('bad_the_spider_in_your_stomach.venom')), t1=SPIDER_VENOM)]),
    'bad_wolves_took_your_sister': ('Fear of Wolves', T('You deal {bad_wolves_took_your_sister.damage_dealt}% less damage '
        'to wolves, and while you fight them you have 15 less Stamina. Kill {bad_wolves_took_your_sister.overcome} '
        'wolves to overcome it.'), deal_less(N('bad_wolves_took_your_sister.damage_dealt'), WOLVES)),
    'bad_the_bear_attack': ('Fear of Bears', T("You take {bad_the_bear_attack.damage_taken}% more damage from bears, and "
        "you can't bring yourself to take their pelts or claws. Kill {bad_the_bear_attack.overcome} bears to overcome it."),
        hurt_more(N('bad_the_bear_attack.damage_taken'), BEARS)),
    'bad_the_haunted_house': ('Fear of Daedra', T("You deal {bad_the_haunted_house.damage_dealt}% less damage to daedra, "
        "and you can't bring yourself to summon them. Kill {bad_the_haunted_house.overcome} daedra to overcome it."),
        deal_less(N('bad_the_haunted_house.damage_dealt'), DAEDRA)),
    'bad_the_vampire_in_the_nursery': ('Fear of Vampires', T('You deal {bad_the_vampire_in_the_nursery.damage_dealt}% less '
        'damage to vampires and take {bad_the_vampire_in_the_nursery.damage_taken}% more from them. Kill '
        '{bad_the_vampire_in_the_nursery.overcome} vampires to overcome it.'),
        deal_less(N('bad_the_vampire_in_the_nursery.damage_dealt'), VAMPIRES) +
        hurt_more(N('bad_the_vampire_in_the_nursery.damage_taken'), VAMPIRES)),
    'bad_the_werewolf_rampage': ('Fear of Werewolves', T('You deal {bad_the_werewolf_rampage.damage_dealt}% less damage to '
        'werewolves and take {bad_the_werewolf_rampage.damage_taken}% more from them. Kill '
        '{bad_the_werewolf_rampage.overcome} werewolves to overcome it.'),
        deal_less(N('bad_the_werewolf_rampage.damage_dealt'), WEREWOLVES) +
        hurt_more(N('bad_the_werewolf_rampage.damage_taken'), WEREWOLVES)),
    'bad_the_melted_magician': ('Fear of Magic', T('You have 10 less Magicka, and spells cost you '
        '{bad_the_melted_magician.spell_cost}% more. Kill {bad_the_melted_magician.overcome} people who fight with magic '
        'to overcome it.'), [E('spell_cost', up(N('bad_the_melted_magician.spell_cost')))]),
    'bad_kidnapped_by_necromancers': ('Fear of the Undead', T("You deal {bad_kidnapped_by_necromancers.damage_dealt}% less "
        "damage to the undead, and you can't bring yourself to fill soul gems. Kill {bad_kidnapped_by_necromancers.overcome} "
        "undead to overcome it (necromancers count twice)."),
        deal_less(N('bad_kidnapped_by_necromancers.damage_dealt'), UNDEAD)),
    'bad_the_forsworn_ambush': ('Fear of the Forsworn', T('You take {bad_the_forsworn_ambush.damage_taken}% more damage '
        'from the Forsworn and deal {bad_the_forsworn_ambush.damage_dealt}% less to them. Kill '
        '{bad_the_forsworn_ambush.overcome} Forsworn to overcome it.'),
        hurt_more(N('bad_the_forsworn_ambush.damage_taken'), FORSWORN) +
        deal_less(N('bad_the_forsworn_ambush.damage_dealt'), FORSWORN)),
    # Stage 8 (0.36.0). A perk can't tell who cast a spell at you, so their spells: damage spells while you fight
    # the Thalmor (the fight global).
    'bad_the_thalmor_interrogation': ('Fear of the Thalmor', T('You take {bad_the_thalmor_interrogation.damage_taken}% '
        'more damage from the Thalmor, and while you fight them you move {bad_the_thalmor_interrogation.speed}% slower '
        'and damage spells hurt you {bad_the_thalmor_interrogation.damage_taken}% more. Kill '
        '{bad_the_thalmor_interrogation.overcome} Thalmor to overcome it.'),
        hurt_more(N('bad_the_thalmor_interrogation.damage_taken'), THALMOR) +
        [E('incoming_spell', up(N('bad_the_thalmor_interrogation.damage_taken')),
           t0=[c('GetGlobalValue', fight_global('thalmor'))], t1=DAMAGE_EFFECT)]),
})

# ==========================================================================================
# SCRIPTS (step 3): bonuses Skyrim can't do with a perk. WAY_PlayerAlias runs them; the creator
# hands it these numbers when the story is written (options.json "type": "script").
#   persuade     the four speech-check difficulties (SpeechEasy..VeryHard, the globals vanilla's
#                Persuasion perk lowers by 30%) are lowered by the total % while you talk to a
#                matching person, then put back. Negative = harder (prejudice).
#                who: None = anyone, 'opposite_sex', or a list of races (attraction / prejudice)
#   gold / ingredients / scrolls   % more of them when you take them from a container or a body
#                (never while trading). A fraction becomes a chance: 5% of 30 gold = 1, plus a 50%
#                chance of 1 more.
#   books        a skill book you read for the first time also gives this % of a level
#   kill_xp      each person (ActorTypeNPC) you kill gives this % of a level to the skill you used
#   recharge     each animal you kill recharges your equipped enchanted weapons by this % of a full charge
#   soul_trap    enemies you kill are soul trapped (vanilla TrapSoul) + Conjuration XP like casting Soul Trap
#   drinks       every drink (food that uses the drinking sound) works twice
#   animals_ignore  wild animals are calmed (Kyne's Peace's calm effect) unless you attacked them
#   cast_speed   spells cast from your hands charge this % faster (the SKSE plugin WhoAreYou.dll, 0.5.0)
#   talos_ghost  each shout has this % chance to place a Nord ghost warrior (WAY_TalosGhost) for
#                SUMMON_SECONDS; one at a time (Docs/Stage2_Powers_Spec.md, 0.6.0)
# The numbers marked "picked" were not in the design; Rusted-1 approved them (2026-12-05).
# ==========================================================================================
SCRIPTS = {
    'creature_dark_seducer_mazken': [('persuade', N('creature_dark_seducer_mazken.persuade'), None)],
    'divine_dibella':           [('persuade', N('divine_dibella.persuade'), None)],
    'divine_kynareth':          [('animals_ignore', 1, None)],
    'divine_mara':              [('persuade', N('divine_mara.persuade'), 'opposite_sex')],
    'creature_hagraven':        [('cast_speed', N('creature_hagraven.cast_speed'), None)],
    'daedric_azura':            [('recharge', N('daedric_azura.recharge'), None)],
    'daedric_boethiah':         [('persuade', N('daedric_boethiah.persuade'), None),
                                 ('kill_xp', 3, None)],   # % of a level: picked (not shown: "a little experience", so not in balance.json)
    'daedric_molag_bal':        [('soul_trap', 1, None)],
    'daedric_sanguine':         [('persuade', N('daedric_sanguine.persuade'), 'opposite_sex'), ('drinks', 1, None)],
    'youth_street_thief':       [('gold', N('youth_street_thief.gold'), None)],                # "slightly more": picked
    'youth_budding_alchemist':  [('ingredients', N('youth_budding_alchemist.ingredients'), None)],   # picked
    'youth_minor_clerk':        [('books', N('youth_minor_clerk.book_xp'), None),
                                 ('scrolls', N('youth_minor_clerk.scrolls'), None)],      # both picked
    'youth_a_lord_s_helper':    [('persuade', N('youth_a_lord_s_helper.persuade'), None)],
    'youth_inspired_by_a_wizard': [('cast_speed', N('youth_inspired_by_a_wizard.cast_speed'), None)],
    'divine_talos':             [('talos_ghost', N('divine_talos.ghost_chance'), None)],      # 10%: Rusted-1, 2026-12-05
    'prej_none':                [('persuade', N('prej_none.persuade'), None)],
}
# ==========================================================================================
# CONQUERED PERKS (Stage 3 step 2, Docs/Stage3_Fears_Spec.md "Conquered perks: now / later"). When a
# fear's count reaches its Conquered number, WAY_PlayerAlias.Conquer adds the fear's Conquered
# ability (never the creator, so they are not in options.json). Only the "now" parts are here; the
# "later" ones come in Stage 5. Wolves, bears and werewolves have only "later" parts: no ability yet,
# just the notification.
#   fear key -> (ability name, [(effect key, number[, condition])], carrier name, text,
#                [perk entries], status of the fear option once this is in)
# Confirmed by Rusted-1 (2026-12-06): bandit camp chests hold 50% more gold and gems (the cut was 50%);
# "summoning spells 15% cheaper" means the daedra ones; frostbite venom 3x stronger waits for the
# venom bottles (harvesting, Stage 5).
# ==========================================================================================
PLAYER = 0x14                 # the player's reference (Skyrim.esm), for GetDistance
SNEAK_FAR = 105               # 1.5 meters in game units (1 m is about 70); was 3 m (Rusted-1, 2026-12-06)
# 0.37.0: daedra summons by what they summon (WhoAreYou.dll), not by vanilla's fire/frost/shock keywords, which
# mods also put on undead (the CC staves' draugr) and leave off daedra (Seekers, Golden Saints, Lurkers)
SUMMON_DAEDRA = [kind('summon_daedra', 'SpellHasKeyword')]
SUMMON_UNDEAD = or_all([c('SpellHasKeyword', 'MagicSummonUndead'),   # raising and summoning (as Twin Souls)
                        kind('summon_undead', 'SpellHasKeyword')])
CONQUER_BANDIT_BONUS = N('bad_the_bandit_raid.conq_chest_gold')   # % more gold and gems in bandit-camp containers (WhoAreYou.dll)
CONQUER_UNDEAD_CAST = 100     # % faster casting of undead summoning spells: "2x as fast" (WhoAreYou.dll)
CONQUERED = {
    'bandits': ('Conquered: Bandits', [('boost_speed', N('bad_the_bandit_raid.conq_speed'), 'fight_bandits')],
        'Bandits Conquered',
        T('While you fight bandits you move {bad_the_bandit_raid.conq_speed}% faster and deal '
          '{bad_the_bandit_raid.conq_damage}% more damage to them, and the first time you open a chest in a bandit camp '
          'it holds {bad_the_bandit_raid.conq_chest_gold}% more gold and gems. When you kill a bandit, there is a '
          '{bad_the_bandit_raid.conq_flee_chance}% chance another bandit fighting you flees for 15 seconds.'),
        damage_to(N('bad_the_bandit_raid.conq_damage'), BANDITS), 'all'),
    'falmer': ('Conquered: The Falmer', [], 'The Falmer Conquered',
        T("The Falmer can't detect you while you sneak more than 1.5 meters away from them. You deal "
          '{bad_captured_by_the_falmer.conq_damage}% more damage to them, and their poisons hurt you '
          '{bad_captured_by_the_falmer.conq_poison}% less. For 5 seconds after you hit a Falmer, the Falmer '
          "can't detect you at all while you sneak."),
        damage_to(N('bad_captured_by_the_falmer.conq_damage'), FALMER) +
        [E('incoming_spell', down(N('bad_captured_by_the_falmer.conq_poison')), t1=FALMER_POISON),
         E('detection', 100, func='add', t0=[c('IsSneaking')],
           t1=FALMER + [c('GetDistance', PLAYER, '>', SNEAK_FAR)]),
         # Stage 5e (0.30.0): any distance, while WAY_ChainAuras holds the global up
         E('detection', 1000, func='add', t0=[c('IsSneaking'), c('GetGlobalValue', 'WAY_FalmerHiddenGlobal')],
           t1=FALMER)], 'all'),
    'caves': ('Conquered: Caves', [('boost_speed', N('bad_trapped_in_a_cave.conq_speed'), 'underground'),
                                   ('boost_stamina', 20, 'underground'),
                                   ('boost_magicka', 20, 'underground')], 'Caves Conquered',
        T('In caves and dungeons you move {bad_trapped_in_a_cave.conq_speed}% faster and have 20 more Stamina and '
          'Magicka.'), [], 'all'),
    'spiders': ('Conquered: Spiders', [('aura_stomp', 5)], 'Spiders Conquered',   # 5 feet: 1.5 m (Stage 5a)
        T("Frostbite spider venom can't hurt you, and you take {bad_the_spider_in_your_stomach.conq_damage_taken}% less "
          'damage from spiders. Small frostbite spiders that come at you and get within 1.5 meters are stepped on and '
          'die at once. Dead frostbite spiders carry up to five bottles of Frostbite Venom, and Frostbite Venom on your '
          'weapon is three times as strong.'),
        damage_from(N('bad_the_spider_in_your_stomach.conq_damage_taken'), SPIDERS) +
        [E('incoming_spell', 0.0, t1=SPIDER_VENOM)], 'all'),
    'daedra': ('Conquered: Daedra', [], 'Daedra Conquered',
        T('You can summon one more daedra, you deal {bad_the_haunted_house.conq_damage}% more damage to daedra, and '
          'daedra summoning spells cost {bad_the_haunted_house.conq_summon_cost}% less. Your summons take '
          '{bad_the_haunted_house.conq_summon_damage_taken}% less damage and move {bad_the_haunted_house.conq_summon_speed}% '
          'faster. When one of your summons kills an enemy, a weak Dremora warrior appears where it fell and fights for '
          'you until it dies (at most 3 at once; each leaves after 2 minutes out of combat).'),
        damage_to(N('bad_the_haunted_house.conq_damage'), DAEDRA) +
        [E('summon_count', 1, func='add', t1=SUMMON_DAEDRA, prio=1),
         E('spell_cost', down(N('bad_the_haunted_house.conq_summon_cost')), t1=SUMMON_DAEDRA)], 'all'),
    'vampires': ('Conquered: Vampires', [], 'Vampires Conquered',
        T('You deal {bad_the_vampire_in_the_nursery.conq_damage}% more damage to vampires. Every hit you land on a '
          'vampire gives it Burning Sun: 5 sun damage a second for 10 seconds. When you kill one, there is a '
          '{bad_the_vampire_in_the_nursery.conq_explode_chance}% chance it explodes, dealing 150 sun damage to hostile '
          'undead within 5 meters and giving them Burning Sun.'),
        damage_to(N('bad_the_vampire_in_the_nursery.conq_damage'), VAMPIRES), 'all'),
    'magic': ('Conquered: Magic', [('boost_magicka', 20)], 'Magic Conquered',
        T('You have 20 more Magicka, and your spells are {bad_the_melted_magician.conq_spells}% stronger and cost '
          '{bad_the_melted_magician.conq_spell_cost}% less.'),
        [E('spell_magnitude', up(N('bad_the_melted_magician.conq_spells'))),
         E('spell_cost', down(N('bad_the_melted_magician.conq_spell_cost')))], 'all'),
    'undead': ('Conquered: The Undead', [], 'The Undead Conquered',
        T('You can raise or summon one more undead, and undead summoning spells cost '
          '{bad_kidnapped_by_necromancers.conq_summon_cost}% less and cast twice as fast. Your summons deal '
          '{bad_kidnapped_by_necromancers.conq_summon_damage}% more damage and take '
          '{bad_kidnapped_by_necromancers.conq_summon_damage_taken}% less. When your undead summons or raised dead '
          'kill a living enemy, it rises and fights for you for 30 seconds (at most 4 at once), and it can raise '
          'others the same way.'),
        [E('summon_count', 1, func='add', t1=SUMMON_UNDEAD, prio=1),
         E('spell_cost', down(N('bad_kidnapped_by_necromancers.conq_summon_cost')), t1=SUMMON_UNDEAD),
         # Stage 5b (0.27.0): the risen victims' own raise spell may have 8 more raised at once, so it never
         # sends away your own summons (the game checks the limit with the spell being cast)
         E('summon_count', 8, func='add', t1=[c('GetIsID', 'WAY_SpConqRise')], prio=2)], 'all'),
    'forsworn': ('Conquered: The Forsworn', [('boost_speed', N('bad_the_forsworn_ambush.conq_speed'), 'fight_forsworn')],
        'The Forsworn Conquered',
        T('While you fight the Forsworn you move {bad_the_forsworn_ambush.conq_speed}% faster. You deal '
          '{bad_the_forsworn_ambush.conq_damage}% more damage to them, take {bad_the_forsworn_ambush.conq_damage_taken}% '
          'less from them, and their armor protects them {bad_the_forsworn_ambush.conq_armor}% less. Each hit has a '
          '{bad_the_forsworn_ambush.conq_flee_chance}% chance to send the Forsworn you hit fleeing for 15 seconds.'),
        damage_to(N('bad_the_forsworn_ambush.conq_damage'), FORSWORN) +
        damage_from(N('bad_the_forsworn_ambush.conq_damage_taken'), FORSWORN) +
        [E('target_armor', down(N('bad_the_forsworn_ambush.conq_armor')), t2=FORSWORN)], 'all'),
    # Stage 8 (0.36.0): the gem and the Conjuration experience are WAY_PlayerAlias.ThalmorSoul
    'thalmor': ('Conquered: The Thalmor', [], 'The Thalmor Conquered',
        T('You deal {bad_the_thalmor_interrogation.conq_damage}% more damage to the Thalmor. Each Thalmor you kill gives '
          'you a filled black soul gem, as you deny them the afterlife they wish for, and Conjuration experience as if '
          'you had trapped their soul.'),
        damage_to(N('bad_the_thalmor_interrogation.conq_damage'), THALMOR), 'all'),
    # Stage 5 build 5c (0.28.0): friendly animals. "Beside you" = a friendly one of that kind fighting within 20 m
    # while you fight (WAY_ChainAuras' one-second timer sets the WAY_*BesideGlobal globals).
    'wolves': ('Conquered: Wolves', [('boost_speed', N('bad_wolves_took_your_sister.conq_speed'), 'wolves_beside')],
        'Wolves Conquered',
        T('Wild wolves are no longer hostile to you and help you when you fight near them. While a friendly wolf '
          'fights within 20 meters of you, you move {bad_wolves_took_your_sister.conq_speed}% faster and deal '
          '{bad_wolves_took_your_sister.conq_damage}% more damage.'),
        [E('attack_damage', up(N('bad_wolves_took_your_sister.conq_damage')),
           t0=[c('GetGlobalValue', 'WAY_WolvesBesideGlobal')]),
         E('spell_magnitude', up(N('bad_wolves_took_your_sister.conq_damage')),
           t0=[c('GetGlobalValue', 'WAY_WolvesBesideGlobal')], t1=DAMAGE_SPELL)], 'all'),
    'bears': ('Conquered: Bears', [], 'Bears Conquered',
        T('Wild bears are no longer hostile to you and help you when you fight near them. While a friendly bear '
          'fights within 20 meters of you, you take {bad_the_bear_attack.conq_damage_taken}% less damage. Once a day, a '
          'friendly bear may walk up to you with honey and 10 bear claws.'),
        [E('incoming_damage', down(N('bad_the_bear_attack.conq_damage_taken')),
           t0=[c('GetGlobalValue', 'WAY_BearsBesideGlobal')]),
         E('incoming_spell', down(N('bad_the_bear_attack.conq_damage_taken')),
           t0=[c('GetGlobalValue', 'WAY_BearsBesideGlobal')], t1=DAMAGE_EFFECT)], 'all'),
    'werewolves': ('Conquered: Werewolves', [], 'Werewolves Conquered',
        T('Wild werewolves and werebears are no longer hostile to you and help you when you fight near them. While a '
          'friendly werewolf fights within 20 meters of you, your melee and unarmed attacks deal '
          '{bad_the_werewolf_rampage.conq_damage}% more damage and you take {bad_the_werewolf_rampage.conq_damage_taken}% '
          'less damage. You also have the power Call Pack.'),
        [E('attack_damage', up(N('bad_the_werewolf_rampage.conq_damage')),
           t0=[c('GetGlobalValue', 'WAY_WerewolvesBesideGlobal')], t1=MELEE),
         E('attack_damage', up(N('bad_the_werewolf_rampage.conq_damage')),
           t0=[c('GetGlobalValue', 'WAY_WerewolvesBesideGlobal')] + UNARMED),
         E('incoming_damage', down(N('bad_the_werewolf_rampage.conq_damage_taken')),
           t0=[c('GetGlobalValue', 'WAY_WerewolvesBesideGlobal')]),
         E('incoming_spell', down(N('bad_the_werewolf_rampage.conq_damage_taken')),
           t0=[c('GetGlobalValue', 'WAY_WerewolvesBesideGlobal')], t1=DAMAGE_EFFECT)], 'all'),
}
CONQUER_LATER_ONLY = set()   # 0.28.0: every fear has a Conquered ability now
# Your summons (and raised dead) get these when the watcher cloak reaches them
# (WAY_PlayerAlias.NoteSummon; WhoAreYou.dll says whose summon it is). A magic effect's perk works on
# any actor, so the summon's own damage is changed. fear key -> (name, [(effect key, number)], [entries])
SUMMON_BOOST = {
    'daedra': ('Conquered Daedra: Your Summon', [('boost_speed', N('bad_the_haunted_house.conq_summon_speed'))],
               # the speed nudge is automatic (0.9.1)
               [E('incoming_damage', down(N('bad_the_haunted_house.conq_summon_damage_taken')))]),
    'undead': ('Conquered Undead: Your Summon', [],
               [E('incoming_damage', down(N('bad_kidnapped_by_necromancers.conq_summon_damage_taken')))] +
               damage_to(N('bad_kidnapped_by_necromancers.conq_summon_damage'), ())),
}
def conquer_key(key):  return 'conquered_' + key
def summon_key(key):   return 'summon_boost_' + key

# fears: value = the fear's index in FEARS, who = its key
for _i, _f in enumerate(FEARS):
    SCRIPTS[_f[1]] = [('fear', _i, _f[0])]
for key in list(GROUPS) + list(RACE_FORMS):
    k = 1 if key in GROUPS else 2
    races = [f for r in GROUPS.get(key, [key]) for f in RACE_FORMS[r]]
    SCRIPTS['attr_' + key] = [('persuade', ATTR_BASE['persuade'] * k, races)]
    SCRIPTS['prej_' + key] = [('persuade', -PREJ_BASE['trade'] * k, races)]
# Script bonuses that need the kill/hit watcher (a hidden cloak on the player).
WATCHER_NEEDED = {'animals_ignore', 'recharge', 'kill_xp', 'soul_trap', 'fear'}

# Choices whose script bonuses no perk text describes (most have only scripts; Hagraven also has an
# ability) get an effect under Active Effects (a carrier like the perk ones, without a perk), so
# every bonus is listed there.  option id -> (name, text)
SCRIPT_CARRIERS = {
    'divine_kynareth': ("Kynareth's Calm", 'Wild animals ignore you unless you attack them first.'),
    'daedric_sanguine': ("Sanguine's Revelry", T('Persuading the opposite sex is {daedric_sanguine.persuade}% easier, '
                         'and drinks are twice as strong.')),
    'youth_minor_clerk': ("Clerk's Learning", T('A new skill book also gives an extra {youth_minor_clerk.book_xp}% of a '
                          'level, and you find {youth_minor_clerk.scrolls}% more scrolls in containers.')),
    'race_imperial': ('Imperial Fortune', 'You find <mag>% more gold in containers.'),
    'creature_hagraven': ("Hagraven's Quickness", T('You cast spells {creature_hagraven.cast_speed}% faster.')),
    'bad_trapped_in_a_cave': ('Fear of the Dark Below', T('In caves and underground you move '
        '{bad_trapped_in_a_cave.speed}% slower and have 20 less Stamina and 10 less Magicka. Clear '
        '{bad_trapped_in_a_cave.overcome} caves or dungeons to overcome it.')),
}

# The Conquered carriers (see CONQUERED): with perk entries a perk, without them a plain carrier.
for _k, (_n, _e, _cn, _t, _entries, _s) in CONQUERED.items():
    if _entries:
        PERKS[conquer_key(_k)] = (_cn, _t, _entries)
    else:
        SCRIPT_CARRIERS[conquer_key(_k)] = (_cn, _t)
for _k, (_n, _e, _entries) in SUMMON_BOOST.items():
    PERKS[summon_key(_k)] = (_n, '', _entries)
assert set(CONQUERED) | CONQUER_LATER_ONLY == {f[0] for f in FEARS}

# ==========================================================================================
# POWERS (Docs/Stage2_Powers_Spec.md, 0.6.0): powers and spells a choice gives (added when the story
# is written, removed by Reset). Summons are placed by WAY_PlayerAlias, like vanilla Howl of the Pack's
# wolves, so they never count toward the summon limit.
#   option id -> (kind, name, spell editor id, description)
# ==========================================================================================
SUMMON_SECONDS = 30          # every summon: design text
DRAIN_KNOWLEDGE = {'cost': 5, 'damage': 7,  # Magicka per second, Health damage per second (7: Rusted-1, 2026-12-06; was 2)
                   'every': 5, 'xp_pct': N('daedric_hermaeus_mora.drain_xp')}
                            # every 5 s on a living target: this % of a level to a random skill (Rusted-1)
POWERS = {
    # lesser, not greater: Rusted-1 2026-12-05 ("they aren't very powerful"); one pair at a time, like Raise Bones
    'creature_spider_daedra': ('lesser', 'Spider Call', 'WAY_PowerSpiderCall',
        'Two frostbite spiders come to fight for you for 30 seconds. Only one pair at a time.'),
    'creature_lich': ('lesser', 'Raise Bones', 'WAY_PowerRaiseBones',
        'A skeleton rises to fight for you for 30 seconds. Only one at a time.'),
    'daedric_hermaeus_mora': ('spell', 'Drain Knowledge', 'WAY_SpellDrainKnowledge',
        T('A beam that drains <mag> points of Health per second. Every 5 seconds it stays on a living '
          'target, one of your skills, picked at random, gains {daedric_hermaeus_mora.drain_xp}% of a level.')),
}

# ==========================================================================================
# ABILITIES per option: (ability name, [(effect key, number[, condition])], status)
#   status 'all'  = everything the design says is built
#          'part' = some of it is built; the rest (summons, powers) later
#   A choice in PERKS gets its perk's carrier effect added to its ability automatically.
# ==========================================================================================
B = {
    # bloodline: creatures
    'creature_dragon':          ('Bloodline: Dragon', [('resist_fire', N('creature_dragon.fire_resist'))], 'all'),
    'creature_frost_dragon':    ('Bloodline: Frost Dragon', [('resist_frost', N('creature_frost_dragon.frost_resist'))], 'all'),
    'creature_dragon_priest':   ('Bloodline: Dragon Priest', [('shout_recovery', N('creature_dragon_priest.shout_recovery'))], 'all'),
    'creature_daedroth':        ('Bloodline: Daedroth', [('resist_fire', N('creature_daedroth.fire_resist'))], 'all'),
    'creature_xivilai':         ('Bloodline: Xivilai', [('resist_fire', N('creature_xivilai.fire_resist'))], 'all'),
    'creature_spider_daedra':   ('Bloodline: Spider Daedra', [('speed', N('creature_spider_daedra.speed'))], 'all'),           # + power: POWERS
    'creature_winged_twilight': ('Bloodline: Winged Twilight', [], 'all'),
    'creature_golden_saint_aureal': ('Bloodline: Golden Saint', [], 'all'),
    'creature_dark_seducer_mazken': ('Bloodline: Dark Seducer', [], 'all'),
    'creature_werewolf':        ('Bloodline: Werewolf', [('fortify_stamina', 5)], 'all'),
    'creature_vampire_lord':    ('Bloodline: Vampire Lord', [], 'all'),
    'creature_werebear':        ('Bloodline: Werebear', [('speed', N('creature_werebear.speed'))], 'all'),
    'creature_lich':            ('Bloodline: Lich', [('regen_magicka', N('creature_lich.magicka_regen'))], 'all'),            # + power: POWERS
    'creature_giant':           ('Bloodline: Giant', [('speed', N('creature_giant.speed'))], 'all'),
    'creature_hagraven':        ('Bloodline: Hagraven', [('fortify_magicka', 5)], 'all'),      # casting speed: SCRIPTS (plugin)
    'creature_troll':           ('Bloodline: Troll', [('regen_health', N('creature_troll.health_regen'))], 'all'),
    # bloodline: Divines
    'divine_akatosh':           ('Blessing of Akatosh', [('regen_magicka', N('divine_akatosh.magicka_regen'))], 'all'),
    'divine_arkay':             ('Blessing of Arkay', [('fortify_health', 5), ('regen_health', N('divine_arkay.health_regen'))], 'all'),
    'divine_dibella':           ('Blessing of Dibella', [], 'all'),
    'divine_julianos':          ('Blessing of Julianos', [('resist_magic', N('divine_julianos.magic_resist')),
                                                       ('regen_magicka', N('divine_julianos.magicka_regen'))], 'all'),
    'divine_kynareth':          ('Blessing of Kynareth', [('fortify_stamina', 5)], 'all'),
    'divine_mara':              ('Blessing of Mara', [], 'all'),
    'divine_stendarr':          ('Blessing of Stendarr', [], 'all'),
    'divine_talos':             ('Blessing of Talos', [], 'all'),                              # ghost: SCRIPTS
    'divine_zenithar':          ('Blessing of Zenithar', [], 'all'),
    # bloodline: Daedric Princes
    'daedric_azura':            ("Azura's Pact", [], 'all'),
    'daedric_boethiah':         ("Boethiah's Pact", [], 'all'),
    'daedric_clavicus_vile':    ("Clavicus Vile's Pact", [], 'all'),
    'daedric_hermaeus_mora':    ("Hermaeus Mora's Pact", [], 'all'),                           # + spell: POWERS
    'daedric_hircine':          ("Hircine's Pact", [], 'all'),
    'daedric_jyggalag':         ("Jyggalag's Pact", [], 'all'),
    'daedric_malacath':         ("Malacath's Pact", [], 'all'),
    'daedric_mehrunes_dagon':   ("Mehrunes Dagon's Pact", [], 'all'),
    'daedric_sanguine':         ("Sanguine's Pact", [], 'all'),
    'daedric_mephala':          ("Mephala's Pact", [], 'all'),
    'daedric_meridia':          ("Meridia's Pact", [], 'all'),
    'daedric_molag_bal':        ("Molag Bal's Pact", [], 'all'),
    'daedric_nocturnal':        ("Nocturnal's Pact", [('speed', N('daedric_nocturnal.sneak_speed'), 'sneaking')], 'all'),
    'daedric_peryite':          ("Peryite's Pact", [('resist_poison', N('daedric_peryite.resist')),
                                                    ('resist_disease', N('daedric_peryite.resist'))], 'all'),
    # birth
    'birth_a_loving_home':      ('Born: A Loving Home',
                                 [('fortify_health', 5), ('fortify_stamina', 5), ('fortify_magicka', 5)], 'all'),
    'birth_a_bad_home':         ('Born: A Bad Home', [], 'all'),
    'birth_born_mid_battle':    ('Born: Mid-Battle', [('fortify_health', 2)], 'all'),
    'birth_you_fell_right_out': ('Born: Fell Right Out', [('speed', N('birth_you_fell_right_out.speed')), ('fortify_stamina', 2)], 'all'),
    'birth_born_in_a_library':  ('Born: In a Library', [('fortify_magicka', 2),
                                                           ('regen_magicka', N('birth_born_in_a_library.magicka_regen'))], 'all'),
    # homeland
    'home_skyrim':              ('Raised in Skyrim', [('resist_frost', N('home_skyrim.frost_resist'))], 'all'),
    'home_cyrodiil':            ('Raised in Cyrodiil', [], 'all'),
    'home_high_rock':           ('Raised in High Rock', [], 'all'),
    'home_hammerfell':          ('Raised in Hammerfell', [], 'all'),
    'home_morrowind':           ('Raised in Morrowind', [('resist_fire', N('home_morrowind.fire_resist'))], 'all'),
    'home_summerset_isle':      ('Raised on Summerset Isle', [('regen_magicka', N('home_summerset_isle.magicka_regen'))], 'all'),
    'home_valenwood':           ('Raised in Valenwood', [], 'all'),
    'home_elsweyr':             ('Raised in Elsweyr', [('speed', N('home_elsweyr.sneak_speed'), 'sneaking')], 'all'),
    'home_black_marsh':         ('Raised in Black Marsh', [('resist_poison', N('home_black_marsh.resist')),
                                                              ('resist_disease', N('home_black_marsh.resist'))], 'all'),
    # youth
    'youth_market_guard_in_training': ('Youth: Market Guard', [('speed', N('youth_market_guard_in_training.speed'))], 'all'),
    'youth_street_thief':       ('Youth: Street Thief', [], 'all'),
    'youth_budding_alchemist':  ('Youth: Budding Alchemist', [], 'all'),
    'youth_inspired_by_a_wizard': ('Youth: Inspired by a Wizard', [], 'all'),                  # casting speed: SCRIPTS (plugin)
    'youth_minor_clerk':        ('Youth: Minor Clerk', [], 'all'),
    'youth_a_lord_s_helper':    ("Youth: A Lord's Helper", [], 'all'),
    'youth_saved_by_a_healer':  ('Youth: Saved by a Healer', [], 'all'),
    'youth_student_of_the_dwemer': ('Youth: Student of the Dwemer', [], 'all'),
}
# fears (Stage 3): 'part' until their Conquered perks are built (step 2)
B.update({
    'bad_the_bandit_raid':            ('Fear: Bandits', [], 'part'),
    'bad_captured_by_the_falmer':     ('Fear: The Falmer', [('fear_stamina', 20, 'fight_falmer'),
                                                            ('fear_magicka', 20, 'fight_falmer')], 'part'),
    'bad_trapped_in_a_cave':          ('Fear: Caves', [('fear_speed', N('bad_trapped_in_a_cave.speed'), 'underground'),
                                                       ('fear_stamina', 20, 'underground'),
                                                       ('fear_magicka', 10, 'underground')], 'part'),
    'bad_the_spider_in_your_stomach': ('Fear: Spiders', [], 'part'),
    'bad_wolves_took_your_sister':    ('Fear: Wolves', [('fear_stamina', 15, 'fight_wolves')], 'part'),
    'bad_the_bear_attack':            ('Fear: Bears', [], 'part'),
    'bad_the_haunted_house':          ('Fear: Daedra', [], 'part'),
    'bad_the_vampire_in_the_nursery': ('Fear: Vampires', [], 'part'),
    'bad_the_werewolf_rampage':       ('Fear: Werewolves', [], 'part'),
    'bad_the_melted_magician':        ('Fear: Magic', [('fear_magicka', 10)], 'part'),
    'bad_kidnapped_by_necromancers':  ('Fear: The Undead', [], 'part'),
    'bad_the_forsworn_ambush':        ('Fear: The Forsworn', [], 'part'),
    'bad_the_thalmor_interrogation': ('Fear: The Thalmor', [('fear_speed', N('bad_the_thalmor_interrogation.speed'), 'fight_thalmor')],
                                       'part'),
})
# 0.8.0: a fear whose Conquered perk has no "later" parts is now fully built
for _f in FEARS:
    if _f[0] in CONQUERED:
        B[_f[1]] = B[_f[1]][:2] + (CONQUERED[_f[0]][5],)
# ==========================================================================================
# INJURIES AND LOSSES (Stage 3 step 3, Docs/Stage3_Injuries_Spec.md). Permanent: no healing, no
# upsides (Stage 1 decision). Step 1 (0.9.0) = the ability and perk parts; the moment parts
# (eating, crafting, shouting, casting, harvesting, jumping, sun damage) are step 2.
# Order = the design's; the MCM Testing page lists them in this order.
# ==========================================================================================
INJURIES = ['bad_trying_to_breathe_water', 'bad_ate_the_alchemist_s_shop', 'bad_the_belly_flop',
            'bad_melted_the_forge', 'bad_allergic_to_the_sun', 'bad_can_t_swim', 'bad_a_weak_stomach',
            'bad_the_fus_mishap', 'bad_down_the_stairs', 'bad_the_snapped_bowstring',
            'bad_magic_makes_you_sick', 'bad_alchemy_disaster', 'bad_headbutting_rocks',
            'bad_foxy_passes_away', 'bad_the_dwemer_trap']
DWEMER_GLOBAL = 'WAY_InDwemerRuin'     # 1 while the player's location is a Dwemer ruin (WAY_PlayerAlias)
DWEMER_RUIN = 'LocTypeDwarvenAutomatons'
EFFECT_CONDITIONS.update({
    'swimming': [c('IsSwimming')],
    'rain': [c('IsSwimming', value=0), c('IsInInterior', value=0), c('IsRaining')],
    # direct sunlight: vanilla vampires' sun check (daytime 5-19, outdoors, not Sovngarde) + clear or
    # cloudy weather (Rusted-1, 2026-12-06)
    'sunlight': [c('IsPleasant', OR=True), c('IsCloudy'), c('IsInInterior', value=0),
                 c('GetGlobalValue', 'GameHour', '>=', 5), c('GetGlobalValue', 'GameHour', '<=', 19),
                 c('GetInWorldspace', 'Sovngarde', value=0)],
    'dwemer_companion': [c('IsInInterior'), c('GetGlobalValue', DWEMER_GLOBAL),
                         c('GetGlobalValue', 'PlayerFollowerCount', '>=', 1, OR=True),
                         c('GetGlobalValue', 'PlayerAnimalCount', '>=', 1)],
})
# Quick Shot, Dual Flurry and Elemental Fury also add to WeaponSpeedMult. With one of them on, "0.85"
# would ADD speed, so then the injury takes 0.15 off instead.
WEAPON_SPEED_BOOSTS = ['PerkQuickShot', 'PerkDualFlurryWeaponSpeed', 'VoiceElementalFury']
EFFECT_CONDITIONS['no_weapon_speed_boost'] = [c('HasMagicEffect', x, value=0) for x in WEAPON_SPEED_BOOSTS]
EFFECT_CONDITIONS['weapon_speed_boost'] = any_of('HasMagicEffect', WEAPON_SPEED_BOOSTS)
SMITHING = 10
SMALL_ANIMAL_RACES = ['FoxRace', 'SkeeverRace', 'SkeeverWhiteRace', 'HareRace', 'MudcrabRace',
                      'ChickenRace', 'DogRace', 'DogCompanionRace', 'GoatRace', 'GoatDomesticsRace']
SMALL_ANIMALS = or_all(any_of('GetIsRace', SMALL_ANIMAL_RACES) + [kind('small_animal')])
WEAPONS_AND_BOWS = KW('WeapTypeSword', 'WeapTypeWarAxe', 'WeapTypeMace', 'WeapTypeDagger', 'WeapTypeGreatsword',
                      'WeapTypeBattleaxe', 'WeapTypeWarhammer', 'WeapTypeBow')
PERKS.update({
    'bad_melted_the_forge': ('Forge Burns', T('Smithing improves {bad_melted_the_forge.smithing_xp}% slower. When you make '
        'something at a forge, there is a {bad_melted_the_forge.dagger_chance}% chance it becomes an iron dagger and a '
        '{bad_melted_the_forge.fire_chance}% chance you catch fire (1 fire damage per second for 10 seconds).'),
        [E('skill_use', down(N('bad_melted_the_forge.smithing_xp')), t0=[c('IsAdvanceSkill', SMITHING)])]),
    'bad_the_snapped_bowstring': ('Cut Fingers', T('Bows draw and melee weapons swing '
        '{bad_the_snapped_bowstring.attack_speed}% slower, and they deal {bad_the_snapped_bowstring.damage}% less damage.'),
        [E('attack_damage', down(N('bad_the_snapped_bowstring.damage')), t1=WEAPONS_AND_BOWS)]),
    'bad_magic_makes_you_sick': ('Magic Sickness', T('You have 50 less Magicka, spells cost '
        '{bad_magic_makes_you_sick.spell_cost}% more and take twice as long to charge, and each spell you cast has a '
        '{bad_magic_makes_you_sick.fire_chance}% chance to set you on fire (3 fire damage per second for 5 seconds).'),
        [E('spell_cost', up(N('bad_magic_makes_you_sick.spell_cost')))]),
    'bad_alchemy_disaster': ('Botched Alchemy', T('Potions you make are {bad_alchemy_disaster.potions}% weaker, a plant '
        'you harvest has a {bad_alchemy_disaster.harvest_loss}% chance to give you nothing, and each potion you make has '
        'a {bad_alchemy_disaster.mishap_chance}% chance to paralyze you for 5 seconds while you take 2 shock damage per '
        'second.'), [E('alchemy', down(N('bad_alchemy_disaster.potions')))]),
    'bad_headbutting_rocks': ('Brain Damage', T('Your skills improve 1.5 times as slowly, persuasion is '
        '{bad_headbutting_rocks.persuade}% harder, prices are {bad_headbutting_rocks.prices}% worse, and sneak attacks '
        'and power attacks hurt you {bad_headbutting_rocks.damage_taken}% more.'),
        [E('skill_use', round(1 / 1.5, 4))] + prices(-N('bad_headbutting_rocks.prices')) +
        [E('incoming_damage', up(N('bad_headbutting_rocks.damage_taken')),
           t1=[c('IsSneaking', OR=True), c('IsPowerAttacking')])]),
    'bad_foxy_passes_away': ("Foxy's Memory", T('You deal {bad_foxy_passes_away.damage}% less damage to small animals: '
        'foxes, skeevers, rabbits, mudcrabs, chickens, dogs and goats.'),
        deal_less(N('bad_foxy_passes_away.damage'), SMALL_ANIMALS)),
})
SCRIPT_CARRIERS.update({
    'bad_trying_to_breathe_water': ('Damaged Lungs', T('You have 25 less Stamina, it regenerates '
        '{bad_trying_to_breathe_water.stamina_regen}% slower, and you move {bad_trying_to_breathe_water.speed}% slower.')),
    'bad_the_belly_flop': ('Broken Ribs', T('You can carry 20 less, and your Stamina regenerates '
        '{bad_the_belly_flop.stamina_regen}% slower.')),
    'bad_allergic_to_the_sun': ('Sun Allergy', T('In direct sunlight you take 1 fire damage per second, move '
        '{bad_allergic_to_the_sun.speed}% slower, and your Stamina regenerates {bad_allergic_to_the_sun.stamina_regen}% '
        'slower.')),
    'bad_ate_the_alchemist_s_shop': ('Alchemical Hiccups', 'Every minute you gain a random effect that an '
        'ingredient can give (anything but Frenzy) for 5 seconds.'),
    'bad_a_weak_stomach': ('Weak Stomach', T('Eating raw meat or fish poisons you for 8 seconds: 3 damage per '
        'second, you move {bad_a_weak_stomach.speed}% slower, and your Stamina doesn\'t regenerate.')),
    'bad_the_fus_mishap': ('Fus Mishap', T('Every time you shout, there is a {bad_the_fus_mishap.chance}% chance that 5 '
        'mudcrabs and/or spiders appear and attack you.')),
    'bad_can_t_swim': ("Can't Swim", T('You swim {bad_can_t_swim.swim_speed}% slower, and in the rain you move '
        '{bad_can_t_swim.rain_speed}% slower.')),
    'bad_down_the_stairs': ('Bad Legs', T('You move {bad_down_the_stairs.speed}% slower, and jumping costs 10 Stamina.')),
    'bad_the_dwemer_trap': ('Dwemer Dread', T('In a Dwemer ruin with a companion you have 10 less Stamina, and '
        'it regenerates {bad_the_dwemer_trap.stamina_regen}% slower.')),
})
SCRIPTS['bad_headbutting_rocks'] = [('persuade', -N('bad_headbutting_rocks.persuade'), None)]
# status: 'all' = everything the design says is in (0.9.2: the moment parts too, see INJURY_MOMENTS).
B.update({
    'bad_ate_the_alchemist_s_shop': ('Injury: Alchemical Hiccups', [], 'all'),
    'bad_a_weak_stomach':          ('Injury: Weak Stomach', [], 'all'),
    'bad_the_fus_mishap':          ('Injury: Fus Mishap', [], 'all'),
    'bad_trying_to_breathe_water': ('Injury: Damaged Lungs', [('fear_stamina', 25),
                                    ('hurt_stamina_rate', N('bad_trying_to_breathe_water.stamina_regen')),
                                    ('fear_speed', N('bad_trying_to_breathe_water.speed'))], 'all'),
    'bad_the_belly_flop':          ('Injury: Broken Ribs', [('hurt_carry', 20),
                                    ('hurt_stamina_rate', N('bad_the_belly_flop.stamina_regen'))], 'all'),
    'bad_melted_the_forge':        ('Injury: Forge Burns', [], 'all'),
    'bad_allergic_to_the_sun':     ('Injury: Sun Allergy', [('sun_burn', 1, 'sunlight'),
                                    ('fear_speed', N('bad_allergic_to_the_sun.speed'), 'sunlight'),
                                    ('hurt_stamina_rate', N('bad_allergic_to_the_sun.stamina_regen'), 'sunlight')], 'all'),
    'bad_can_t_swim':              ("Injury: Can't Swim", [('fear_speed', N('bad_can_t_swim.swim_speed'), 'swimming'),
                                                          ('fear_speed', N('bad_can_t_swim.rain_speed'), 'rain')], 'all'),
    'bad_down_the_stairs':         ('Injury: Bad Legs', [('fear_speed', N('bad_down_the_stairs.speed'))], 'all'),
    'bad_the_snapped_bowstring':   ('Injury: Cut Fingers', [   # replaced by the DLL's attack speed (see below)
        ('weapon_speed', down(N('bad_the_snapped_bowstring.attack_speed')), 'no_weapon_speed_boost'),
        ('weapon_speed', -N('bad_the_snapped_bowstring.attack_speed') / 100.0, 'weapon_speed_boost')], 'all'),
    'bad_magic_makes_you_sick':    ('Injury: Magic Sickness', [('fear_magicka', 50)], 'all'),
    'bad_alchemy_disaster':        ('Injury: Botched Alchemy', [], 'all'),
    'bad_headbutting_rocks':       ('Injury: Brain Damage', [], 'all'),
    'bad_foxy_passes_away':        ("Loss: Foxy's Memory", [], 'all'),
    'bad_the_dwemer_trap':         ('Loss: Dwemer Dread', [('fear_stamina', 10, 'dwemer_companion'),
                                    ('hurt_stamina_rate', N('bad_the_dwemer_trap.stamina_regen'), 'dwemer_companion')],
                                    'all'),
})
assert all(k in INJURIES for k in B if k in INJURIES)
# The moment parts (0.9.2, Rusted-1's decisions 2026-12-06). WAY_PlayerAlias runs them; the chances and
# timings go to it as properties, the crafting/harvest/charge parts through WhoAreYou.dll.
INJURY_MOMENTS = {
    'alch_shop_every': 60.0,           # seconds between the alchemist's shop effects
    'alch_shop_seconds': 5,            # how long each lasts (instant ones, like Restore Health, stay instant)
    'alch_shop_skip': ['AlchInfluenceAggUp'],   # Frenzy (Rusted-1: leave it out; Paralysis stays)
    # raw meat and fish (Rusted-1: the listed meats + salmon and clam meat)
    'raw_foods': ['FoodBeef', 'FoodChicken', 'FoodDogMeat', 'FoodHorkerMeat', 'FoodHorseMeat', 'FoodGoatMeat',
                  'FoodMammothMeat', 'DA03FoodMammothMeat', 'FoodPheasant', 'FoodRabbit', 'FoodVenison',
                  'FoodSalmon', 'FoodClamMeat'],
    'stomach_seconds': 8, 'stomach_poison': 3, 'stomach_slow': N('bad_a_weak_stomach.speed'),
    'fus_chance': N('bad_the_fus_mishap.chance'), 'fus_count': 5,
    'fus_creatures': ['LCharMudcrab', 'LCharFrostbiteSpiderNoGiant'],
    'forge_dagger': N('bad_melted_the_forge.dagger_chance'), 'forge_fire': N('bad_melted_the_forge.fire_chance'),
    'forge_burn': (1, 10),      # damage per second, seconds
    'jump_stamina': 10.0,
    'magic_fire': N('bad_magic_makes_you_sick.fire_chance'), 'magic_burn': (3, 5),
    'cast_slow': 2.0,          # spells take twice as long to charge
    'harvest_loss': N('bad_alchemy_disaster.harvest_loss'), 'alchemy_mishap': N('bad_alchemy_disaster.mishap_chance'),
    'mishap_shock': (2, 5), 'mishap_paralysis': 5,
}

# attraction / prejudice abilities (prices etc. are perks, persuasion is a script)
for key in list(GROUPS) + list(RACE_FORMS):
    B['attr_' + key] = ('Attraction: ' + WHO[key], [], 'all')
    B['prej_' + key] = ('Prejudice: ' + WHO[key], [], 'all')
B['prej_none'] = ('Prejudice: No One', [], 'all')

# ---- family tree races: base 2 + generation bonuses, computed in game ---------------------
RACE_BASE = N('family_tree.race_base')   # Altmer: points of Magicka
RACES = {
    'race_nord':     ('Heritage: Nord', ['resist_frost'], 'all'),
    'race_imperial': ('Heritage: Imperial', [], 'all'),     # gold: script (SCRIPTS)
    'race_breton':   ('Heritage: Breton', ['resist_magic'], 'all'),
    'race_redguard': ('Heritage: Redguard', ['resist_poison'], 'all'),
    'race_orsimer':  ('Heritage: Orsimer', [], 'all'),
    'race_dunmer':   ('Heritage: Dunmer', ['resist_fire'], 'all'),
    'race_bosmer':   ('Heritage: Bosmer', ['resist_poison', 'resist_disease'], 'all'),
    'race_altmer':   ('Heritage: Altmer', ['fortify_magicka'], 'all'),
    'race_khajiit':  ('Heritage: Khajiit', [], 'all'),
    'race_argonian': ('Heritage: Argonian', ['resist_disease'], 'all'),
}
# How the MCM shows a race's total, e.g. "Heritage: Nord +9%" / "Heritage: Altmer +9 Magicka".
RACE_UNIT = {'race_altmer': ' Magicka'}  # everything else: '%'
# Extra ability given when either PARENT pick is this race (decision 2).
PARENT_BONUS = {'race_argonian': ('Argonian Lungs', [('water_breathing', 1)])}
SCRIPTS['race_imperial'] = [('gold', RACE_BASE, 'family')]   # 2% + generation bonuses, like the other races
GEN_BONUS = {g: N('family_tree.gen_' + g) for g in ('ancestors', 'great_grandparents', 'grandparents', 'parents')}

def perk_key(option_id):
    return 'perk:' + option_id

def ability_edid(option_id, extra=''):
    return 'WAY_Ab_' + option_id + extra

def all_abilities():
    """[(editor id, name, [(effect key, game magnitude, condition or None)], option id, kind)], fixed order.
    kind: 'plain' | 'race' (numbers set in game) | 'parent' (only from a parent pick)."""
    out = []
    for oid, (name, effs, _) in B.items():
        e = [(x[0], x[1] * EFFECT_SCALE.get(x[0], 1), x[2] if len(x) > 2 else None) for x in effs]
        if oid in PERKS or oid in SCRIPT_CARRIERS:
            e.append((perk_key(oid), 0.0, None))
        assert e, oid + ' has no effects'
        out.append((ability_edid(oid), name, e, oid, 'plain'))
    for oid, (name, keys, _) in RACES.items():
        e = [(k, float(RACE_BASE), None) for k in keys]
        if oid in PERKS or oid in SCRIPT_CARRIERS:
            e.append((perk_key(oid), float(RACE_BASE), None))
        out.append((ability_edid(oid), name, e, oid, 'race'))
    for oid, (name, effs) in PARENT_BONUS.items():
        out.append((ability_edid(oid, '_Parent'), name, [(k, v, None) for k, v in effs], oid, 'parent'))
    return out

def conquer_abilities():
    """Abilities the script adds, never the creator: [(editor id, name, effects, key, kind)].
    kind 'conquer' = a fear's Conquered ability (key = fear key), 'summon' = put on your summons."""
    out = []
    for key, (name, effs, *_rest) in CONQUERED.items():
        e = [(x[0], x[1] * EFFECT_SCALE.get(x[0], 1), x[2] if len(x) > 2 else None) for x in effs]
        e.append((perk_key(conquer_key(key)), 0.0, None))
        out.append((ability_edid(conquer_key(key)), name, e, key, 'conquer'))
    for key, (name, effs, _) in SUMMON_BOOST.items():
        e = [(k, v * EFFECT_SCALE.get(k, 1), None) for k, v in effs] + [(perk_key(summon_key(key)), 0.0, None)]
        out.append((ability_edid(summon_key(key)), name, e, key, 'summon'))
    return out

def status(option_id):
    if option_id in B:
        return B[option_id][2]
    if option_id in RACES:
        return RACES[option_id][2]
    return 'none'

# ==========================================================================================
# GOOD MOMENTS (Stage 4 step 1, Docs/Stage4_Good_Chains_Spec.md section 2): the starting bonus of
# each of the 35 Good moments. The chains (goals, choices, Mastery perks), powers and the research
# parts come in later steps, so a moment with any of those left is 'part'.
# ==========================================================================================
F.update({'GetRandomPercent': 77, 'IsInCombat': 289, 'WornApparelHasKeywordCount': 722})
DRAGONS = KW('ActorTypeDragon')
SCHOOL_SPELL = lambda kw: any_of('SpellHasKeyword', [kw])
SHOCK, FROST, FIRE = (SCHOOL_SPELL('MagicDamageShock'), SCHOOL_SPELL('MagicDamageFrost'),
                      SCHOOL_SPELL('MagicDamageFire'))
HEALING = SCHOOL_SPELL('MagicRestoreHealth')
SHOUTS = SCHOOL_SPELL('MagicShout')
MAKING_POTION = [(500, 0, '==', 0.0, False)]          # alchemy tab 0: not making a poison (see Mephala)
CHANCE = lambda pct: [c('GetRandomPercent', 0, '<=', pct)]
APPRENTICE_OR_LOWER = any_of('SpellHasCastingPerk', ['ConjurationNovice00', 'ConjurationApprentice25'])

# The mod's new effects. Hidden ones are described by the moment's carrier.
EFFECTS['resist_shock'] = ('WAY_FxResistShock', 'EnchResistShocktConstantSelf', None, 'Resist Shock',
                           'You take <mag>% less shock damage.')
EFFECTS['fortify_carry'] = ('WAY_FxFortifyCarry', 'EnchFortifyCarryConstantSelf', None, 'Fortify Carry Weight',
                            'You can carry <mag> more.')
EFFECTS['good_shout_recovery'] = ('WAY_FxGoodShoutRecovery', 'EnchFortifyShoutTimerConstantSelf', None,
                                  'Dragon Tongue', '')
EFFECT_SCALE['good_shout_recovery'] = 0.01
EFFECTS['good_armor'] = ('WAY_FxGoodArmor', 'EnchFortifyHealthConstantSelf', 39, 'Dwemer Fit', '')  # DamageResist
# Faster melee swings (WeaponSpeedMult, like the injury above). Two Good moments can both add speed,
# and "0 counts as 1.0" means only ONE effect may give the full 1.10; every other one adds 0.10. So
# they go in a fixed order: each gives 1.10 only when no vanilla boost, no injury and no EARLIER
# effect of this list is on (no loops: an effect never checks itself or a later one).
GOOD_WEAPON_SPEED = ['good_weapon_speed_a', 'good_weapon_speed_b']
for _i, _k in enumerate(GOOD_WEAPON_SPEED):
    EFFECTS[_k] = ('WAY_FxGoodWeaponSpeed' + 'AB'[_i], 'EnchFortifyHealthConstantSelf', 85, 'Quick Hands', '')
EFFECTS['cleansing_light'] = ('WAY_FxCleansingLight', 'AlchDamageHealthDuration', None, 'Cleansing Light',
                              'Burning light: <mag> fire damage per second.')
EFFECT_DATA['cleansing_light'] = {'flags_on': 0, 'flags_off': 0, 'resist': 41, 'delivery': 1}  # FireResist, contact
ALWAYS_HIDDEN |= {'good_shout_recovery', 'good_armor'} | set(GOOD_WEAPON_SPEED)

MELEE_HELD = [c('GetEquippedItemType', 1, '>=', 1), c('GetEquippedItemType', 1, '<=', 6)]  # right hand: sword..warhammer
EFFECT_CONDITIONS.update({
    'in_combat': [c('IsInCombat')],
    'full_dwemer': [c('WornApparelHasKeywordCount', 'ArmorMaterialDwarven', '>=', 4)],   # like vanilla Matching Set
})
for _i, _k in enumerate(GOOD_WEAPON_SPEED):
    _before = WEAPON_SPEED_BOOSTS + ['WAY_FxWeaponSpeed'] + [EFFECTS[x][0] for x in GOOD_WEAPON_SPEED[:_i]]
    EFFECT_CONDITIONS[_k + '_full'] = [c('HasMagicEffect', x, value=0) for x in _before] + MELEE_HELD
    EFFECT_CONDITIONS[_k + '_extra'] = any_of('HasMagicEffect', _before) + MELEE_HELD
def melee_speed(key, pct):
    return [(key, up(pct), key + '_full'), (key, pct / 100.0, key + '_extra')]

# Hit spells: (effect, magnitude, seconds). Own effects by key, vanilla ones by editor id.
HIT_SPELLS.update({
    'WAY_SpArrowKnockdown': ('Knocked Down', [('ParalysisFFContact', 0, 4)]),
    'WAY_SpCleansingLight': ('Cleansing Light', [('cleansing_light', 5, 10)]),
})
GOOD = {   # numbers picked where the design says "small" / "random" / "more" (flagged to Rusted-1)
    'arrow_knockdown': N('good_arrow_through_the_window.knockdown_chance'), 'cleansing_chance': N('good_rage_against_the_dead.light_chance'),
    'lockpicks_pct': N('good_the_useful_lockpick.more_lockpicks'), 'ingredients_pct': N('good_the_ingredient_hunter.double_chance'),
    'harvest_double': N('good_the_ingredient_hunter.double_chance'), 'vampire_dust': 1,
}

PERKS.update({
    'good_the_dragon_dreams': ('Dragon Dreams', 'You deal {good_the_dragon_dreams.damage}% more damage to dragons and take {good_the_dragon_dreams.taken}% less damage '
        'from them, including their breath.',
        damage_to(N('good_the_dragon_dreams.damage'), DRAGONS) + damage_from(N('good_the_dragon_dreams.taken'), DRAGONS) + [E('incoming_spell', down(N('good_the_dragon_dreams.taken')), t1=DRAGON_BREATH)]),
    'good_heart_and_soul_healing': ('Heart and Soul', 'Healing spells cost 5% less.',
        [E('spell_cost', down(N('good_heart_and_soul_healing.cost')), t1=HEALING)]),
    'good_the_lonely_khajiit_ghost': ("The Ghost's Love", 'The undead deal {good_the_lonely_khajiit_ghost.undead_taken}% less damage to you.',
        damage_from(N('good_the_lonely_khajiit_ghost.undead_taken'), UNDEAD)),
    'good_joining_the_vigilants': ('Vigilant', 'You deal {good_joining_the_vigilants.damage}% more damage to daedra and take {good_joining_the_vigilants.taken}% less damage from them.',
        damage_to(N('good_joining_the_vigilants.damage'), DAEDRA) + damage_from(N('good_joining_the_vigilants.taken'), DAEDRA)),
    'good_east_empire_sailor': ("Sailor's Bargains", 'You buy {good_east_empire_sailor.buy}% cheaper and sell {good_east_empire_sailor.sell}% higher.',
        [E('buy_price', down(N('good_east_empire_sailor.buy'))), E('sell_price', up(N('good_east_empire_sailor.sell')))]),
    'good_arrow_through_the_window': ('Through the Window', 'Bows deal {good_arrow_through_the_window.damage}% more damage, and each arrow that hits '
        'has an {good_arrow_through_the_window.knockdown_chance}% chance to knock the enemy down for 4 seconds.',
        [E('attack_damage', up(N('good_arrow_through_the_window.damage')), t1=BOW),
         E('hit_spell', 'WAY_SpArrowKnockdown', func='spell', t0=CHANCE(GOOD['arrow_knockdown']), t1=BOW)]),
    'good_the_freezing_argonian': ("The Argonian's Lessons", 'Potions and poisons you make are 15% stronger.',
        [E('alchemy', up(N('good_the_freezing_argonian.potency')))]),
    'good_watching_the_fighters': ("The Fighters' Speed", 'Melee weapons swing {good_watching_the_fighters.swing}% faster, and you move {good_watching_the_fighters.speed}% faster '
        'in combat.', []),
    'good_struck_by_lightning': ('Lightning-Touched', 'Shock spells are 20% stronger.',
        [E('spell_magnitude', up(N('good_struck_by_lightning.damage')), t1=SHOCK)]),
    'good_the_ingredient_hunter': ('Ingredient Hunter', 'Potions you make are 25% stronger. A plant you harvest, '
        'or ingredients you take from a container or body, have a 50% chance to give you double.',
        [E('alchemy', up(N('good_the_ingredient_hunter.potency')), t0=MAKING_POTION)]),
    'good_the_shooting_star': ('Starstruck', 'Spells cost {good_the_shooting_star.cost}% less and cast {good_the_shooting_star.cast}% faster.',
        [E('spell_cost', down(N('good_the_shooting_star.cost')))]),
    'good_throwing_hands': ('Throwing Hands', 'Unarmed attacks deal 15% more damage.',
        [E('attack_damage', up(N('good_throwing_hands.damage')), t0=UNARMED)]),
    'good_rage_against_the_dead': ('Rage against the Dead', 'You deal {good_rage_against_the_dead.damage}% more damage to the undead, and your weapon '
        'hits have a {good_rage_against_the_dead.light_chance}% chance to make them burst into cleansing light (5 fire damage per second for 10 seconds).',
        damage_to(N('good_rage_against_the_dead.damage'), UNDEAD) +
        [E('hit_spell', 'WAY_SpCleansingLight', func='spell', t0=CHANCE(GOOD['cleansing_chance']), t2=UNDEAD)]),
    'good_one_with_the_snow': ('One with the Snow', 'Frost spells are {good_one_with_the_snow.damage}% stronger (their damage and Stamina drain), '
        'and your frost atronachs deal {good_one_with_the_snow.atronach_damage}% more damage and take {good_one_with_the_snow.atronach_taken}% less.',
        [E('spell_magnitude', up(N('good_one_with_the_snow.damage')), t1=FROST)]),
    'good_reading_the_dragon_tongue': ('Dragon Tongue', 'Shouts recharge {good_reading_the_dragon_tongue.shout_recovery}% faster and are {good_reading_the_dragon_tongue.shout_damage}% stronger. '
        'Every Word of Power you learn from a wall gives you {good_reading_the_dragon_tongue.word_xp}% of a Speech level.',   # word_xp 5: picked (1.0.2)
        [E('spell_magnitude', up(N('good_reading_the_dragon_tongue.shout_damage')), t1=SHOUTS)]),
    'good_a_vampire_friend': ("A Vampire's Friend", 'You deal {good_a_vampire_friend.damage}% more damage to vampires and take {good_a_vampire_friend.taken}% less damage '
        'from them, and vampires you kill drop an extra pile of vampire dust.',
        damage_to(N('good_a_vampire_friend.damage'), VAMPIRES) + damage_from(N('good_a_vampire_friend.taken'), VAMPIRES)),
    'good_fire_and_flame': ('Fire and Flame', 'Fire spells are 50% stronger.',
        [E('spell_magnitude', up(N('good_fire_and_flame.damage')), t1=FIRE)]),
    'good_born_to_sneak': ('Born to Sneak', 'You are {good_born_to_sneak.detection}% harder to detect.', [E('detection', N('good_born_to_sneak.detection'), func='add')]),
    'good_the_useful_lockpick': ('The Useful Lockpick', 'Locks are {good_the_useful_lockpick.lockpick}% easier to pick, and you find {good_the_useful_lockpick.more_lockpicks}% more '
        'lockpicks in containers and on bodies.', [E('lockpick', up(N('good_the_useful_lockpick.lockpick')))]),
    'good_the_ice_cream_prank': ('Ice Cream Prank', 'Illusion spells cost {good_the_ice_cream_prank.cost}% less and cast {good_the_ice_cream_prank.cast}% faster.',
        [E('spell_cost', down(N('good_the_ice_cream_prank.cost')), t1=SCHOOL('Illusion'))]),
    'good_bending_the_world': ('Bending the World', 'Alteration spells are {good_bending_the_world.magnitude}% stronger and cost {good_bending_the_world.cost}% less.',
        [E('spell_magnitude', up(N('good_bending_the_world.magnitude')), t1=SCHOOL('Alteration')), E('spell_cost', down(N('good_bending_the_world.cost')), t1=SCHOOL('Alteration'))]),
    'good_scamps_for_chores': ('Scamps for Chores', 'Daedra summoning spells cost {good_scamps_for_chores.cost}% less and last {good_scamps_for_chores.duration}% longer, and '
        'you can summon one more daedra if that summoning spell is Apprentice or lower.',
        [E('spell_cost', down(N('good_scamps_for_chores.cost')), t1=SUMMON_DAEDRA), E('spell_duration', up(N('good_scamps_for_chores.duration')), t1=SUMMON_DAEDRA),
         E('summon_count', 1, func='add', t1=SUMMON_DAEDRA + APPRENTICE_OR_LOWER, prio=1)]),
    'good_mechanical_defenders': ('Dwemer Know-How', 'You improve weapons and armor {good_mechanical_defenders.bonus}% better, heavy armor gives {good_mechanical_defenders.bonus}% '
        'more protection, and in a full set of Dwemer armor you have 15 more armor.',
        [E('smithing', up(N('good_mechanical_defenders.bonus'))),
         E('armor_rating', up(N('good_mechanical_defenders.bonus')), t1=KW('ArmorHeavy') + [c('HasKeyword', 'ArmorShield', value=0)])]),
    'good_banisher_of_daedra': ('Banisher', 'Daedra deal 5% less damage to you.', damage_from(N('good_banisher_of_daedra.taken'), DAEDRA)),
    'good_feared_by_the_daedra': ('Feared by Daedra', 'You deal {good_feared_by_the_daedra.damage}% more damage to daedra and take {good_feared_by_the_daedra.taken}% less damage '
        'from them.', damage_to(N('good_feared_by_the_daedra.damage'), DAEDRA) + damage_from(N('good_feared_by_the_daedra.taken'), DAEDRA)),
    'good_around_the_world': ('Worldly', 'Persuasion is {good_around_the_world.persuade}% easier, and intimidation is {good_around_the_world.intimidate}% easier.',
        [E('intimidation', up(N('good_around_the_world.intimidate')))]),
    'good_kinship_with_the_dead': ('Kinship with the Dead', 'Your undead summons and raised dead have 10 more '
        'Health and deal 10 more damage.', []),
})
# perk entries are not allowed to be empty: these carriers are script carriers instead
for _oid in [o for o, v in PERKS.items() if o.startswith('good_') and not v[2]]:
    SCRIPT_CARRIERS[_oid] = PERKS.pop(_oid)[:2]
SCRIPT_CARRIERS.update({
    'good_foxy': ('Foxy', 'Foxes, rabbits, chickens and goats no longer run from you.'),
    'good_lost_in_a_dwemer_factory': ('Dwemer Friend', 'Dwemer constructs are friendly toward you and fight beside '
        'you.'),
    'good_a_werewolf_best_friend': ('Werewolf Rides', 'Melee weapons swing {good_a_werewolf_best_friend.swing}% faster.'),
})

SCRIPTS.update({
    'good_foxy':                     [('small_animals_calm', 1, None)],
    'good_lost_in_a_dwemer_factory': [('dwemer_friends', 1, None)],
    'good_kinship_with_the_dead':    [('summon_boost', 1, 'good_kinship_with_the_dead')],
    'good_one_with_the_snow':        [('summon_boost', 1, 'good_one_with_the_snow')],
    'good_the_ingredient_hunter':    [('ingredients', GOOD['ingredients_pct'], None),
                                      ('harvest_double', GOOD['harvest_double'], None)],
    'good_the_shooting_star':        [('cast_speed', N('good_the_shooting_star.cast'), None)],
    'good_a_vampire_friend':         [('vampire_dust', GOOD['vampire_dust'], None)],
    'good_the_useful_lockpick':      [('lockpicks', GOOD['lockpicks_pct'], None)],
    'good_the_ice_cream_prank':      [('school_cast', N('good_the_ice_cream_prank.cast'), 'Illusion')],
    'good_around_the_world':         [('persuade', N('good_around_the_world.persuade'), None)],
})
WATCHER_NEEDED |= {'vampire_dust', 'small_animals_calm', 'summon_boost'}
# Foxy: Kynareth's calm, but only for the small animals that run away (Rusted-1's "no longer flee")
FOXY_ANIMALS = ['FoxRace', 'HareRace', 'ChickenRace', 'GoatRace', 'GoatDomesticsRace']

# Your summons (the watcher puts these on them, like the Conquered ones). Only summons of this kind:
SUMMON_BOOST.update({
    'good_kinship_with_the_dead': ('Kinship with the Dead: Your Undead', [('fortify_health', 10)],
                                   [E('attack_damage', 10, func='add')]),
    'good_one_with_the_snow':     ('One with the Snow: Your Atronach', [],
                                   damage_to(N('good_one_with_the_snow.atronach_damage'), ()) + [E('incoming_damage', down(N('good_one_with_the_snow.atronach_taken')))]),
})
SUMMON_BOOST_KIND = {'good_kinship_with_the_dead': 'ActorTypeUndead',   # + raised dead (script)
                     'good_one_with_the_snow': 'AtronachFrostRace'}
for _k in ('good_kinship_with_the_dead', 'good_one_with_the_snow'):
    PERKS[summon_key(_k)] = (SUMMON_BOOST[_k][0], '', SUMMON_BOOST[_k][2])

# Vanilla spells a moment gives (added only if you don't know them; Reset removes only those it added)
VANILLA_SPELLS = {'good_joining_the_vigilants': ['BanishDaedra'], 'good_bending_the_world': ['Magelight']}

# 1.0 (2026-12-10): every Good moment is whole (Stage 4: chains, perks, Masteries, powers and research parts;
# chain_later.json empty), so all are 'all' - they had stayed 'part' since Stage 4 step 1.
B.update({
    'good_the_dragon_dreams':          ('Good: The Dragon Dreams', [], 'all'),
    'good_foxy':                       ('Good: Foxy', [], 'all'),
    'good_the_runaway_atronach':       ('Good: The Runaway Atronach', [('resist_fire', N('good_the_runaway_atronach.fire_resist'))], 'all'),
    'good_a_werewolf_best_friend':     ('Good: A Werewolf Best Friend', [('fortify_stamina', 20)] +
                                        melee_speed('good_weapon_speed_a', 10), 'all'),
    'good_heart_and_soul_healing':     ('Good: Heart and Soul Healing', [], 'all'),
    'good_lost_in_a_dwemer_factory':   ('Good: Lost in a Dwemer Factory', [], 'all'),
    'good_kinship_with_the_dead':      ('Good: Kinship with the Dead', [], 'all'),
    'good_the_lonely_khajiit_ghost':   ('Good: The Lonely Khajiit Ghost', [('resist_frost', N('good_the_lonely_khajiit_ghost.frost_resist'))], 'all'),
    'good_joining_the_vigilants':      ('Good: Joining the Vigilants', [], 'all'),
    'good_east_empire_sailor':         ('Good: East Empire Sailor', [('speed', N('good_east_empire_sailor.swim_speed'), 'swimming')], 'all'),
    'good_arrow_through_the_window':   ('Good: Arrow through the Window', [], 'all'),
    'good_the_freezing_argonian':      ('Good: The Freezing Argonian', [], 'all'),
    'good_watching_the_fighters':      ('Good: Watching the Fighters', melee_speed('good_weapon_speed_b', 10) +
                                        [('speed', 5, 'in_combat')], 'all'),
    'good_struck_by_lightning':        ('Good: Struck by Lightning', [('resist_shock', N('good_struck_by_lightning.shock_resist'))], 'all'),
    'good_the_ingredient_hunter':      ('Good: The Ingredient Hunter', [], 'all'),
    'good_the_shooting_star':          ('Good: The Shooting Star', [], 'all'),
    'good_throwing_hands':             ('Good: Throwing Hands', [], 'all'),
    'good_rage_against_the_dead':      ('Good: Rage against the Dead', [], 'all'),
    'good_one_with_the_snow':          ('Good: One with the Snow', [('resist_frost', N('good_one_with_the_snow.frost_resist'))], 'all'),
    'good_reading_the_dragon_tongue':  ('Good: Reading the Dragon Tongue', [('good_shout_recovery', N('good_reading_the_dragon_tongue.shout_recovery'))], 'all'),
    'good_a_vampire_friend':           ('Good: A Vampire Friend', [], 'all'),
    'good_pockets_and_pouches':        ('Good: Pockets and Pouches', [('fortify_carry', 50)], 'all'),
    'good_fire_and_flame':             ('Good: Fire and Flame', [('resist_fire', N('good_fire_and_flame.fire_resist'))], 'all'),
    'good_born_to_sneak':              ('Good: Born to Sneak', [('speed', N('good_born_to_sneak.speed'), 'sneaking')], 'all'),
    'good_the_useful_lockpick':        ('Good: The Useful Lockpick', [], 'all'),
    'good_the_ice_cream_prank':        ('Good: The Ice Cream Prank', [], 'all'),
    'good_bending_the_world':          ('Good: Bending the World', [], 'all'),
    'good_scamps_for_chores':          ('Good: Scamps for Chores', [], 'all'),
    'good_the_atronach_returns':       ('Good: The Atronach Returns', [('resist_fire', N('good_the_atronach_returns.fire_resist'))], 'all'),
    'good_foxy_s_spirit':              ("Good: Foxy's Spirit", [('fortify_magicka', 5)], 'all'),
    'good_mechanical_defenders':       ('Good: Mechanical Defenders', [('good_armor', 15, 'full_dwemer')], 'all'),
    'good_banisher_of_daedra':         ('Good: Banisher of Daedra', [], 'all'),
    'good_feared_by_the_daedra':       ('Good: Feared by the Daedra', [], 'all'),
    'good_around_the_world':           ('Good: Around the World', [], 'all'),
})
# Born to smith: its starting bonus (half materials, refunds) is in WhoAreYou.dll (0.25.0); 1.0: whole.
B['good_born_to_smith'] = ('Good: Born to Smith', [], 'all')
SCRIPT_CARRIERS['good_born_to_smith'] = ('Born to Smith', "Weapons and armor you make count toward this "
    "moment's goals. Its smithing bonus arrives in a later version.")
GOOD_NOT_YET = []

# ==========================================================================================
# GOOD CHAINS: goals and the choice (Stage 4 step 2). WAY_GoodChains (a second script on the player
# alias) counts, announces goals and shows the choice. The perks themselves are step 3.
# Counting starts when the story is written (decision 2), except word walls and base stats.
#   counter key -> (MCM row, kind, stat, second stat, actor value)
#   kind: event = counted by the script; stat = Skyrim's statistic(s) since the story was written;
#         all_stat = the statistic as it is; av = the base actor value; days = in-game days since
# ==========================================================================================
COUNTERS = [
    ('kill_dragon',     'Dragons killed ',               'event', '', '', ''),
    ('kill_undead',     'Undead killed ',                'event', '', '', ''),
    ('kill_vampire',    'Vampires killed ',              'event', '', '', ''),
    ('kill_bow',        'Kills with a bow ',             'event', '', '', ''),
    ('kill_melee',      'Kills with melee weapons ',     'event', '', '', ''),
    ('kill_two_handed', 'Kills with two-handed weapons ', 'event', '', '', ''),
    ('kill_one_handed', 'Kills with one-handed weapons ', 'event', '', '', ''),
    ('kill_unarmed',    'Unarmed kills ',                'event', '', '', ''),
    ('kill_shock',      'Kills with shock spells ',      'event', '', '', ''),
    ('kill_frost',      'Kills with frost spells ',      'event', '', '', ''),
    ('kill_fire',       'Kills with fire spells ',       'event', '', '', ''),
    ('summon_undead',   'Undead summoned ',            'event', '', '', ''),
    ('summon_daedra',   'Daedra summoned ',              'event', '', '', ''),
    ('cast_illusion',   'Illusion spells cast ',         'event', '', '', ''),
    ('cast_alteration', 'Alteration spells cast ',       'event', '', '', ''),
    ('gather',          'Ingredients gathered ',         'event', '', '', ''),
    ('heal',            'Health healed ',                'event', '', '', ''),
    ('brew_any',        'Potions and poisons brewed ',   'stat', 'Potions Mixed', 'Poisons Mixed', ''),
    ('brew_potion',     'Potions brewed ',               'stat', 'Potions Mixed', '', ''),
    ('brew_poison',     'Poisons brewed ',               'stat', 'Poisons Mixed', '', ''),
    ('smith',           'Weapons and armor made ',       'stat', 'Weapons Made', 'Armor Made', ''),
    ('locks',           'Locks picked ',                 'stat', 'Locks Picked', '', ''),
    ('words',           'Words of Power learned ',       'all_stat', 'Words Of Power Learned', '', ''),
    ('base_magicka',    'Base Magicka ',                 'av', '', '', 'Magicka'),
    ('base_stamina',    'Base Stamina ',                 'av', '', '', 'Stamina'),
    ('sneak',           'Sneak level ',                  'av', '', '', 'Sneak'),
    ('days',            'Days since your story began ',  'days', '', '', ''),
]
COUNTER_INDEX = {c[0]: i for i, c in enumerate(COUNTERS)}

# (option id, goal 1 counter, goal 1, A's counter, A's goal, B's counter, B's goal); no A/B = one goal, one perk.
# Numbers: the diagram's boxes (decision 10). Kinship's 250 counts the same way as its 100 (in combat).
GOOD_CHAINS = [
    ('good_the_dragon_dreams',         'kill_dragon', N('good_the_dragon_dreams.goal')),
    ('good_a_werewolf_best_friend',    'days', N('good_a_werewolf_best_friend.goal')),
    ('good_heart_and_soul_healing',    'heal', N('good_heart_and_soul_healing.goal')),
    ('good_the_lonely_khajiit_ghost',  'kill_undead', N('good_the_lonely_khajiit_ghost.goal')),
    ('good_kinship_with_the_dead',     'summon_undead', N('good_kinship_with_the_dead.goal'), 'summon_undead', N('good_kinship_with_the_dead.a_goal'), 'summon_undead', N('good_kinship_with_the_dead.b_goal')),
    ('good_arrow_through_the_window',  'kill_bow', N('good_arrow_through_the_window.goal'), 'kill_bow', N('good_arrow_through_the_window.a_goal'), 'kill_bow', N('good_arrow_through_the_window.b_goal')),
    ('good_the_freezing_argonian',     'brew_any', N('good_the_freezing_argonian.goal'), 'brew_potion', N('good_the_freezing_argonian.a_goal'), 'brew_poison', N('good_the_freezing_argonian.b_goal')),
    ('good_watching_the_fighters',     'kill_melee', N('good_watching_the_fighters.goal'), 'kill_two_handed', N('good_watching_the_fighters.a_goal'), 'kill_one_handed', N('good_watching_the_fighters.b_goal')),
    ('good_struck_by_lightning',       'kill_shock', N('good_struck_by_lightning.goal'), 'kill_shock', N('good_struck_by_lightning.a_goal'), 'kill_shock', N('good_struck_by_lightning.b_goal')),
    ('good_the_ingredient_hunter',     'gather', N('good_the_ingredient_hunter.goal'), 'gather', N('good_the_ingredient_hunter.a_goal'), 'gather', N('good_the_ingredient_hunter.b_goal')),
    ('good_the_shooting_star',         'base_magicka', N('good_the_shooting_star.goal'), 'base_magicka', N('good_the_shooting_star.a_goal'), 'base_magicka', N('good_the_shooting_star.b_goal')),
    ('good_throwing_hands',            'kill_unarmed', N('good_throwing_hands.goal'), 'kill_unarmed', N('good_throwing_hands.a_goal'), 'kill_unarmed', N('good_throwing_hands.b_goal')),
    ('good_rage_against_the_dead',     'kill_undead', N('good_rage_against_the_dead.goal'), 'kill_undead', N('good_rage_against_the_dead.a_goal'), 'kill_undead', N('good_rage_against_the_dead.b_goal')),
    ('good_one_with_the_snow',         'kill_frost', N('good_one_with_the_snow.goal'), 'kill_frost', N('good_one_with_the_snow.a_goal'), 'kill_frost', N('good_one_with_the_snow.b_goal')),
    ('good_born_to_smith',             'smith', N('good_born_to_smith.goal'), 'smith', N('good_born_to_smith.a_goal'), 'smith', N('good_born_to_smith.b_goal')),
    ('good_reading_the_dragon_tongue', 'words', N('good_reading_the_dragon_tongue.goal'), 'words', N('good_reading_the_dragon_tongue.a_goal'), 'words', N('good_reading_the_dragon_tongue.b_goal')),
    ('good_a_vampire_friend',          'kill_vampire', N('good_a_vampire_friend.goal'), 'kill_vampire', N('good_a_vampire_friend.a_goal'), 'kill_vampire', N('good_a_vampire_friend.b_goal')),
    ('good_pockets_and_pouches',       'base_stamina', N('good_pockets_and_pouches.goal'), 'base_stamina', N('good_pockets_and_pouches.a_goal'), 'base_stamina', N('good_pockets_and_pouches.b_goal')),
    ('good_fire_and_flame',            'kill_fire', N('good_fire_and_flame.goal'), 'kill_fire', N('good_fire_and_flame.a_goal'), 'kill_fire', N('good_fire_and_flame.b_goal')),
    ('good_born_to_sneak',             'sneak', N('good_born_to_sneak.goal'), 'sneak', N('good_born_to_sneak.a_goal'), 'sneak', N('good_born_to_sneak.b_goal')),
    ('good_the_useful_lockpick',       'locks', N('good_the_useful_lockpick.goal'), 'locks', N('good_the_useful_lockpick.a_goal'), 'locks', N('good_the_useful_lockpick.b_goal')),
    ('good_the_ice_cream_prank',       'cast_illusion', N('good_the_ice_cream_prank.goal'), 'cast_illusion', N('good_the_ice_cream_prank.a_goal'), 'cast_illusion', N('good_the_ice_cream_prank.b_goal')),
    ('good_bending_the_world',         'cast_alteration', N('good_bending_the_world.goal'), 'cast_alteration', N('good_bending_the_world.a_goal'), 'cast_alteration', N('good_bending_the_world.b_goal')),
    ('good_scamps_for_chores',         'summon_daedra', N('good_scamps_for_chores.goal'), 'summon_daedra', N('good_scamps_for_chores.a_goal'), 'summon_daedra', N('good_scamps_for_chores.b_goal')),
]
CHAIN_INDEX = {c[0]: i for i, c in enumerate(GOOD_CHAINS)}
CHAIN_TEST_ADD = 10       # Testing page: "Add 10 to the count"
# The choice pop-up: Rusted-1's perk texts from the diagram (typos fixed; Kinship's "150% longer" is
# 1.5 times as long, decision 13). option id -> (first perk, second perk)
CHAIN_CHOICES = {
    'good_kinship_with_the_dead': (
        'You have learned that preserving your undead can lead to the best outcomes, build them up, make them '
        'better. Make them more. Summoned and raised undead last {=1+good_kinship_with_the_dead.a_duration/100} '
        'times as long, have {good_kinship_with_the_dead.a_health_armor}% more health and armor, and deal '
        '{good_kinship_with_the_dead.a_damage}% more damage. You also gain +20 Magic.',
        'You have learned that throwing as many bodies at a problem is a great solution. You gain +2 to your '
        'summon limit, and raising a corpse with a novice or apprentice spell also raises two weak skeletons for '
        '30 seconds. In combat, your magic regenerates {good_kinship_with_the_dead.b_magicka_regen}% faster for '
        'each of your undead, and every 10 seconds there is a {good_kinship_with_the_dead.b_skeleton_chance}% '
        'chance a skeleton rises to help you for 30 seconds.'),
    'good_arrow_through_the_window': (
        'You have figured out that shooting someone a lot usually works at killing them quickly. You shoot bows '
        '{good_arrow_through_the_window.a_draw}% faster, deal {good_arrow_through_the_window.a_damage}% more '
        'damage, when you shoot you fire two arrows at once, but it only costs one to fire.',
        'Each shot is like a ballista shot, nailing the target exactly where you want it. Your arrows ignore '
        "{good_arrow_through_the_window.b_armor_pen}% of the target's armor, and your bows deal "
        '{good_arrow_through_the_window.b_damage}% more damage.'),
    'good_the_freezing_argonian': (
        'Your potions are prized above others. All brewed potions are {good_the_freezing_argonian.a_potency}% '
        'more powerful, and drinking one also restores 5 stamina, health, and magic to you.',
        'What better way to stop a target than by making them sicker than Peryite? Poisons deal '
        '{good_the_freezing_argonian.b_potency}% more damage, last for {good_the_freezing_argonian.b_duration}% '
        'longer. Enemies that die to your poisons vomit poison upon death, affecting all other enemies in a 5 '
        'meter radius with that poison.'),
    'good_watching_the_fighters': (
        'Two-handed weapons are the stuff. The big swings never cease to make you smile. Deal {good_watching_the_fighters.a_damage}% more damage with '
        'two-handed weapons, {good_watching_the_fighters.a_paralyze_chance}% chance to paralyze an enemy for 10 seconds when you hit them. You also have a {good_watching_the_fighters.a_fly_chance}% '
        'chance to send them flying when you hit them.',
        'One-handed weapons are easier to swing and handle. Deal {good_watching_the_fighters.b_damage}% more damage with one-handed weapons, when using '
        'a shield gain {good_watching_the_fighters.b_armor}% more armor, when dual wielding deal an additional {good_watching_the_fighters.b_dual_damage}% more damage, if you have a spell in '
        'one hand, that spell charges {good_watching_the_fighters.b_cast}% faster and you swing {good_watching_the_fighters.b_swing}% faster.'),
    'good_struck_by_lightning': (
        'You find that shock spells can do funny things to the human body. Hitting an enemy with a shock spell can '
        'paralyze them for 5 seconds. {good_struck_by_lightning.a_paralyze_chance}% chance of this happening.',
        'Your ability to maximize the output of your spells is shocking. Shock spells cost {good_struck_by_lightning.b_cost}% less, cast {good_struck_by_lightning.b_cast}% faster, '
        'when dual wielding the cost is reduced by an additional {good_struck_by_lightning.b_dual_cost}%.'),
    'good_the_ingredient_hunter': (
        'Making the most amount of potions and preserving materials is a solid strategy. Potions are '
        '{good_the_ingredient_hunter.a_potency}% stronger, and you now brew 3x more.',
        'Your ability to find more ingredients never ceases to amaze. Every plant you harvest gives 2X the '
        'ingredients, with a {good_the_ingredient_hunter.b_triple_chance}% chance of 3X, and containers and '
        'bodies hold {good_the_ingredient_hunter.b_more_ingredients}% more ingredients.'),
    'good_the_shooting_star': (
        'That rock inside you has started to get warm. Spells cost {good_the_shooting_star.a_cost}% less to cast, '
        'and gain +10 magic.',
        'The rock inside of you feels heavy. Damage spells deal {good_the_shooting_star.b_damage}% more damage, '
        'and all spells last {good_the_shooting_star.b_duration}% longer.'),
    'good_throwing_hands': (
        'Your punches hit far faster than they used to, unarmed attacks swing {good_throwing_hands.a_swing}% '
        'faster and unarmed power attacks cost {good_throwing_hands.a_stamina}% less stamina.',
        'Hit them hard. Unarmed attacks deal {good_throwing_hands.b_damage}% more damage and swing '
        '{good_throwing_hands.b_swing}% faster.'),
    'good_rage_against_the_dead': (
        'The undead make for great practice. Deal {good_rage_against_the_dead.a_damage}% more damage to them, and '
        'attack {good_rage_against_the_dead.a_attack_speed}% faster while a hostile one is within 5 meters of '
        'you.',
        'The undead are wary of your presence. While a hostile one is within 5 meters of you, it moves and '
        'attacks {good_rage_against_the_dead.b_slow}% slower and you take {good_rage_against_the_dead.b_taken}% '
        'less damage of every kind.'),
    'good_one_with_the_snow': (
        'You find that annoying your enemies with frost spells is really funny. Frost spells now make the enemy '
        'move {good_one_with_the_snow.a_slow}% slower for 10 seconds.',
        'You like the snow a lot more now. When entering combat a friendly frost atronach spawns next to you and '
        'helps you for 30 seconds. Frost spells cost {good_one_with_the_snow.b_cost}% less to cast.'),
    'good_born_to_smith': (
        'You figured out a way to make your gear lighter and save materials. Armor you wear weighs half of what '
        'it usually does, and when you make something at a forge, each kind of material has a '
        '{good_born_to_smith.a_refund_chance}% chance to come back.',
        'Your blades and armor are valued above most others. Any weapon or armor you make at a forge comes out '
        'Epic, and your improvements are {good_born_to_smith.b_improve}% stronger.'),
    'good_reading_the_dragon_tongue': (
        "Your Thu'ums recharge {good_reading_the_dragon_tongue.a_recovery}% faster, and every Word of Power you "
        "learn from a wall gives you {good_reading_the_dragon_tongue.word_xp*5}% of a Speech level instead of {good_reading_the_dragon_tongue.word_xp}%. "
        "Your Thu'ums also deal "
        '{good_reading_the_dragon_tongue.a_damage}% more damage.',
        "Your Thu'ums deal {good_reading_the_dragon_tongue.b_damage}% more damage and throw all targets off their "
        'feet for 5 seconds. They also recharge {good_reading_the_dragon_tongue.b_recovery}% faster.'),
    'good_a_vampire_friend': (
        "You've figured out vamps ain't so tough. You deal {good_a_vampire_friend.a_damage}% more damage to them "
        'and harvest 2X the amount of vampire dust.',
        'Your good looks put vampires to shame, you take {good_a_vampire_friend.b_taken}% less damage from them, '
        'and hostile vampires within 30 meters move {good_a_vampire_friend.b_slow}% slower.'),
    'good_pockets_and_pouches': (
        'You gain +50 carry weight and can now run and fast travel when over-encumbered, running that way is '
        '{good_pockets_and_pouches.a_run_slow}% slower than usual.',
        'All items under 10 pounds now weigh only 1 pound in your pack. You can fast travel when over-encumbered.'),
    'good_fire_and_flame': (
        'You find that the faster something is on fire the faster it goes away. Fire spells cast '
        '{good_fire_and_flame.a_cast}% faster and when dual wielding fire spells you move '
        '{good_fire_and_flame.a_dual_speed}% faster and they cost {good_fire_and_flame.a_dual_cost}% less when '
        'dual wielding.',
        'You like setting things on fire. Fire spells cost {good_fire_and_flame.b_cost}% less, and in combat you '
        'heal 5 health every 2 seconds for each enemy within 20 meters that is on fire.'),
    'good_born_to_sneak': (
        'Getting in and getting out fast you find is the best way to get something done. Move '
        '{good_born_to_sneak.a_speed}% faster when sneaking and are an additional '
        '{good_born_to_sneak.a_detection}% harder to detect.',
        'Slow and steady wins the race. You move {good_born_to_sneak.b_speed}% faster when sneaking, and are '
        '{good_born_to_sneak.b_detection}% harder to detect.'),
    'good_the_useful_lockpick': (
        'Lock-picking is an art, a way to express yourself. Locks are {good_the_useful_lockpick.a_lockpick}% '
        'easier to pick, and you are {good_the_useful_lockpick.a_detection}% harder to detect when lock-picking.',
        'Open damn you. When a lockpick breaks, there is a {good_the_useful_lockpick.b_open_chance}% chance the '
        'lock opens anyway.'),
    'good_the_ice_cream_prank': (
        'Making someone believe something for longer is the best way to go about things. Illusion spells last for '
        '{good_the_ice_cream_prank.a_duration}% longer, and cast {good_the_ice_cream_prank.a_cast}% faster.',
        'A quick and thoughtful distraction usually wins the day. Illusion spells cost '
        '{good_the_ice_cream_prank.b_cost}% less to cast, and those that work on an area cover a '
        '{good_the_ice_cream_prank.b_area}% bigger area.'),
    'good_bending_the_world': (
        'Drawing out the spells and making them last is your preference. Alteration spells last for '
        '{good_bending_the_world.a_duration}% longer and cost {good_bending_the_world.a_cost}% less, Magelight '
        'lasts an additional {good_bending_the_world.a_magelight}% longer.',
        'Engagements are shockingly short in practice, so having more powerful spells is far more helpful. '
        'Alteration spells are {good_bending_the_world.b_magnitude}% stronger, and while an Alteration armor '
        'spell (Oakflesh and the like) is on you, any enemy that hits you takes 15 points of damage.'),
    'good_scamps_for_chores': (
        'Your control and understanding of the daedra has made you and whatever you summon a force to be '
        'respected. Daedra summons have {good_scamps_for_chores.a_health_stamina}% more health and stamina, and '
        'deal {good_scamps_for_chores.a_damage}% more damage.',
        'Chaos and unpredictability rule the battle. Unlock the spell Minor Oblivion Gate, with a max of one gate '
        'open at a time. Summoning daedra also costs {good_scamps_for_chores.b_cost}% less, and those spells cast '
        '{good_scamps_for_chores.b_cast}% faster.'),
}
assert set(CHAIN_CHOICES) == {c[0] for c in GOOD_CHAINS if len(c) > 3}
for _i, _c in enumerate(GOOD_CHAINS):
    SCRIPTS.setdefault(_c[0], []).append(('good_chain', _i, None))
    assert all(k in COUNTER_INDEX for k in _c[1::2])
def chain_title(oid):
    return B[oid][0].replace('Good: ', '') if oid in B else oid.replace('good_', '').replace('_', ' ').capitalize()
# Kill and summon goals need the watcher (the hidden cloak: it sees kills and the player's summons).
CHAIN_NEEDS_WATCHER = {c[0] for c in GOOD_CHAINS if any(k.startswith(('kill_', 'summon_')) for k in c[1::2])}

# ==========================================================================================
# GOOD CHAINS' PERKS (Stage 4 step 3a): what you get when you choose a perk (A / B) and reach its
# Mastery (AM / BM); one-goal chains have only A. Built now: every part a perk or an ability can do,
# plus the script bonuses the mod already has. The rest (new script parts, powers, DLL research) comes
# in step 3b / 4 / 5 and is listed in CHAIN_LATER for the test list and the MCM.
# Masteries ADD to the chosen perk (you keep A when you get AM).
# Each part: an ability the chain script adds (hidden number effects + a carrier with the text),
# optional perk entries, optional script bonuses for WAY_PlayerAlias.AddBonus (what, value, who).
# ==========================================================================================
F['GetHealthPercentage'] = 430
EFFECTS.update({
    'chain_magicka': ('WAY_FxChainMagicka', 'EnchFortifyMagickaConstantSelf', None, 'Chain Magicka', ''),
    'chain_stamina': ('WAY_FxChainStamina', 'EnchFortifyStaminaConstantSelf', None, 'Chain Stamina', ''),
    'chain_carry': ('WAY_FxChainCarry', 'EnchFortifyCarryConstantSelf', None, 'Chain Carry Weight', ''),
    'chain_speed': ('WAY_FxChainSpeed', 'EnchFortifyHealthConstantSelf', 30, 'Chain Pace', ''),
    'chain_stamina_rate': ('WAY_FxChainStaminaRate', 'EnchFortifyStaminaRateConstantSelf', None, 'Chain Breath', ''),
    'chain_magicka_rate': ('WAY_FxChainMagickaRate', 'EnchFortifyMagickaRateConstantSelf', None, 'Chain Focus', ''),
    'chain_shout': ('WAY_FxChainShout', 'EnchFortifyShoutTimerConstantSelf', None, 'Chain Voice', ''),
    'chain_resist_frost': ('WAY_FxChainResistFrost', 'EnchResistFrostConstantSelf', None, 'Chain Frost Skin', ''),
})
EFFECT_SCALE['chain_shout'] = 0.01
ALWAYS_HIDDEN |= {'chain_magicka', 'chain_stamina', 'chain_carry', 'chain_speed', 'chain_stamina_rate',
                  'chain_magicka_rate', 'chain_shout', 'chain_resist_frost'}
SPEED_KEYS |= {'chain_speed'}
EFFECT_CONDITIONS['unarmed'] = UNARMED

ONE_HANDED = KW('WeapTypeSword', 'WeapTypeWarAxe', 'WeapTypeMace', 'WeapTypeDagger')
SHIELD_HELD = [c('GetEquippedItemType', 0, '==', 10)]          # left hand: a shield
DUAL_ONE_HANDED = [c('GetEquippedItemType', 0, '>=', 1), c('GetEquippedItemType', 0, '<=', 4),
                   c('GetEquippedItemType', 1, '>=', 1), c('GetEquippedItemType', 1, '<=', 4)]
ABOVE_HALF = [c('GetHealthPercentage', 0, '>', 0.5)]
MAKING_POISON = [(501, 'MagicAlchHarmful', '==', 1.0, False), (500, 0, '==', 1.0, False)]   # as Mephala
POWER_ATTACK = [c('IsPowerAttacking')]
MAGELIGHT = or_all([c('GetIsID', 'Magelight'), kind('thrown_light', 'SpellHasKeyword')])   # + any thrown light (0.37.0)

# Hit spells for the chain perks (like the starting ones). The slow is vanilla's frost-enchantment slow.
HIT_SPELLS.update({
    'WAY_SpChainParalyze10': ('Stunned', [('ParalysisFFContact', 0, 10)]),
})
def slow_spell(pct):
    """The 10-second slow a hit gives, one spell per strength (named by it, so a balance change makes its own)."""
    edid = 'WAY_SpChainSlow%d' % round(pct)
    HIT_SPELLS.setdefault(edid, ('Slowed', [('FrostSlowFFContact', pct, 10)]))
    return edid
for _k in ('good_arrow_through_the_window.bm_slow', 'good_watching_the_fighters.am_slow', 'good_throwing_hands.bm_slow'):
    slow_spell(N(_k))
def on_hit(spell, pct, weapon=(), me=()):
    return E('hit_spell', spell, func='spell', t0=CHANCE(pct) + list(me), t1=weapon)

CHAIN_PARTS = ('a', 'am', 'b', 'bm')
def chain_key(oid, part):
    return 'chain_' + oid[5:] + '_' + part

# (chain option id, part) -> (name, text, [(effect key, number, condition)], [perk entries], [scripts])
CHAIN_PERKS = {
    # ---- Kinship with the dead
    ('good_kinship_with_the_dead', 'a'): ('Kinship: Build Them Up',
        'Your summoned and raised undead last 50% longer and deal 10% more damage. You have 20 more Magicka.',
        [('chain_magicka', 20)], [E('spell_duration', up(N('good_kinship_with_the_dead.a_duration')), t1=SUMMON_UNDEAD)],
        [('summon_boost', 1, 'chain_kinship_a')]),
    ('good_kinship_with_the_dead', 'b'): ('Kinship: More Bodies', 'You can have two more summons at once.',
        [], [E('summon_count', 2, func='add', prio=2)], []),
    # ---- Arrow through the window
    ('good_arrow_through_the_window', 'a'): ('Arrow: Quick Draw', 'Bows deal 10% more damage.',
        [], [E('attack_damage', up(N('good_arrow_through_the_window.a_damage')), t1=BOW)], []),
    ('good_arrow_through_the_window', 'b'): ('Arrow: Piercing Shots',
        "Bows deal {good_arrow_through_the_window.b_damage}% more damage, and your arrows ignore {good_arrow_through_the_window.b_armor_pen}% of the target's armor.",
        [], [E('attack_damage', up(N('good_arrow_through_the_window.b_damage')), t1=BOW), E('target_armor', down(N('good_arrow_through_the_window.b_armor_pen')), t1=BOW)], []),
    ('good_arrow_through_the_window', 'bm'): ('Arrow Mastery: Crippling Shots',
        'Bows deal 30% more damage and arrows 10% more. An arrow that hits has a 20% chance to knock the enemy '
        'down for 4 seconds and a 15% chance to slow them by 15% for 10 seconds.',
        [], [E('attack_damage', up(N('good_arrow_through_the_window.bm_damage')), t1=BOW), E('attack_damage', up(N('good_arrow_through_the_window.bm_arrow_damage')), t1=BOW),
             on_hit('WAY_SpArrowKnockdown', N('good_arrow_through_the_window.bm_knockdown_chance'), BOW), on_hit(slow_spell(N('good_arrow_through_the_window.bm_slow')), N('good_arrow_through_the_window.bm_slow_chance'), BOW)], []),
    # ---- The freezing Argonian
    ('good_the_freezing_argonian', 'a'): ("Argonian: The Healer's Brew", 'Potions you make are 20% stronger.',
        [], [E('alchemy', up(N('good_the_freezing_argonian.a_potency')), t0=MAKING_POTION)], []),
    ('good_the_freezing_argonian', 'am'): ("Argonian Mastery: The Healer's Art",
        'Potions you make are 30% stronger again.', [], [E('alchemy', up(N('good_the_freezing_argonian.am_potency')), t0=MAKING_POTION)], []),
    ('good_the_freezing_argonian', 'b'): ("Argonian: The Poisoner's Brew", 'Poisons you make are 30% stronger.',
        [], [E('alchemy', up(N('good_the_freezing_argonian.b_potency')), t0=MAKING_POISON)], []),
    # ---- Watching the fighters
    ('good_watching_the_fighters', 'a'): ('Fighters: Two-Handed',
        'Two-handed weapons deal 30% more damage, and each hit has a 15% chance to paralyze the enemy for '
        '10 seconds.', [], [E('attack_damage', up(N('good_watching_the_fighters.a_damage')), t1=TWO_HANDED),
                            on_hit('WAY_SpChainParalyze10', N('good_watching_the_fighters.a_paralyze_chance'), TWO_HANDED)], []),
    ('good_watching_the_fighters', 'am'): ('Fighters Mastery: Two-Handed',
        'Two-handed weapons deal 20% more damage again, and every hit slows the enemy by 20% for 10 seconds.',
        [], [E('attack_damage', up(N('good_watching_the_fighters.am_damage')), t1=TWO_HANDED), on_hit(slow_spell(N('good_watching_the_fighters.am_slow')), 100, TWO_HANDED)], []),
    ('good_watching_the_fighters', 'b'): ('Fighters: One-Handed',
        'One-handed weapons deal 25% more damage, and 15% more again when you hold one in each hand. With a '
        'shield your armor is 15% better.',
        [], [E('attack_damage', up(N('good_watching_the_fighters.b_damage')), t1=ONE_HANDED), E('attack_damage', up(N('good_watching_the_fighters.b_dual_damage')), t0=DUAL_ONE_HANDED, t1=ONE_HANDED),
             E('armor_rating', up(N('good_watching_the_fighters.b_armor')), t0=SHIELD_HELD)], []),
    # ---- Struck by lightning
    ('good_struck_by_lightning', 'b'): ('Lightning: Cheap Sparks', 'Shock spells cost 10% less.',
        [], [E('spell_cost', down(N('good_struck_by_lightning.b_cost')), t1=SHOCK)], []),
    ('good_struck_by_lightning', 'bm'): ('Lightning Mastery: The Storm',
        'Shock spells cost 20% less and are 20% stronger, and 15% stronger again against enemies above half '
        'Health.', [], [E('spell_cost', down(N('good_struck_by_lightning.bm_cost')), t1=SHOCK), E('spell_magnitude', up(N('good_struck_by_lightning.bm_damage')), t1=SHOCK),
                        E('spell_magnitude', up(N('good_struck_by_lightning.bm_healthy_damage')), t1=SHOCK, t2=ABOVE_HALF)], []),
    # ---- The ingredient hunter
    ('good_the_ingredient_hunter', 'a'): ('Hunter: Strong Brews', 'Potions you make are 50% stronger.',
        [], [E('alchemy', up(N('good_the_ingredient_hunter.a_potency')), t0=MAKING_POTION)], []),
    ('good_the_ingredient_hunter', 'b'): ('Hunter: Full Baskets',
        'Every plant you harvest gives double, and containers and bodies hold 50% more ingredients again.',
        [], [], [('harvest_double', 100 - N('good_the_ingredient_hunter.double_chance'), None),   # every plant: on top of the start's chance
             ('ingredients', N('good_the_ingredient_hunter.b_more_ingredients'), None)]),
    # ---- The shooting star
    ('good_the_shooting_star', 'a'): ('Star: Thrifty Magic', 'Spells cost {good_the_shooting_star.a_cost}% less, and you have 10 more Magicka.',
        [('chain_magicka', 10)], [E('spell_cost', down(N('good_the_shooting_star.a_cost')))], []),
    ('good_the_shooting_star', 'am'): ('Star Mastery: The Wellspring',
        'You have 50 more Magicka, it regenerates {good_the_shooting_star.am_magicka_regen}% faster, spells cost {good_the_shooting_star.am_cost}% less and cast {good_the_shooting_star.am_cast}% faster.',
        [('chain_magicka', 50), ('chain_magicka_rate', N('good_the_shooting_star.am_magicka_regen'))], [E('spell_cost', down(N('good_the_shooting_star.am_cost')))], [('cast_speed', N('good_the_shooting_star.am_cast'), None)]),
    ('good_the_shooting_star', 'b'): ('Star: Bright Magic', 'Damage spells deal {good_the_shooting_star.b_damage}% more damage, and spells last '
        '{good_the_shooting_star.b_duration}% longer.', [], [E('spell_magnitude', up(N('good_the_shooting_star.b_damage')), t1=DAMAGE_SPELL), E('spell_duration', up(N('good_the_shooting_star.b_duration')))], []),
    ('good_the_shooting_star', 'bm'): ('Star Mastery: The Comet', 'Damage spells deal 25% more damage, and spells '
        'last 30% longer.', [], [E('spell_magnitude', up(N('good_the_shooting_star.bm_damage')), t1=DAMAGE_SPELL), E('spell_duration', up(N('good_the_shooting_star.bm_duration')))], []),
    # ---- Throwing hands
    ('good_throwing_hands', 'a'): ('Hands: Light Feet', 'Unarmed power attacks cost 5% less Stamina.',
        [], [E('power_attack_stamina', down(N('good_throwing_hands.a_stamina')), t0=UNARMED)], []),
    ('good_throwing_hands', 'am'): ('Hands Mastery: Whirlwind',
        'With empty hands you move 20% faster, deal 10% more unarmed damage, and power attacks cost 20% less '
        'Stamina.', [('chain_speed', N('good_throwing_hands.am_speed'), 'unarmed')],
        [E('attack_damage', up(N('good_throwing_hands.am_damage')), t0=UNARMED), E('power_attack_stamina', down(N('good_throwing_hands.am_stamina')), t0=UNARMED)], []),
    ('good_throwing_hands', 'b'): ('Hands: Heavy Fists', 'Unarmed attacks deal 15% more damage.',
        [], [E('attack_damage', up(N('good_throwing_hands.b_damage')), t0=UNARMED)], []),
    ('good_throwing_hands', 'bm'): ('Hands Mastery: Iron Fists',
        'Unarmed attacks deal {good_throwing_hands.bm_damage}% more damage and slow the enemy by {good_throwing_hands.bm_slow}% for 10 seconds, with a {good_throwing_hands.bm_paralyze_chance}% chance to '
        "paralyze them for 10 seconds. Unarmed power attacks deal {good_throwing_hands.bm_power_damage}% more and ignore {good_throwing_hands.bm_armor_pen}% of the target's armor.",
        [], [E('attack_damage', up(N('good_throwing_hands.bm_damage')), t0=UNARMED), on_hit(slow_spell(N('good_throwing_hands.bm_slow')), 100, me=UNARMED),
             on_hit('WAY_SpChainParalyze10', N('good_throwing_hands.bm_paralyze_chance'), me=UNARMED),
             E('power_attack_damage', up(N('good_throwing_hands.bm_power_damage')), t0=UNARMED), E('target_armor', down(N('good_throwing_hands.bm_armor_pen')), t0=UNARMED + POWER_ATTACK)], []),
    # ---- Rage against the dead
    ('good_rage_against_the_dead', 'a'): ('Rage: Grave Hatred', 'You deal 10% more damage to the undead.',
        [], damage_to(N('good_rage_against_the_dead.a_damage'), UNDEAD), []),
    ('good_rage_against_the_dead', 'am'): ('Rage Mastery: The Undying Hunter',
        "You deal 40% more damage to the undead, and your attacks ignore 30% of their armor.",
        [], damage_to(N('good_rage_against_the_dead.am_damage'), UNDEAD) + [E('target_armor', down(N('good_rage_against_the_dead.am_armor_pen')), t2=UNDEAD)], []),
    ('good_rage_against_the_dead', 'b'): ('Rage: Grave Ward', 'The undead deal 10% less damage to you.',
        [], damage_from(10, UNDEAD), []),
    # ---- One with the snow
    ('good_one_with_the_snow', 'am'): ('Snow Mastery: Deep Winter', 'Frost spells cost 30% less.',
        [], [E('spell_cost', down(N('good_one_with_the_snow.am_cost')), t1=FROST)], []),
    ('good_one_with_the_snow', 'b'): ('Snow: Winter Friends', 'Frost spells cost 15% less.',
        [], [E('spell_cost', down(N('good_one_with_the_snow.b_cost')), t1=FROST)], []),
    ('good_one_with_the_snow', 'bm'): ('Snow Mastery: The Frozen Heart', 'You take 30% less frost damage.',
        [('chain_resist_frost', N('good_one_with_the_snow.bm_frost_resist'))], [], []),
    # ---- Reading the dragon tongue
    ('good_reading_the_dragon_tongue', 'a'): ('Tongue: Quick Voice',
        'Shouts recharge 25% faster and deal 5% more damage.',
        [('chain_shout', N('good_reading_the_dragon_tongue.a_recovery'))], [E('spell_magnitude', up(N('good_reading_the_dragon_tongue.a_damage')), t1=SHOUTS)], []),
    ('good_reading_the_dragon_tongue', 'am'): ('Tongue Mastery: The Endless Voice',
        'Shouts recharge {good_reading_the_dragon_tongue.am_recovery}% faster again and deal {good_reading_the_dragon_tongue.am_damage}% more damage.',
        [('chain_shout', N('good_reading_the_dragon_tongue.am_recovery'))], [E('spell_magnitude', up(N('good_reading_the_dragon_tongue.am_damage')), t1=SHOUTS)], []),
    ('good_reading_the_dragon_tongue', 'b'): ('Tongue: Thunder Voice',
        'Shouts deal 25% more damage and recharge 5% faster.',
        [('chain_shout', N('good_reading_the_dragon_tongue.b_recovery'))], [E('spell_magnitude', up(N('good_reading_the_dragon_tongue.b_damage')), t1=SHOUTS)], []),
    ('good_reading_the_dragon_tongue', 'bm'): ('Tongue Mastery: The Storm Voice', 'Shouts deal {good_reading_the_dragon_tongue.bm_damage}% more damage again.',
        [], [E('spell_magnitude', up(N('good_reading_the_dragon_tongue.bm_damage')), t1=SHOUTS)], []),
    # ---- A vampire friend
    ('good_a_vampire_friend', 'a'): ('Vampire: Ash Collector',
        'You deal {good_a_vampire_friend.a_damage}% more damage to vampires, and they leave twice as much vampire dust.',
        [], damage_to(N('good_a_vampire_friend.a_damage'), VAMPIRES), [('vampire_dust', 1, None)]),
    ('good_a_vampire_friend', 'am'): ('Vampire Mastery: Ash Hoarder',
        'You deal 20% more damage to vampires again, and they leave four times as much vampire dust.',
        [], damage_to(N('good_a_vampire_friend.am_damage'), VAMPIRES), [('vampire_dust', 2, None)]),
    ('good_a_vampire_friend', 'b'): ('Vampire: Old Friends', 'Vampires deal 10% less damage to you.',
        [], damage_from(N('good_a_vampire_friend.b_taken'), VAMPIRES), []),
    # ---- Pockets and pouches
    ('good_pockets_and_pouches', 'a'): ('Pockets: Deep Pockets', 'You can carry 50 more.', [('chain_carry', 50)], [], []),
    ('good_pockets_and_pouches', 'am'): ('Pockets Mastery: Bottomless Bags', 'You can carry 100 more again.',
        [('chain_carry', 100)], [], []),
    # ---- Fire and flame
    ('good_fire_and_flame', 'am'): ('Flame Mastery: Wildfire', 'Fire spells cost 40% less and are 15% stronger.',
        [], [E('spell_cost', down(N('good_fire_and_flame.am_cost')), t1=FIRE), E('spell_magnitude', up(N('good_fire_and_flame.am_damage')), t1=FIRE)], []),
    ('good_fire_and_flame', 'b'): ('Flame: Kindling', 'Fire spells cost 15% less.',
        [], [E('spell_cost', down(N('good_fire_and_flame.b_cost')), t1=FIRE)], []),
    ('good_fire_and_flame', 'bm'): ('Flame Mastery: Pure Burn', 'Fire spells are 30% stronger and last 25% longer.',
        [], [E('spell_magnitude', up(N('good_fire_and_flame.bm_damage')), t1=FIRE), E('spell_duration', up(N('good_fire_and_flame.bm_duration')), t1=FIRE)], []),
    # ---- Born to sneak
    ('good_born_to_sneak', 'a'): ('Sneak: Quick Shadow', 'You sneak {good_born_to_sneak.a_speed}% faster and are {good_born_to_sneak.a_detection}% harder to detect.',
        [('chain_speed', N('good_born_to_sneak.a_speed'), 'sneaking')], [E('detection', N('good_born_to_sneak.a_detection'), func='add')], []),
    ('good_born_to_sneak', 'am'): ('Sneak Mastery: The Quick Shadow',
        'You sneak 35% faster again and are 10% harder to detect again.',
        [('chain_speed', N('good_born_to_sneak.am_speed'), 'sneaking')], [E('detection', N('good_born_to_sneak.am_detection'), func='add')], []),
    ('good_born_to_sneak', 'b'): ('Sneak: Unseen', 'You sneak {good_born_to_sneak.b_speed}% faster and are {good_born_to_sneak.b_detection}% harder to detect.',
        [('chain_speed', N('good_born_to_sneak.b_speed'), 'sneaking')], [E('detection', N('good_born_to_sneak.b_detection'), func='add')], []),
    ('good_born_to_sneak', 'bm'): ('Sneak Mastery: The Unseen', 'You are 30% harder to detect again and sneak 5% '
        'faster again.', [('chain_speed', N('good_born_to_sneak.bm_speed'), 'sneaking')], [E('detection', N('good_born_to_sneak.bm_detection'), func='add')], []),
    # ---- The useful lockpick
    ('good_the_useful_lockpick', 'a'): ('Lockpick: Light Touch', 'Locks are 20% easier to pick.',
        [], [E('lockpick', up(N('good_the_useful_lockpick.a_lockpick')))], []),
    ('good_the_useful_lockpick', 'am'): ('Lockpick Mastery: Master Touch', 'Locks are 35% easier to pick again.',
        [], [E('lockpick', up(N('good_the_useful_lockpick.am_lockpick')))], []),
    # ---- The ice cream prank
    ('good_the_ice_cream_prank', 'a'): ('Prank: Lasting Tricks', 'Illusion spells last {good_the_ice_cream_prank.a_duration}% longer and cast {good_the_ice_cream_prank.a_cast}% faster.',
        [], [E('spell_duration', up(N('good_the_ice_cream_prank.a_duration')), t1=SCHOOL('Illusion'))], [('school_cast', N('good_the_ice_cream_prank.a_cast'), 'Illusion')]),
    ('good_the_ice_cream_prank', 'am'): ('Prank Mastery: The Long Joke', 'Illusion spells last 50% longer again.',
        [], [E('spell_duration', up(N('good_the_ice_cream_prank.am_duration')), t1=SCHOOL('Illusion'))], []),
    ('good_the_ice_cream_prank', 'b'): ('Prank: Cheap Tricks', 'Illusion spells cost 20% less.',
        [], [E('spell_cost', down(N('good_the_ice_cream_prank.b_cost')), t1=SCHOOL('Illusion'))], []),
    ('good_the_ice_cream_prank', 'bm'): ('Prank Mastery: Free Tricks', 'Illusion spells cost 25% less again.',
        [], [E('spell_cost', down(N('good_the_ice_cream_prank.bm_cost')), t1=SCHOOL('Illusion'))], []),
    # ---- Bending the world
    ('good_bending_the_world', 'a'): ('Bending: Lasting Change',
        'Alteration spells last {good_bending_the_world.a_duration}% longer and cost {good_bending_the_world.a_cost}% less, and Magelight lasts {good_bending_the_world.a_magelight}% longer.',
        [], [E('spell_duration', up(N('good_bending_the_world.a_duration')), t1=SCHOOL('Alteration')), E('spell_cost', down(N('good_bending_the_world.a_cost')), t1=SCHOOL('Alteration')),
             E('spell_duration', up(N('good_bending_the_world.a_magelight')), t1=MAGELIGHT)], []),
    ('good_bending_the_world', 'am'): ('Bending Mastery: Lasting World',
        'Alteration spells last {good_bending_the_world.am_duration}% longer again and cost {good_bending_the_world.am_cost}% less again, and Magelight lasts {good_bending_the_world.am_magelight}% longer.',
        [], [E('spell_duration', up(N('good_bending_the_world.am_duration')), t1=SCHOOL('Alteration')), E('spell_cost', down(N('good_bending_the_world.am_cost')), t1=SCHOOL('Alteration')),
             E('spell_duration', up(N('good_bending_the_world.am_magelight')), t1=MAGELIGHT)], []),
    ('good_bending_the_world', 'b'): ('Bending: Strong Change', 'Alteration spells are 20% stronger.',
        [], [E('spell_magnitude', up(N('good_bending_the_world.b_magnitude')), t1=SCHOOL('Alteration'))], []),
    ('good_bending_the_world', 'bm'): ('Bending Mastery: Strong World', 'Alteration spells are 30% stronger again.',
        [], [E('spell_magnitude', up(N('good_bending_the_world.bm_magnitude')), t1=SCHOOL('Alteration'))], []),
    # ---- Scamps for chores
    ('good_scamps_for_chores', 'a'): ('Scamps: Strong Helpers', 'Your summoned daedra deal 15% more damage.',
        [], [], [('summon_boost', 1, 'chain_scamps_a')]),
    ('good_scamps_for_chores', 'am'): ('Scamps Mastery: The Household',
        'You can summon one more daedra, daedra summons last 25% longer, and your summoned daedra deal 30% more '
        'damage.', [], [E('summon_count', 1, func='add', t1=SUMMON_DAEDRA, prio=2),
                        E('spell_duration', up(N('good_scamps_for_chores.am_duration')), t1=SUMMON_DAEDRA)], [('summon_boost', 1, 'chain_scamps_am')]),
    ('good_scamps_for_chores', 'b'): ('Scamps: Cheap Gates', 'Daedra summoning spells cost 15% less.',
        [], [E('spell_cost', down(N('good_scamps_for_chores.b_cost')), t1=SUMMON_DAEDRA)], []),
    # ---- the one-goal chains (their perk is 'a')
    ('good_the_dragon_dreams', 'a'): ('Dragon Dreams: Dragonbane',
        'You deal {good_the_dragon_dreams.a_damage}% more damage to dragons, and their breath hurts you {good_the_dragon_dreams.a_breath}% less.',
        [], damage_to(N('good_the_dragon_dreams.a_damage'), DRAGONS) + [E('incoming_spell', down(N('good_the_dragon_dreams.a_breath')), t1=DRAGON_BREATH)], []),
    ('good_a_werewolf_best_friend', 'a'): ("Werewolf: The Pack's Breath",
        'You have 20 more Stamina, and it regenerates {good_a_werewolf_best_friend.a_stamina_regen}% faster.',
        [('chain_stamina', 20), ('chain_stamina_rate', N('good_a_werewolf_best_friend.a_stamina_regen'))], [], []),
    ('good_heart_and_soul_healing', 'a'): ('Heart and Soul: The Healer',
        'Restoration spells cost 10% less, and healing spells heal 15% more.',
        [], [E('spell_cost', down(N('good_heart_and_soul_healing.a_cost')), t1=SCHOOL('Restoration')), E('spell_magnitude', up(N('good_heart_and_soul_healing.a_heal')), t1=HEALING)], []),
    ('good_the_lonely_khajiit_ghost', 'a'): ("Khajiit Ghost: The Ghost's Ward", 'The undead deal 30% less damage to you.',
        [], damage_from(N('good_the_lonely_khajiit_ghost.a_undead_taken'), UNDEAD), []),
}
# Your summons get these (the watcher puts them on, like the starting ones)
SUMMON_BOOST.update({
    'chain_kinship_a': ('Kinship: Your Undead', [], damage_to(N('good_kinship_with_the_dead.a_damage'), ())),
    'chain_scamps_a': ('Scamps: Your Daedra', [], damage_to(N('good_scamps_for_chores.a_damage'), ())),
    'chain_scamps_am': ('Scamps Mastery: Your Daedra', [], damage_to(N('good_scamps_for_chores.am_damage'), ())),
})
SUMMON_BOOST_KIND.update({'chain_kinship_a': 'ActorTypeUndead', 'chain_scamps_a': 'ActorTypeDaedra',
                          'chain_scamps_am': 'ActorTypeDaedra'})
for _k in ('chain_kinship_a', 'chain_scamps_a', 'chain_scamps_am'):
    PERKS[summon_key(_k)] = (SUMMON_BOOST[_k][0], '', SUMMON_BOOST[_k][2])
for (_oid, _part), (_name, _text, _effs, _entries, _scripts) in CHAIN_PERKS.items():
    if _entries:
        PERKS[chain_key(_oid, _part)] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[chain_key(_oid, _part)] = (_name, _text)

# What each part still lacks (step 3b: scripts; 4: powers and spells; 5: research). A part not in
# CHAIN_PERKS is all "later". Shown in the test list and the MCM.
CHAIN_LATER = {
    ('good_kinship_with_the_dead', 'a'): '+30% Health and armor for your undead',
    ('good_kinship_with_the_dead', 'am'): 'the Summon the Legion power',
    ('good_kinship_with_the_dead', 'b'): 'double undead from Novice and Apprentice spells, Magicka regeneration per '
        'undead, the skeleton helpers',
    ('good_kinship_with_the_dead', 'bm'): 'the Summon the Swarm power',
    ('good_arrow_through_the_window', 'a'): '25% faster shooting, two arrows per shot',
    ('good_arrow_through_the_window', 'am'): '30% faster shooting, five arrows per shot',
    ('good_arrow_through_the_window', 'bm'): 'the 30% chance to disarm',
    ('good_the_freezing_argonian', 'a'): 'potions also restoring 5 Health, Stamina and Magicka',
    ('good_the_freezing_argonian', 'am'): 'potions lasting 15% longer and shared with allies within 10 m',
    ('good_the_freezing_argonian', 'b'): 'poisons lasting 15% longer and spreading from kills',
    ('good_the_freezing_argonian', 'bm'): 'stronger poisons that spread on hit',
    ('good_watching_the_fighters', 'a'): 'the 5% chance to send enemies flying',
    ('good_watching_the_fighters', 'am'): 'power attacks knocking down everyone within 5 m',
    ('good_watching_the_fighters', 'b'): 'faster charging and swinging with a spell in the other hand',
    ('good_watching_the_fighters', 'bm'): 'Whittled',
    ('good_struck_by_lightning', 'a'): 'the 10% chance to paralyze',
    ('good_struck_by_lightning', 'am'): 'Magicka drain, paralysis, explosions and the instant kill',
    ('good_struck_by_lightning', 'b'): 'casting 5% faster, cheaper when dual-wielding',
    ('good_struck_by_lightning', 'bm'): 'casting 20% faster',
    ('good_the_ingredient_hunter', 'a'): 'brewing three at once',
    ('good_the_ingredient_hunter', 'am'): 'brewing five at once, ingredients back',
    ('good_the_ingredient_hunter', 'b'): 'the 10% chance of triple',
    ('good_the_ingredient_hunter', 'bm'): 'triple to quintuple harvests',
    ('good_the_shooting_star', 'am'): 'the Second Heart',
    ('good_the_shooting_star', 'bm'): 'atronachs from spell kills, the dual-wielding aura, the Second Heart',
    ('good_throwing_hands', 'a'): 'swinging 15% faster',
    ('good_throwing_hands', 'am'): 'swinging 30% faster',
    ('good_throwing_hands', 'b'): 'swinging 5% faster',
    ('good_rage_against_the_dead', 'a'): 'attacking the undead 5% faster',
    ('good_rage_against_the_dead', 'am'): 'healing from undead kills, moving and attacking faster',
    ('good_rage_against_the_dead', 'b'): 'slowing the undead near you',
    ('good_rage_against_the_dead', 'bm'): 'the sun aura and turning the undead',
    ('good_one_with_the_snow', 'a'): 'the 15% slow from frost spells',
    ('good_one_with_the_snow', 'am'): 'the 60% slow, Stamina drain, casting 20% faster',
    ('good_one_with_the_snow', 'b'): 'the frost atronach when combat starts',
    ('good_one_with_the_snow', 'bm'): 'the atronach and ice wraith power, exploding kills',
    ('good_born_to_smith', 'a'): 'all of it (research)',
    ('good_born_to_smith', 'am'): 'all of it (research)',
    ('good_born_to_smith', 'b'): 'all of it (research)',
    ('good_born_to_smith', 'bm'): 'all of it (research)',
    ('good_reading_the_dragon_tongue', 'a'): 'more Speech experience from word walls',
    ('good_reading_the_dragon_tongue', 'b'): 'shouts knocking everyone down',
    ('good_reading_the_dragon_tongue', 'bm'): 'the dragon priest',
    ('good_a_vampire_friend', 'am'): 'moving and attacking faster against vampires',
    ('good_a_vampire_friend', 'b'): 'vampires moving slower',
    ('good_a_vampire_friend', 'bm'): 'all of it (vampires switching sides)',
    ('good_pockets_and_pouches', 'a'): 'running and fast travel while over-encumbered (research)',
    ('good_pockets_and_pouches', 'am'): 'cheaper running while over-encumbered (research)',
    ('good_pockets_and_pouches', 'b'): 'all of it (item weights, research)',
    ('good_pockets_and_pouches', 'bm'): 'all of it (item weights, research)',
    ('good_fire_and_flame', 'a'): 'all of it (casting faster, the dual-wielding parts)',
    ('good_fire_and_flame', 'am'): 'casting 30% faster, the dual-wielding parts',
    ('good_fire_and_flame', 'b'): 'healing from burning enemies',
    ('good_fire_and_flame', 'bm'): 'the Pure burn effect, flame atronachs, casting 10% faster',
    ('good_born_to_sneak', 'am'): 'the burst of speed when you crouch',
    ('good_born_to_sneak', 'bm'): 'vanishing when you crouch',
    ('good_the_useful_lockpick', 'a'): 'being harder to detect while picking',
    ('good_the_useful_lockpick', 'am'): 'being invisible while picking',
    ('good_the_useful_lockpick', 'b'): 'all of it (research)',
    ('good_the_useful_lockpick', 'bm'): 'all of it (research)',
    ('good_the_ice_cream_prank', 'am'): 'courage for allies, fleeing enemies',
    ('good_the_ice_cream_prank', 'b'): '10% more range (research)',
    ('good_the_ice_cream_prank', 'bm'): '25% more range (research), the 15% chance to paralyze',
    ('good_bending_the_world', 'am'): 'Magelight weakening enemies',
    ('good_bending_the_world', 'b'): 'thorns',
    ('good_bending_the_world', 'bm'): 'thorns for allies, spell absorption and reflection',
    ('good_scamps_for_chores', 'a'): '+25% Health and Stamina for your daedra',
    ('good_scamps_for_chores', 'am'): '+40% Health for your daedra',
    ('good_scamps_for_chores', 'b'): 'the Minor Oblivion Gate spell, casting 10% faster',
    ('good_scamps_for_chores', 'bm'): 'all of it (the Breach of Oblivion power)',
    ('good_heart_and_soul_healing', 'a'): 'restoring Stamina or Magicka while you heal',
    ('good_the_lonely_khajiit_ghost', 'a'): 'the Return to Rest power',
}

def chain_abilities():
    """The chain perks' abilities (the chain script adds them): [(editor id, name, effects, key, 'chain')]."""
    out = []
    for (oid, part), (name, _text, effs, _entries, _scripts) in CHAIN_PERKS.items():
        key = chain_key(oid, part)
        e = [(x[0], x[1] * EFFECT_SCALE.get(x[0], 1), x[2] if len(x) > 2 else None) for x in effs]
        e.append((perk_key(key), 0.0, None))
        out.append((ability_edid(key), name, e, key, 'chain'))
    return out

# ==========================================================================================
# GOOD CHAINS' PERKS, step 3b build 1 (0.13.0): what happens on a hit or a kill. WAY_GoodChains
# hears the player's hits (WAY_WatchEffect.OnHit) and kills (OnPlayerKill) and casts these spells
# itself. They are delivered to a Target Actor, so Spell.Cast reaches the enemy at any distance.
# ==========================================================================================
# editor id -> (vanilla template, name, options for named_effect). The damage ones keep vanilla's
# keywords, so a kill by them counts as a fire / frost / shock kill and fire perks make Pure Burn stronger.
CHAIN_HIT_EFFECTS = {
    'WAY_FxChainParalyze': ('ParalysisFFContact', 'Stunned', {}),
    'WAY_FxChainSlow': ('FrostSlowFFContact', 'Slowed', {}),
    'WAY_FxChainShockBlast': ('ShockDamageFFAimed', 'Shock Blast', {}),
    'WAY_FxChainFrostBlast': ('FrostDamageFFAimed', 'Frost Blast', {}),
    'WAY_FxChainPureBurn': ('FireDamageFFAimed', 'Pure Burn', {}),   # with a duration: damage per second
    # Stamina damage per second, with frost's look and Frost Resistance; no keywords (not a frost spell)
    'WAY_FxChainNumbingCold': ('FrostDamageFFAimed', 'Numbing Cold',
                               {'av': 26, 'flags_off': ('no_duration',), 'drop': ('KSIZ', 'KWDA')}),
}
# editor id -> (WAY_GoodChains property, name, [(effect: ours above or vanilla, magnitude, seconds)])
SCRIPT_SPELLS = {
    'WAY_SpChainStun5': ('ChainStun5', 'Stunned', [('WAY_FxChainParalyze', 0, 5)]),
    'WAY_SpChainStun7': ('ChainStun7', 'Stunned', [('WAY_FxChainParalyze', 0, 7)]),
    'WAY_SpChainChill': ('ChainChill', 'Chilled', [('WAY_FxChainSlow', N('good_one_with_the_snow.a_slow'), 10)]),
    'WAY_SpChainDeepFreeze': ('ChainDeepFreeze', 'Deep Freeze', [('WAY_FxChainSlow', N('good_one_with_the_snow.am_slow'), 10),
                                                                 ('WAY_FxChainNumbingCold', 10, 10)]),
    'WAY_SpChainShockBlast': ('ChainShockBlast', 'Shock Blast', [('WAY_FxChainShockBlast', 50, 0)]),
    'WAY_SpChainFrostBlast': ('ChainFrostBlast', 'Frost Blast', [('WAY_FxChainFrostBlast', 50, 0),
                                                                 ('WAY_FxChainSlow', N('good_one_with_the_snow.bm_slow'), 10)]),
    'WAY_SpChainPureBurn': ('ChainPureBurn', 'Pure Burn', [('WAY_FxChainPureBurn', 20, 10)]),
    # vanilla Dread Zombie's raise, Target Actor version; magnitude = highest level it raises
    'WAY_SpChainRaise': ('ChainRaise', 'Raise Zombie', [('ReanimateFFTargetActor75', 1000, 30),
                                                         ('ReanimateSecondayTargetActor', 0, 30)]),
}
# Helpers a kill leaves behind: copies of the conjured atronachs, 30 s like the mod's other summons
# (WAY_SummonedActor); never more than CHAIN_HELPER_MAX at once. editor id -> (template, name, property)
CHAIN_HELPERS = {'WAY_HelperFlameAtronach': ('SummonAtronachFlame', 'Flame Atronach', 'HelperFlame'),
                 'WAY_HelperFrostAtronach': ('SummonAtronachFrost', 'Frost Atronach', 'HelperFrost'),
                 'WAY_HelperStormAtronach': ('SummonAtronachStorm', 'Storm Atronach', 'HelperStorm')}
CHAIN_HELPER_MAX = 3
# The numbers WAY_GoodChains uses (property 'Hit' + key; chances in %, distances in meters)
CHAIN_HIT = {
    'ShockStunA': N('good_struck_by_lightning.a_paralyze_chance'), 'ShockStunAM': N('good_struck_by_lightning.am_paralyze_chance'), 'ShockDrain': 15,
    'ShockBlast': N('good_struck_by_lightning.am_explode_chance'), 'ShockKill': N('good_struck_by_lightning.am_kill_chance'), 'ShockRise': N('good_struck_by_lightning.am_helper_chance'),
    'FlyChance': N('good_watching_the_fighters.a_fly_chance'), 'WhittleHits': 10, 'WhittleSeconds': 5,
    'PrankStun': N('good_the_ice_cream_prank.bm_paralyze_chance'), 'FrostExplode': N('good_one_with_the_snow.bm_explode_chance'),
    'UndeadHeal': 15, 'BurnJumpMeters': 3, 'BlastMeters': 5, 'KnockdownMeters': 5, 'HelperMax': CHAIN_HELPER_MAX,
}
# Arrow Mastery's disarm is a perk hit spell (vanilla shield-bash disarm)
HIT_SPELLS['WAY_SpChainDisarm'] = ('Disarm', [('PerkDisarmEffect', 99, 0)])

def _chain_set(oid, part, name=None, text=None, add_effs=(), add_entries=(), later=None):
    key = (oid, part)
    old = CHAIN_PERKS.get(key, (None, '', [], [], []))
    CHAIN_PERKS[key] = (name or old[0], text if text is not None else old[1], list(old[2]) + list(add_effs),
                        list(old[3]) + list(add_entries), old[4])
    if later is None:
        CHAIN_LATER.pop(key, None)
    else:
        CHAIN_LATER[key] = later

_chain_set('good_struck_by_lightning', 'a', 'Lightning: Stunning Sparks',
           'Shock spells have a {good_struck_by_lightning.a_paralyze_chance}% chance to paralyze the enemy for 5 seconds.')
_chain_set('good_struck_by_lightning', 'am', 'Lightning Mastery: The Living Storm',
           'Shock spells drain 15 Magicka from the enemy. Each hit has a {good_struck_by_lightning.am_paralyze_chance}% chance to paralyze them for 5 '
           'seconds, a {good_struck_by_lightning.am_explode_chance}% chance to explode for 50 shock damage on enemies within 5 meters, and a {good_struck_by_lightning.am_kill_chance}% chance '
           'to kill them outright (not dragons or essential people). Such a kill has a {good_struck_by_lightning.am_helper_chance}% chance to leave a '
           'helper for 30 seconds: a zombie if they were a person, a storm atronach if not.')
_chain_set('good_one_with_the_snow', 'a', 'Snow: Chilling Touch',
           'Frost spells slow the enemy by {good_one_with_the_snow.a_slow}% for 10 seconds.')
_chain_set('good_one_with_the_snow', 'am', text='Frost spells cost 30% less, slow the enemy by 60% for 10 '
           'seconds and drain 10 Stamina per second while they do.', later='casting 20% faster')
_chain_set('good_one_with_the_snow', 'bm', text='You take {good_one_with_the_snow.bm_frost_resist}% less frost damage. A frost kill has a {good_one_with_the_snow.bm_explode_chance}% chance to '
           'explode, dealing 50 frost damage to enemies within 5 meters and slowing them by {good_one_with_the_snow.bm_slow}%, and to leave '
           'a frost atronach for 30 seconds.', later='the atronach and ice wraith power')
_chain_set('good_the_ice_cream_prank', 'bm', text='Illusion spells cost 25% less again and have a 15% chance to '
           'paralyze the enemy for 5 seconds.', later='25% more range (research)')
_chain_set('good_arrow_through_the_window', 'bm', text='Bows deal {good_arrow_through_the_window.bm_damage}% more damage and arrows {good_arrow_through_the_window.bm_arrow_damage}% more. An arrow '
           'that hits has a {good_arrow_through_the_window.bm_knockdown_chance}% chance to knock the enemy down for 4 seconds, a {good_arrow_through_the_window.bm_slow_chance}% chance to slow them by {good_arrow_through_the_window.bm_slow}% '
           'for 10 seconds, and a {good_arrow_through_the_window.bm_disarm_chance}% chance to disarm them.', add_entries=[on_hit('WAY_SpChainDisarm', N('good_arrow_through_the_window.bm_disarm_chance'), BOW)])
_chain_set('good_watching_the_fighters', 'a', text='Two-handed weapons deal {good_watching_the_fighters.a_damage}% more damage. Each hit has a {good_watching_the_fighters.a_paralyze_chance}% '
           'chance to paralyze the enemy for 10 seconds and a {good_watching_the_fighters.a_fly_chance}% chance to send them flying.')
_chain_set('good_watching_the_fighters', 'am', text='Two-handed weapons deal {good_watching_the_fighters.am_damage}% more damage again, every hit '
           'slows the enemy by {good_watching_the_fighters.am_slow}% for 10 seconds, and your two-handed power attacks knock down every enemy '
           'within 5 meters.')
_chain_set('good_watching_the_fighters', 'bm', 'Fighters Mastery: Whittled',
           'Ten one-handed hits on the same enemy within 5 seconds whittle them down: they lose all their '
           'Stamina and are knocked down for 7 seconds. Your Stamina regenerates {good_watching_the_fighters.bm_stamina_regen}% faster.',
           add_effs=[('chain_stamina_rate', N('good_watching_the_fighters.bm_stamina_regen'))])
_chain_set('good_reading_the_dragon_tongue', 'b', text='Shouts deal {good_reading_the_dragon_tongue.b_damage}% more damage, recharge {good_reading_the_dragon_tongue.b_recovery}% faster, and knock '
           'the enemies they hit down for 5 seconds.')
_chain_set('good_rage_against_the_dead', 'am', text='You deal 40% more damage to the undead, your attacks ignore '
           '30% of their armor, and every undead you kill heals you for 15 Health.',
           later='moving and attacking faster')
_chain_set('good_fire_and_flame', 'bm', text='Fire spells are 30% stronger and last 25% longer. They set enemies '
           'alight with Pure Burn (20 fire damage per second for 10 seconds), which jumps to enemies within '
           '3 meters, and an enemy that dies by fire leaves a flame atronach for 30 seconds.',
           later='casting 10% faster')
_chain_set('good_the_shooting_star', 'bm', text='Damage spells deal 25% more damage, and spells last 30% longer. '
           'A kill with a fire, frost or shock spell leaves an atronach of that element for 30 seconds.',
           later='the dual-wielding aura, the Second Heart')
# (re)register every part's carrier with its new text
for (_oid, _part), (_name, _text, _effs, _entries, _scripts) in CHAIN_PERKS.items():
    _k = chain_key(_oid, _part)
    if _entries:
        SCRIPT_CARRIERS.pop(_k, None)
        PERKS[_k] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[_k] = (_name, _text)
# Parts WAY_GoodChains reacts for (oid, part): the script checks them by these names
CHAIN_REACTS = {
    'shockA': ('good_struck_by_lightning', 'a'), 'shockAM': ('good_struck_by_lightning', 'am'),
    'snowA': ('good_one_with_the_snow', 'a'), 'snowAM': ('good_one_with_the_snow', 'am'),
    'snowBM': ('good_one_with_the_snow', 'bm'), 'prankBM': ('good_the_ice_cream_prank', 'bm'),
    'fightA': ('good_watching_the_fighters', 'a'), 'fightAM': ('good_watching_the_fighters', 'am'),
    'fightBM': ('good_watching_the_fighters', 'bm'), 'tongueB': ('good_reading_the_dragon_tongue', 'b'),
    'rageAM': ('good_rage_against_the_dead', 'am'), 'fireBM': ('good_fire_and_flame', 'bm'),
    'starBM': ('good_the_shooting_star', 'bm'),
}
# chains whose perks react to hits or kills need the watcher from the start
CHAIN_NEEDS_WATCHER |= {oid for oid, _ in CHAIN_REACTS.values()}

# ==========================================================================================
# GOOD CHAINS' PERKS, step 3b build 2a (0.14.0): auras and reactions.
# Auras are cloaks, like vanilla Flame Cloak: a cloak effect in the perk's ability applies a
# concentration spell to everyone within <magnitude> feet; that spell's effects carry conditions
# (undead / vampire, hostile to the player), so allies and your own summons are left alone.
# Reactions to the player's own events (timers, crouching, lockpicking, word walls, being hit) run in
# WAY_ChainAuras, a third script on the player alias.
# ==========================================================================================
F['IsHostileToActor'] = 719          # CommonLibSSE-NG TESCondition.h; vanilla Boethiah's poison cloak uses it
HOSTILE = [c('IsHostileToActor', PLAYER)]
NEAR_3M = [c('GetDistance', PLAYER, '<=', 210)]   # 3 m (70 units a meter)
def feet(m):
    return round(m * 3.281)

# What an aura puts on others (concentration, aimed, never shown):
# editor id -> (archetype, actor value, flags, conditions on the one it reaches, script key or None)
AURA_EFFECTS = {
    'WAY_FxAuraUndeadSlow': (34, 30, ('hostile', 'detrimental', 'recover'), UNDEAD + HOSTILE, None),
    'WAY_FxAuraSunBurn': (0, 24, ('hostile', 'detrimental'), UNDEAD + HOSTILE, None),
    'WAY_FxAuraTurnCheck': (1, -1, (), UNDEAD + HOSTILE, 'turn'),
    'WAY_FxAuraVampireSlow': (34, 30, ('hostile', 'detrimental', 'recover'), VAMPIRES + HOSTILE, None),
    'WAY_FxAuraDrainHealth': (0, 24, ('hostile', 'detrimental'), HOSTILE, None),
    'WAY_FxAuraDrainMagicka': (0, 25, ('hostile', 'detrimental'), HOSTILE, None),
}
# ability effect key -> (cloak effect, the spell it applies, [(applied effect, magnitude per second)])
AURAS = {
    'aura_rage_b': ('WAY_FxCloakRageB', 'WAY_SpAuraRageB', [('WAY_FxAuraUndeadSlow', N('good_rage_against_the_dead.b_slow'))]),
    'aura_rage_bm': ('WAY_FxCloakRageBM', 'WAY_SpAuraRageBM', [('WAY_FxAuraUndeadSlow', N('good_rage_against_the_dead.bm_slow')), ('WAY_FxAuraSunBurn', 5),
                                                               ('WAY_FxAuraTurnCheck', 0)]),
    'aura_vampire_b': ('WAY_FxCloakVampireB', 'WAY_SpAuraVampireB', [('WAY_FxAuraVampireSlow', N('good_a_vampire_friend.b_slow'))]),
    'aura_star_10': ('WAY_FxCloakStar10', 'WAY_SpAuraStar10', [('WAY_FxAuraDrainHealth', 10), ('WAY_FxAuraDrainMagicka', 10)]),
    'aura_star_5': ('WAY_FxCloakStar5', 'WAY_SpAuraStar5', [('WAY_FxAuraDrainHealth', 5), ('WAY_FxAuraDrainMagicka', 5)]),
}
AURA_TURN_CHANCE = N('good_rage_against_the_dead.bm_turn_chance')          # Rage Mastery: each undead that comes within 3 m, once
SPELL_HAND = 9                # GetEquippedItemType: a spell
EFFECT_CONDITIONS.update({
    'both_spells': [c('GetEquippedItemType', 0, '==', SPELL_HAND), c('GetEquippedItemType', 1, '==', SPELL_HAND)],
    'right_spell_only': [c('GetEquippedItemType', 1, '==', SPELL_HAND), c('GetEquippedItemType', 0, '!=', SPELL_HAND)],
    'left_spell_only': [c('GetEquippedItemType', 0, '==', SPELL_HAND), c('GetEquippedItemType', 1, '!=', SPELL_HAND)],
})
# Bending the world Mastery: a chance to absorb spells (vanilla Breton's Dragonskin effect, actor value AbsorbChance)
EFFECTS['chain_absorb'] = ('WAY_FxChainAbsorb', 'RaceBretonAbsorbSpellChance', None, 'Chain Absorb', '')
ALWAYS_HIDDEN |= {'chain_absorb'}

# More spells cast on others (Target Actor, as in build 1); NN01PerkEffect = an effect without art
CHAIN_HIT_EFFECTS.update({
    'WAY_FxChainThorns': ('NN01PerkEffect', 'Thorns', {'archetype': 0, 'av': 24, 'flags_on': ('hostile', 'detrimental'),
                                                       'flags_off': ('no_magnitude', 'hide')}),
    'WAY_FxChainCourage': ('NN01PerkEffect', 'Courage', {'archetype': 0, 'av': 1, 'flags_on': ('recover',),
                                                         'flags_off': ('no_magnitude', 'no_duration', 'hide')}),
    'WAY_FxChainDread': ('NN01PerkEffect', 'Dread', {'archetype': 0, 'av': 1, 'flags_on': ('recover', 'hostile', 'detrimental'),
                                                     'flags_off': ('no_magnitude', 'no_duration', 'hide')}),
    'WAY_FxChainTurn': ('TurnUndeadFFAimed75', 'Turned', {}),
    # the player's own burst of speed (Self): a Peak Value Modifier on SpeedMult, like the injuries' nudge
    'WAY_FxChainQuickShadow': ('NN01PerkEffect', 'Quick Shadow', {'archetype': 34, 'av': 30, 'flags_on': ('recover',),
                                                                  'flags_off': ('no_magnitude', 'no_duration', 'hide'),
                                                                  'delivery': 0}),
})
SCRIPT_SPELLS.update({
    'WAY_SpChainCourage': ('ChainCourage', 'Courage', [('WAY_FxChainCourage', 1, 30)]),
    'WAY_SpChainDread': ('ChainDread', 'Dread', [('WAY_FxChainDread', 1, 30)]),
})
# WAY_ChainAuras' spells (property or None, name, delivery 0 Self / 3 Target Actor, effects)
AURA_SPELLS = {
    'WAY_SpChainThorns': ('ChainThorns', 'Thorns', 3, [('WAY_FxChainThorns', 15, 0)]),
    'WAY_SpChainTurn': (None, 'Turn Undead', 3, [('WAY_FxChainTurn', 1000, 30)]),   # cast by WAY_AuraTurnEffect
    'WAY_SpChainQuickShadow': ('ChainQuickShadow', 'Quick Shadow', 0, [('WAY_FxChainQuickShadow', N('good_born_to_sneak.am_burst'), 5),
                                                                        ('WAY_FxNudgeTimed', 0.1, 5)]),
    'WAY_SpChainVanish': ('ChainVanish', 'Vanish', 0, [('InvisibillityFFSelf', 0, 5)]),
}
CHAIN_GLOBALS = ['WAY_LockpickingGlobal']   # 1 while you pick a lock (and a few seconds after)
LOCKPICKING = [c('GetGlobalValue', 'WAY_LockpickingGlobal')]
# WAY_ChainAuras' numbers (property 'Aura' + key)
AURA_NUM = {'FireHeal': 5, 'FireEvery': 2, 'FireMeters': 20, 'SoulChance': N('good_heart_and_soul_healing.a_restore_chance'), 'SoulRestore': 5, 'SoulEvery': 2,
            'WordXpPct': 5 * N('good_reading_the_dragon_tongue.word_xp'),   # the design: 5x the starting bonus (1.0.2)
            'VanishEvery': 15, 'VanishMeters': 30, 'LockAfter': 5}

_chain_set('good_rage_against_the_dead', 'b', text='The undead deal 10% less damage to you, and hostile undead within '
           '5 meters move 5% slower.', add_effs=[('aura_rage_b', feet(5))], later='the undead attacking slower')
_chain_set('good_rage_against_the_dead', 'bm', "Rage Mastery: Dawn's Ward",
           'Hostile undead within 3 meters take 5 sun damage per second, move 15% slower, deal 30% less damage to '
           'you and take 10% more from you. Each one that comes that close has a 5% chance to be turned and '
           'flee for 30 seconds.', add_effs=[('aura_rage_bm', feet(3))],
           add_entries=damage_from(30, UNDEAD + NEAR_3M) + damage_to(10, UNDEAD + NEAR_3M),
           later='the undead attacking slower')
_chain_set('good_a_vampire_friend', 'b', text='Vampires deal {good_a_vampire_friend.b_taken}% less damage to you, and hostile vampires within '
           '30 meters move {good_a_vampire_friend.b_slow}% slower.', add_effs=[('aura_vampire_b', feet(30))])
_chain_set('good_the_shooting_star', 'bm', text='Damage spells deal {good_the_shooting_star.bm_damage}% more damage, and spells last {good_the_shooting_star.bm_duration}% longer. '
           'A kill with a fire, frost or shock spell leaves an atronach of that element for 30 seconds. While you '
           'hold a spell in each hand, enemies within 5 meters lose 10 Health and 10 Magicka per second (5 each '
           'with a spell in one hand).',
           add_effs=[('aura_star_10', feet(5), 'both_spells'), ('aura_star_5', feet(5), 'right_spell_only'),
                     ('aura_star_5', feet(5), 'left_spell_only')], later='the Second Heart')
_chain_set('good_bending_the_world', 'b', text='Alteration spells are {good_bending_the_world.b_magnitude}% stronger. While an Alteration armor spell '
           '(Oakflesh and the like) is on you, anyone who hits you takes 15 damage.')
_chain_set('good_bending_the_world', 'bm', text='Alteration spells are 30% stronger again, your thorns also hurt '
           'anyone who hits your allies, and you have a 20% chance to absorb spells that hit you.',
           add_effs=[('chain_absorb', 20)], later='reflecting spells (research)')
_chain_set('good_the_ice_cream_prank', 'am', text='Illusion spells last {good_the_ice_cream_prank.am_duration}% longer again. Your Illusion spells give '
           'allies a little courage and make enemies more likely to flee, for 30 seconds.')
_chain_set('good_fire_and_flame', 'b', text='Fire spells cost {good_fire_and_flame.b_cost}% less. In a fight, every 2 seconds you heal 5 Health '
           'for each enemy within 20 meters that is on fire.')
_chain_set('good_one_with_the_snow', 'b', text='Frost spells cost {good_one_with_the_snow.b_cost}% less, and when a fight starts a frost '
           'atronach comes to fight for you for 30 seconds.')
_chain_set('good_heart_and_soul_healing', 'a', text='Restoration spells cost {good_heart_and_soul_healing.a_cost}% less, and healing spells heal {good_heart_and_soul_healing.a_heal}% '
           'more. While you cast a Restoration spell, every 2 seconds you have a {good_heart_and_soul_healing.a_restore_chance}% chance to restore 5 Stamina or '
           'Magicka (whichever is lower).')
_chain_set('good_reading_the_dragon_tongue', 'a', text='Shouts recharge {good_reading_the_dragon_tongue.a_recovery}% faster and deal {good_reading_the_dragon_tongue.a_damage}% more damage, and every '
           'Word of Power you learn from a wall gives you {good_reading_the_dragon_tongue.word_xp*5}% of a Speech level instead of '
           '{good_reading_the_dragon_tongue.word_xp}%.')
_chain_set('good_born_to_sneak', 'am', text='You sneak {good_born_to_sneak.am_speed}% faster again and are {good_born_to_sneak.am_detection}% harder to detect again. When you '
           'crouch, you move {good_born_to_sneak.am_burst}% faster for 5 seconds.')
_chain_set('good_born_to_sneak', 'bm', text='You are {good_born_to_sneak.bm_detection}% harder to detect again and sneak {good_born_to_sneak.bm_speed}% faster again. When you '
           'crouch, you turn invisible for 5 seconds and enemies within 30 meters lose track of you (once every '
           '15 seconds).')
_chain_set('good_the_useful_lockpick', 'a', text='Locks are {good_the_useful_lockpick.a_lockpick}% easier to pick, and while you pick a lock (and for '
           '5 seconds after) you are {good_the_useful_lockpick.a_detection}% harder to detect.',
           add_entries=[E('detection', N('good_the_useful_lockpick.a_detection'), func='add', t0=LOCKPICKING)])
_chain_set('good_the_useful_lockpick', 'am', text='Locks are {good_the_useful_lockpick.am_lockpick}% easier to pick again, and picking a lock leaves you '
           'invisible for 5 seconds.')
_chain_set('good_bending_the_world', 'am', later='Magelight weakening enemies (research: where the light lands)')
for (_oid, _part), (_name, _text, _effs, _entries, _scripts) in CHAIN_PERKS.items():
    _k = chain_key(_oid, _part)
    if _entries:
        SCRIPT_CARRIERS.pop(_k, None)
        PERKS[_k] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[_k] = (_name, _text)
# new reactions: prankAM and bendBM are heard through the watcher (WAY_GoodChains); the rest run in WAY_ChainAuras
CHAIN_REACTS.update({
    'prankAM': ('good_the_ice_cream_prank', 'am'), 'bendB': ('good_bending_the_world', 'b'),
    'bendBM': ('good_bending_the_world', 'bm'), 'fireB': ('good_fire_and_flame', 'b'),
    'snowB': ('good_one_with_the_snow', 'b'), 'soulA': ('good_heart_and_soul_healing', 'a'),
    'tongueA': ('good_reading_the_dragon_tongue', 'a'), 'sneakAM': ('good_born_to_sneak', 'am'),
    'sneakBM': ('good_born_to_sneak', 'bm'), 'lockA': ('good_the_useful_lockpick', 'a'),
    'lockAM': ('good_the_useful_lockpick', 'am'),
})
AURA_REACTS = ['bendB', 'bendBM', 'fireB', 'snowB', 'soulA', 'tongueA', 'sneakAM', 'sneakBM', 'lockA', 'lockAM']
WATCHED_REACTS = [n for n in CHAIN_REACTS if n not in AURA_REACTS] + ['bendBM']
CHAIN_NEEDS_WATCHER |= {CHAIN_REACTS[n][0] for n in WATCHED_REACTS}

# ---- 0.14.1 (Rusted-1, 2026-12-07): Rage against the dead's damage reduction is all-around: while a
# hostile undead is within 5 m (WAY_ChainAuras sets WAY_UndeadNearGlobal every second), you take less
# damage of every kind - weapons and fire, frost and shock spells, from anyone (the game can't tell who
# cast a spell). Second perk 10%, Mastery 30%.
CHAIN_GLOBALS.append('WAY_UndeadNearGlobal')
UNDEAD_NEAR = [c('GetGlobalValue', 'WAY_UndeadNearGlobal')]
AURA_NUM['UndeadMeters'] = 5
def less_damage_near_undead(pct):
    return [E('incoming_damage', down(pct), t0=UNDEAD_NEAR),
            E('incoming_spell', down(pct), t0=UNDEAD_NEAR, t1=DAMAGE_SPELL)]
def _chain_entries(oid, part, entries, text):
    n, _t, effs, _e, scr = CHAIN_PERKS[(oid, part)]
    CHAIN_PERKS[(oid, part)] = (n, text, effs, entries, scr)
    PERKS[chain_key(oid, part)] = (n, text, entries)
_chain_entries('good_rage_against_the_dead', 'b', less_damage_near_undead(N('good_rage_against_the_dead.b_taken')),
               'While a hostile undead is within 5 meters, you take 10% less damage of every kind, and hostile '
               'undead that close move 5% slower.')
_chain_entries('good_rage_against_the_dead', 'bm', less_damage_near_undead(N('good_rage_against_the_dead.bm_taken')) +
               damage_to(N('good_rage_against_the_dead.bm_damage'), UNDEAD + NEAR_3M),
               'While a hostile undead is within 5 meters, you take 30% less damage of every kind. Hostile undead '
               'within 3 meters take 5 sun damage per second, move 15% slower and take 10% more damage from you. '
               'Each one that comes that close has a 5% chance to be turned and flee for 30 seconds.')
CHAIN_REACTS.update({'rageB': ('good_rage_against_the_dead', 'b'), 'rageBM': ('good_rage_against_the_dead', 'bm')})
AURA_REACTS += ['rageB', 'rageBM']

# ==========================================================================================
# GOOD CHAINS' PERKS, step 3b build 2b (0.15.0): your summons, potions and poisons, harvests.
# ==========================================================================================
# Summons: % more Health / Stamina, added to each summon once (WAY_PlayerAlias.NoteSummon, when the
# boost ability is put on it): boost key -> (Health %, Stamina %). Armor: a perk on the summon.
SUMMON_BOOST_PCT = {'chain_kinship_a': (N('good_kinship_with_the_dead.a_health_armor'), 0),
                    'chain_scamps_a': (N('good_scamps_for_chores.a_health_stamina'), N('good_scamps_for_chores.a_health_stamina')),
                    'chain_scamps_am': (N('good_scamps_for_chores.am_health'), 0)}
SUMMON_BOOST['chain_kinship_a'] = ('Kinship: Your Undead', [], damage_to(N('good_kinship_with_the_dead.a_damage'), ()) +
                                   [E('armor_rating', up(N('good_kinship_with_the_dead.a_health_armor')))])
PERKS[summon_key('chain_kinship_a')] = (SUMMON_BOOST['chain_kinship_a'][0], '', SUMMON_BOOST['chain_kinship_a'][2])
# Kinship B: Magicka regenerates 10% faster per allied undead in a fight (WAY_ChainAuras counts them into
# WAY_UndeadAlliesGlobal every second; one conditioned effect per ally, up to KINSHIP_COUNTED)
CHAIN_GLOBALS.append('WAY_UndeadAlliesGlobal')
KINSHIP_COUNTED = 6
for _n in range(1, KINSHIP_COUNTED + 1):
    EFFECT_CONDITIONS['undead_allies_%d' % _n] = [c('GetGlobalValue', 'WAY_UndeadAlliesGlobal', '>=', _n)]
AURA_NUM.update({'SkeletonEvery': 10, 'SkeletonChance': N('good_kinship_with_the_dead.b_skeleton_chance'), 'PotionAllyMeters': 10, 'PotionRestore': 5,
                 'PoisonSpreadKill': 5, 'PoisonSpreadHit': 10, 'PoisonSpreadDeath': 20, 'PoisonTimes': 3,
                 'PoisonSeconds': 30})

_chain_set('good_kinship_with_the_dead', 'a', text='Your summoned and raised undead last {good_kinship_with_the_dead.a_duration}% longer, deal {good_kinship_with_the_dead.a_damage}% more '
           'damage and have {good_kinship_with_the_dead.a_health_armor}% more Health and armor. You have 20 more Magicka.')
_chain_set('good_kinship_with_the_dead', 'b', text='You can have two more summons at once. In a fight, your Magicka '
           'regenerates {good_kinship_with_the_dead.b_magicka_regen}% faster for each of your undead, and every 10 seconds there is a {good_kinship_with_the_dead.b_skeleton_chance}% chance a '
           'skeleton rises to help you for 30 seconds.',
           add_effs=[('chain_magicka_rate', N('good_kinship_with_the_dead.b_magicka_regen'), 'undead_allies_%d' % _n) for _n in range(1, KINSHIP_COUNTED + 1)],
           later='double undead from Novice and Apprentice spells (research)')
_chain_set('good_scamps_for_chores', 'a', text='Your summoned daedra deal {good_scamps_for_chores.a_damage}% more damage and have {good_scamps_for_chores.a_health_stamina}% more Health '
           'and Stamina.')
_chain_set('good_scamps_for_chores', 'am', text='You can summon one more daedra, daedra summons last {good_scamps_for_chores.am_duration}% longer, and '
           'your summoned daedra deal {good_scamps_for_chores.am_damage}% more damage and have {good_scamps_for_chores.am_health}% more Health.')
_chain_set('good_the_freezing_argonian', 'a', text='Potions you make are {good_the_freezing_argonian.a_potency}% stronger, and drinking one also restores '
           '5 Health, Stamina and Magicka.')
_chain_set('good_the_freezing_argonian', 'am', text='Potions you make are 30% stronger again, and when you drink one, '
           'your followers and summons within 10 meters get it too.', later='potions lasting 15% longer (research)')
_chain_set('good_the_freezing_argonian', 'b', text='Poisons you make are 30% stronger, and an enemy that dies '
           'poisoned by you spreads the poison to enemies within 5 meters.',
           later='poisons lasting 15% longer (research)')
_chain_set('good_the_freezing_argonian', 'bm', "Argonian Mastery: The Plague",
           'Your poisons hit three times as hard and spread to enemies within 10 meters with every poisoned hit, '
           'and to enemies within 20 meters when a poisoned enemy dies.')
_chain_set('good_the_ingredient_hunter', 'b', text='Every plant you harvest gives double (with a {good_the_ingredient_hunter.b_triple_chance}% chance of '
           'triple), and containers and bodies hold {good_the_ingredient_hunter.b_more_ingredients}% more ingredients again.')
CHAIN_PERKS[('good_the_ingredient_hunter', 'b')][4].append(('harvest_more', N('good_the_ingredient_hunter.b_triple_chance'), '3'))
_chain_set('good_the_ingredient_hunter', 'bm', 'Hunter Mastery: Overflowing Baskets',
           'Every plant you harvest gives at least double: a {good_the_ingredient_hunter.bm_triple_chance}% chance of triple, {good_the_ingredient_hunter.bm_quad_chance}% of four times and {good_the_ingredient_hunter.bm_quint_chance}% of '
           'five times as much.')
# (the Mastery comes on top of the second perk's triple chance: 40 + 10 = 50% triple in all)
CHAIN_PERKS[('good_the_ingredient_hunter', 'bm')][4].extend([
    ('harvest_more', N('good_the_ingredient_hunter.bm_triple_chance') - N('good_the_ingredient_hunter.b_triple_chance'), '3'), ('harvest_more', N('good_the_ingredient_hunter.bm_quad_chance'), '4'),
    ('harvest_more', N('good_the_ingredient_hunter.bm_quint_chance'), '5')])
for (_oid, _part), (_name, _text, _effs, _entries, _scripts) in CHAIN_PERKS.items():
    _k = chain_key(_oid, _part)
    if _entries:
        SCRIPT_CARRIERS.pop(_k, None)
        PERKS[_k] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[_k] = (_name, _text)
CHAIN_REACTS.update({'kinB': ('good_kinship_with_the_dead', 'b'), 'argA': ('good_the_freezing_argonian', 'a'),
                     'argAM': ('good_the_freezing_argonian', 'am'), 'argB': ('good_the_freezing_argonian', 'b'),
                     'argBM': ('good_the_freezing_argonian', 'bm')})
AURA_REACTS += ['kinB', 'argA', 'argAM']
WATCHED_REACTS += ['argB', 'argBM']
CHAIN_NEEDS_WATCHER |= {'good_the_freezing_argonian'}

# ==========================================================================================
# GOOD CHAINS' PERKS, step 3b build 3 (0.16.0): swing, shoot and cast speed. WhoAreYou.dll does it:
# attack speed through the animation's weapon-speed channels (after the game and other mods have set
# them), casting speed in its casting-timer hook. Script bonus kinds (WAY_PlayerAlias.AddBonus):
#   attack_speed       who: "" (all), melee, bow, unarmed, spell_hand (a one-handed weapon with a spell
#                      in the other hand), vs_undead / vs_vampire (while a hostile one is within 5 m)
#   undead_slow        hostile undead within <who> meters attack <value>% slower
#   keyword_cast       spells with keyword <who> cast <value>% faster
#   dual_keyword_cast  ...and <value>% faster again while both hands hold one, cast one at a time
#   weapon_hand_cast   spells cast <value>% faster with a one-handed weapon in the other hand
# Stiff Fingers (Cut Fingers) and Quick Hands move from WeaponSpeedMult effects into the same hook, so
# every speed change multiplies one number and none can cancel another.
# ==========================================================================================
F['HandSpellHasKeyword'] = 596   # SpellHasKeyword: the spell in hand p1 (0 left, 1 right) has keyword p2
F['IsDualCasting'] = 627
def c2(func, p1, p2, op='==', value=1.0, OR=False):
    """A condition with a second parameter (p2: a Skyrim.esm editor id)."""
    return (F[func], p1, op, float(value), OR, p2)
def both_hands(kw):
    return [c2('HandSpellHasKeyword', 0, kw), c2('HandSpellHasKeyword', 1, kw)]
NOT_DUAL_CASTING = [c('IsDualCasting', value=0)]
ATTACK_KINDS = ['', 'melee', 'bow', 'unarmed', 'spell_hand', 'vs_undead', 'vs_vampire']
# 0.37.0: the fourth is the daedra summons (it was MagicSummonFire, -Frost, -Shock). WAY_PlayerAlias.CastKeywords
# was renamed, so an old save's 10% in slot 4 (Scamps for chores) moves to it and slots 5 and 6 drop off.
CAST_KEYWORDS = ['MagicDamageFire', 'MagicDamageFrost', 'MagicDamageShock', 'WAY_SummonDaedra']
SPEED_WHATS = {'attack_speed', 'undead_slow', 'keyword_cast', 'dual_keyword_cast', 'weapon_hand_cast'}

# the old WeaponSpeedMult effects go
B['bad_the_snapped_bowstring'] = ('Injury: Cut Fingers', [], 'all')
SCRIPTS['bad_the_snapped_bowstring'] = [('attack_speed', -N('bad_the_snapped_bowstring.attack_speed'), None)]
B['good_a_werewolf_best_friend'] = ('Good: A Werewolf Best Friend', [('fortify_stamina', 20)], 'all')   # 1.0: whole
B['good_watching_the_fighters'] = ('Good: Watching the Fighters', [('speed', N('good_watching_the_fighters.speed'), 'in_combat')], 'all')   # 1.0: drawing speed left the text
SCRIPTS.setdefault('good_a_werewolf_best_friend', []).append(('attack_speed', N('good_a_werewolf_best_friend.swing'), 'melee'))
SCRIPTS.setdefault('good_watching_the_fighters', []).append(('attack_speed', N('good_watching_the_fighters.swing'), 'melee'))
for _k in ['weapon_speed'] + GOOD_WEAPON_SPEED:
    EFFECTS.pop(_k)
    ALWAYS_HIDDEN.discard(_k)
for _k in ['no_weapon_speed_boost', 'weapon_speed_boost'] + [k + s for k in GOOD_WEAPON_SPEED for s in ('_full', '_extra')]:
    EFFECT_CONDITIONS.pop(_k)
GOOD_WEAPON_SPEED = []

# movement against the undead / vampires: WAY_ChainAuras sets the globals every second
CHAIN_GLOBALS.append('WAY_VampireNearGlobal')
EFFECT_CONDITIONS.update({
    'undead_near': UNDEAD_NEAR,
    'vampire_near': [c('GetGlobalValue', 'WAY_VampireNearGlobal')],
    'dual_fire': both_hands('MagicDamageFire'),
})
AURA_NUM['VampireMeters'] = 5

def _scripts(oid, part, *items):
    CHAIN_PERKS[(oid, part)][4].extend(items)

_chain_set('good_arrow_through_the_window', 'a', text='Bows deal 10% more damage and draw 25% faster.',
           later='two arrows per shot (research)')
_scripts('good_arrow_through_the_window', 'a', ('attack_speed', N('good_arrow_through_the_window.a_draw'), 'bow'))
CHAIN_PERKS[('good_arrow_through_the_window', 'am')] = ('Arrow Mastery: Rapid Fire', 'Bows draw 30% faster again.',
                                                         [], [], [('attack_speed', N('good_arrow_through_the_window.am_draw'), 'bow')])
CHAIN_LATER[('good_arrow_through_the_window', 'am')] = 'five arrows per shot (research)'
_chain_set('good_watching_the_fighters', 'b', text='One-handed weapons deal {good_watching_the_fighters.b_damage}% more damage, and {good_watching_the_fighters.b_dual_damage}% more again '
           'when you hold one in each hand. With a shield your armor is {good_watching_the_fighters.b_armor}% better. With a spell in the other '
           'hand, your one-handed weapon swings {good_watching_the_fighters.b_swing}% faster and your spells charge {good_watching_the_fighters.b_cast}% faster.')
_scripts('good_watching_the_fighters', 'b', ('attack_speed', N('good_watching_the_fighters.b_swing'), 'spell_hand'), ('weapon_hand_cast', N('good_watching_the_fighters.b_cast'), None))
_chain_set('good_struck_by_lightning', 'b', text='Shock spells cost {good_struck_by_lightning.b_cost}% less and cast {good_struck_by_lightning.b_cast}% faster. While you hold '
           'a shock spell in each hand, they cost {good_struck_by_lightning.b_dual_cost}% less again.',
           add_entries=[E('spell_cost', down(N('good_struck_by_lightning.b_dual_cost')), t0=both_hands('MagicDamageShock'), t1=SHOCK)])
_scripts('good_struck_by_lightning', 'b', ('keyword_cast', N('good_struck_by_lightning.b_cast'), 'MagicDamageShock'))
_chain_set('good_struck_by_lightning', 'bm', text='Shock spells cost {good_struck_by_lightning.bm_cost}% less, cast {good_struck_by_lightning.bm_cast}% faster and are {good_struck_by_lightning.bm_damage}% '
           'stronger, and {good_struck_by_lightning.bm_healthy_damage}% stronger again against enemies above half Health.')
_scripts('good_struck_by_lightning', 'bm', ('keyword_cast', N('good_struck_by_lightning.bm_cast'), 'MagicDamageShock'))
_chain_set('good_throwing_hands', 'a', text='Your fists swing {good_throwing_hands.a_swing}% faster, and unarmed power attacks cost {good_throwing_hands.a_stamina}% less '
           'Stamina.')
_scripts('good_throwing_hands', 'a', ('attack_speed', N('good_throwing_hands.a_swing'), 'unarmed'))
_chain_set('good_throwing_hands', 'am', text='With empty hands you move {good_throwing_hands.am_speed}% faster, your fists swing {good_throwing_hands.am_swing}% faster '
           'again, you deal {good_throwing_hands.am_damage}% more unarmed damage, and power attacks cost {good_throwing_hands.am_stamina}% less Stamina.')
_scripts('good_throwing_hands', 'am', ('attack_speed', N('good_throwing_hands.am_swing'), 'unarmed'))
_chain_set('good_throwing_hands', 'b', text='Unarmed attacks deal {good_throwing_hands.b_damage}% more damage, and your fists swing {good_throwing_hands.b_swing}% faster.')
_scripts('good_throwing_hands', 'b', ('attack_speed', N('good_throwing_hands.b_swing'), 'unarmed'))
_chain_set('good_rage_against_the_dead', 'a', text='You deal {good_rage_against_the_dead.a_damage}% more damage to the undead, and while a hostile '
           'undead is within 5 meters you attack {good_rage_against_the_dead.a_attack_speed}% faster.')
_scripts('good_rage_against_the_dead', 'a', ('attack_speed', N('good_rage_against_the_dead.a_attack_speed'), 'vs_undead'))
_chain_set('good_rage_against_the_dead', 'am', text='You deal {good_rage_against_the_dead.am_damage}% more damage to the undead, your attacks ignore '
           '{good_rage_against_the_dead.am_armor_pen}% of their armor, and every undead you kill heals you for 15 Health. While a hostile undead is '
           'within 5 meters, you move and attack {good_rage_against_the_dead.am_speed}% faster.', add_effs=[('chain_speed', N('good_rage_against_the_dead.am_speed'), 'undead_near')])
_scripts('good_rage_against_the_dead', 'am', ('attack_speed', N('good_rage_against_the_dead.am_speed'), 'vs_undead'))
_chain_set('good_rage_against_the_dead', 'b', text='While a hostile undead is within 5 meters, you take {good_rage_against_the_dead.b_taken}% less '
           'damage of every kind, and hostile undead that close move and attack {good_rage_against_the_dead.b_slow}% slower.')
_scripts('good_rage_against_the_dead', 'b', ('undead_slow', N('good_rage_against_the_dead.b_slow'), '5'))
_chain_set('good_rage_against_the_dead', 'bm', text='While a hostile undead is within 5 meters, you take {good_rage_against_the_dead.bm_taken}% less '
           'damage of every kind. Hostile undead within 3 meters take 5 sun damage per second, move and attack '
           '{good_rage_against_the_dead.bm_slow}% slower and take {good_rage_against_the_dead.bm_damage}% more damage from you. Each one that comes that close has a {good_rage_against_the_dead.bm_turn_chance}% chance to be '
           'turned and flee for 30 seconds.')
_scripts('good_rage_against_the_dead', 'bm', ('undead_slow', N('good_rage_against_the_dead.bm_slow'), '3'))
_chain_set('good_one_with_the_snow', 'am', text='Frost spells cost {good_one_with_the_snow.am_cost}% less and cast {good_one_with_the_snow.am_cast}% faster, slow the enemy by '
           '{good_one_with_the_snow.am_slow}% for 10 seconds and drain 10 Stamina per second while they do.')
_scripts('good_one_with_the_snow', 'am', ('keyword_cast', N('good_one_with_the_snow.am_cast'), 'MagicDamageFrost'))
_chain_set('good_a_vampire_friend', 'am', text='You deal {good_a_vampire_friend.am_damage}% more damage to vampires again, and they leave four '
           'times as much vampire dust. While a hostile vampire is within 5 meters, you move and attack {good_a_vampire_friend.am_speed}% '
           'faster.', add_effs=[('chain_speed', N('good_a_vampire_friend.am_speed'), 'vampire_near')])
_scripts('good_a_vampire_friend', 'am', ('attack_speed', N('good_a_vampire_friend.am_speed'), 'vs_vampire'))
CHAIN_PERKS[('good_fire_and_flame', 'a')] = (
    'Flame: Quick Fire', 'Fire spells cast {good_fire_and_flame.a_cast}% faster. While you hold a fire spell in each hand, you move {good_fire_and_flame.a_dual_speed}% '
    'faster and fire spells cost {good_fire_and_flame.a_dual_cost}% less.', [('chain_speed', N('good_fire_and_flame.a_dual_speed'), 'dual_fire')],
    [E('spell_cost', down(N('good_fire_and_flame.a_dual_cost')), t0=both_hands('MagicDamageFire'), t1=FIRE)], [('keyword_cast', N('good_fire_and_flame.a_cast'), 'MagicDamageFire')])
CHAIN_LATER.pop(('good_fire_and_flame', 'a'))
_chain_set('good_fire_and_flame', 'am', text='Fire spells cost {good_fire_and_flame.am_cost}% less, are {good_fire_and_flame.am_damage}% stronger and cast {good_fire_and_flame.am_cast}% faster. '
           'While you hold a fire spell in each hand and cast them one at a time, they cast {good_fire_and_flame.am_dual_cast}% faster again and '
           'are {good_fire_and_flame.am_dual_damage}% stronger again.',
           add_entries=[E('spell_magnitude', up(N('good_fire_and_flame.am_dual_damage')), t0=both_hands('MagicDamageFire') + NOT_DUAL_CASTING,
                          t1=FIRE)])
_scripts('good_fire_and_flame', 'am', ('keyword_cast', N('good_fire_and_flame.am_cast'), 'MagicDamageFire'),
         ('dual_keyword_cast', N('good_fire_and_flame.am_dual_cast'), 'MagicDamageFire'))
_chain_set('good_fire_and_flame', 'bm', text='Fire spells are {good_fire_and_flame.bm_damage}% stronger, last {good_fire_and_flame.bm_duration}% longer and cast {good_fire_and_flame.bm_cast}% faster. '
           'They set enemies alight with Pure Burn (20 fire damage per second for 10 seconds), which jumps to '
           'enemies within 3 meters, and an enemy that dies by fire leaves a flame atronach for 30 seconds.')
_scripts('good_fire_and_flame', 'bm', ('keyword_cast', N('good_fire_and_flame.bm_cast'), 'MagicDamageFire'))
_chain_set('good_scamps_for_chores', 'b', text='Daedra summoning spells cost 15% less and cast 10% faster.',
           later='the Minor Oblivion Gate spell')
_scripts('good_scamps_for_chores', 'b', ('keyword_cast', N('good_scamps_for_chores.b_cast'), 'WAY_SummonDaedra'))   # 0.37.0: by what they summon
for (_oid, _part), (_name, _text, _effs, _entries, _scripts_) in CHAIN_PERKS.items():
    _k = chain_key(_oid, _part)
    if _entries:
        SCRIPT_CARRIERS.pop(_k, None)
        PERKS[_k] = (_name, _text, _entries)
    else:
        PERKS.pop(_k, None)
        SCRIPT_CARRIERS[_k] = (_name, _text)
for (_oid, _part), _p in CHAIN_PERKS.items():
    for _what, _value, _who in _p[4]:
        assert _what not in SPEED_WHATS or _what != 'attack_speed' or (_who or '') in ATTACK_KINDS, (_oid, _part)
        assert _what not in ('keyword_cast', 'dual_keyword_cast') or _who in CAST_KEYWORDS, (_oid, _part)
CHAIN_REACTS.update({'rageA': ('good_rage_against_the_dead', 'a'), 'rageAM': ('good_rage_against_the_dead', 'am'),
                     'vampAM': ('good_a_vampire_friend', 'am')})
AURA_REACTS += ['rageA', 'rageAM', 'vampAM']
# Testing: Good chains page's weak foes (as the fear tests' skeletons; the lowest vampire)
TEST_WEAK_UNDEAD = 'EncSkeleton01Melee1H'
TEST_WEAK_VAMPIRE = 'EncVampire00NordF'
TEST_WEAK_MAGE = 'EncWarlockFire01ImperialM'   # 0.24.10: Testing page, Bending the world B Mastery (looked up by ID)

# ==========================================================================================
# STAGE 4 STEP 4, build 4a (0.17.0): the Good moments' summoning spells and once-a-day powers.
# Like Spider Call, WAY_PlayerAlias places allied copies of vanilla actors in front of you
# (WAY_SummonedActor sends them away after their time), so none counts toward your summon limit.
# "Once a day" is kept by the script (24 in-game hours), not the game's greater-power timer, so the
# Testing page can reset it. A once-a-day spell (Bone Ship) gives its Magicka back when it's too soon.
#   option id -> (power number for WAY_PlayerAlias.UsePower, kind, name, spell editor id, school level
#                 (None for powers), Magicka cost, vanilla effect whose look the spell copies, text)
# ==========================================================================================
GOOD_POWERS = {
    'good_kinship_with_the_dead': (3, 'spell', 'Bone Ship', 'WAY_SpellBoneShip', 'Apprentice', 50, 'SummonFamiliar',
        'Five skeletons rise to fight for you for 60 seconds. Once a day.'),
    'good_foxy_s_spirit': (4, 'spell', 'Summon Foxy', 'WAY_SpellSummonFoxy', 'Novice', 5, 'SummonFamiliar',
        "Foxy's spirit fights for you for 60 seconds. His bite chills the enemy: 5 frost damage over 30 seconds "
        'and {good_foxy_s_spirit.bite_slow}% slower.'),
    'good_the_atronach_returns': (5, 'spell', 'Friend-onach', 'WAY_SpellFriendOnach', 'Adept', 0, 'SummonFlameAtronach',
        'Costs 15 Stamina instead of Magicka. A flame atronach fights for you for 60 seconds, with half your '
        'Stamina as Health and 1 more damage for every 5 Stamina you have.'),
    'good_mechanical_defenders': (6, 'lesser', 'Mechanical Defenders', 'WAY_PowerMechanicalDefenders', None, 0, None,
        'Three Dwemer constructs fight for you for 120 seconds; stronger ones come as you level up. Once a day.'),
    'good_feared_by_the_daedra': (7, 'lesser', 'Vigilants of Stendarr', 'WAY_PowerVigilants', None, 0, None,
        'Two Vigilants of Stendarr of about your level fight for you for 120 seconds. Once a day.'),
}
SCHOOL_LEVEL = {'Novice': (0, 'ConjurationNovice00'), 'Apprentice': (25, 'ConjurationApprentice25'),
                'Adept': (50, 'ConjurationAdept50')}
FRIEND_ONACH = {'stamina': 15, 'per_damage': 5}     # Stamina cost; +1 damage per this much Stamina
FRIEND_ONACH_AV = 'Variable09'                     # the atronach's extra damage (its perk reads it)
FOXY_HEALTH = 15
# Summoned actors: editor id -> (vanilla template, name, seconds, ghost look)
GOOD_SUMMONS = {
    'WAY_BoneShipSkeleton': ('dunSummonedSkeleton01Melee1HShield', 'Skeleton', 60, False),
    'WAY_SummonFoxy': ('EncFox', 'Foxy', 60, True),
    'WAY_FriendOnach': ('SummonAtronachFlame', 'Friend-onach', 60, False),
    'WAY_DefenderSpiderWorker': ('EncDwarvenSpider01', 'Dwarven Spider Worker', 120, False),
    'WAY_DefenderSpider': ('EncDwarvenSpider02', 'Dwarven Spider', 120, False),
    'WAY_DefenderSpiderGuardian': ('EncDwarvenSpider03', 'Dwarven Spider Guardian', 120, False),
    'WAY_DefenderSphere': ('EncDwarvenSphere01', 'Dwarven Sphere', 120, False),
    'WAY_DefenderSphereGuardian': ('EncDwarvenSphere02', 'Dwarven Sphere Guardian', 120, False),
    'WAY_DefenderSphereMaster': ('EncDwarvenSphere03', 'Dwarven Sphere Master', 120, False),
    'WAY_SummonVigilant': ('LvlVigilantOfStendarr', 'Vigilant of Stendarr', 120, False),
}
# Mechanical Defenders by your level (the design's bands). Levels 56+ add Dawnguard's ballistas in the
# design; until DLC support they get a third Sphere Master. (from level, [three GOOD_SUMMONS])
DEFENDERS = ['WAY_DefenderSpiderWorker', 'WAY_DefenderSpider', 'WAY_DefenderSpiderGuardian', 'WAY_DefenderSphere',
             'WAY_DefenderSphereGuardian', 'WAY_DefenderSphereMaster']
DEFENDER_BANDS = [(1, [0, 0, 1]), (11, [1, 1, 2]), (21, [2, 2, 3]), (31, [3, 3, 4]), (46, [4, 4, 5]), (56, [5, 5, 5])]
# Foxy's bite and the Friend-onach's damage: perks on the summon, through abilities in their spell list
FUNC['add_av'] = 5          # Add Actor Value Mult: value = (actor value index, multiplier), as vanilla AlchemySkillBoosts
AV_INDEX = {'Variable09': 76}
EFFECTS['foxy_frost'] = ('WAY_FxFoxyFrost', 'AlchDamageHealthDuration', None, "Foxy's Bite",
                         'Frost bite: <mag> frost damage per second.')
EFFECT_DATA['foxy_frost'] = {'flags_on': 0, 'flags_off': 0, 'resist': 43, 'delivery': 1}   # FrostResist, contact
HIT_SPELLS['WAY_SpFoxyBite'] = ("Foxy's Bite", [('foxy_frost', round(5 / 30.0, 4), 30), ('FrostSlowFFContact', N('good_foxy_s_spirit.bite_slow'), 30)])
SUMMON_BOOST.update({
    'summon_foxy': ("Foxy's Bite", [], [E('attack_damage', 3, func='set'), E('hit_spell', 'WAY_SpFoxyBite', func='spell')]),
    'summon_friend_onach': ('Friend-onach', [], [E('attack_damage', (AV_INDEX[FRIEND_ONACH_AV], 1.0), func='add_av'),
                                                 E('spell_magnitude', (AV_INDEX[FRIEND_ONACH_AV], 1.0), func='add_av')]),
})
for _k in ('summon_foxy', 'summon_friend_onach'):
    PERKS[summon_key(_k)] = (SUMMON_BOOST[_k][0], '', SUMMON_BOOST[_k][2])
SUMMON_ABILITY = {'WAY_SummonFoxy': 'summon_foxy', 'WAY_FriendOnach': 'summon_friend_onach'}
POWER_DAY = 1.0             # in-game days between uses of a once-a-day power
for _oid in GOOD_POWERS:
    assert _oid in B, _oid

# ---- Step 4a.1 (0.17.1): Bone Ship gets the player's Conjuration perks
# Its effect carries the keyword undead summoning has, so perk conditions (vanilla Necromancy,
# Ordinator, Kinship A's +50% duration) see it as one. The effect copies Conjure Familiar's look, whose
# own keyword (MagicSummonFamiliar) is replaced.
GOOD_POWER_KEYWORDS = {'WAY_SpellBoneShip': ['MagicSummonUndead']}

# ==========================================================================================
# Stage 4 step 4 build 4b (0.18.0): the chain perks' powers. WAY_ChainAuras.Refresh gives and takes the
# two powers as the parts come and go; WAY_PlayerAlias.UsePower runs them (8, 9) like build 4a's.
# ==========================================================================================
# react name -> the same fields as GOOD_POWERS: (power number, kind, name, spell edid, school level,
# cost, look, text)
CHAIN_POWERS = {
    'ghostA': (8, 'lesser', 'Return to Rest', 'WAY_PowerReturnToRest', None, 0, 'NN01PerkEffect',
               'Every hostile undead within 15 meters dies, unless it is essential. Bosses burn in sunlight '
               'instead: 10 damage per second for 30 seconds. Once a day.'),
    'snowBM': (9, 'lesser', 'Call of Winter', 'WAY_PowerCallOfWinter', None, 0, 'NN01PerkEffect',
               'Three frost atronachs and six ice wraiths fight for you for 60 seconds. Every 12 hours.'),
}
ALL_POWERS = sorted(list(GOOD_POWERS.values()) + list(CHAIN_POWERS.values()))
POWER_HOURS = {9: 12}           # how long a power waits before it works again (default 24 hours)
CHAIN_REACTS.update({'ghostA': ('good_the_lonely_khajiit_ghost', 'a'),
                     'tongueBM': ('good_reading_the_dragon_tongue', 'bm'),
                     'starAM': ('good_the_shooting_star', 'am')})
AURA_REACTS += ['ghostA', 'snowBM', 'tongueBM', 'starAM', 'starBM']
RETURN_TO_REST_METERS = 15
GOOD_SUMMONS.update({
    'WAY_WinterAtronach': ('SummonAtronachFrost', 'Frost Atronach', 60, False),
    'WAY_WinterWraith': ('EncIceWraith', 'Ice Wraith', 60, False),
    'WAY_SummonDragonPriest': ('SummonEncDragonPriest', 'Dragon Priest', 30, False),   # vanilla's summoned one
})
# Return to Rest's burn and Second Heart's blast: fire's look with its keywords and resistance removed,
# so it is neither a fire spell nor resisted as one. With a duration the magnitude is per second.
CHAIN_HIT_EFFECTS.update({
    'WAY_FxChainSunlight': ('FireDamageFFAimed', 'Sunlight', {'drop': ('KSIZ', 'KWDA'), 'resist': -1}),
    'WAY_FxChainHeartBlast': ('FireDamageFFAimed', 'Second Heart', {'drop': ('KSIZ', 'KWDA'), 'resist': -1}),
    # 5 s untouchable: its script makes the player a ghost while it lasts (and undoes it when it ends)
    'WAY_FxChainHeartSafe': ('NN01PerkEffect', 'Second Heart', {'archetype': 1, 'av': -1, 'flags_off': ('no_duration', 'hide'), 'delivery': 0,
                                                                 'script': 'WAY_SecondHeartEffect'}),
})
SCRIPT_SPELLS.update({'WAY_SpChainSunlight': ('ChainSunlight', 'Sunlight', [('WAY_FxChainSunlight', 10, 30)])})
AURA_SPELLS.update({
    'WAY_SpChainHeartBlast': ('ChainHeartBlast', 'Second Heart', 3, [('WAY_FxChainHeartBlast', 500, 0)]),
    'WAY_SpChainHeartSafe': ('ChainHeartSafe', 'Second Heart', 0, [('WAY_FxChainHeartSafe', 0, 5),
                                                                   ('FortifyMagickaRateFFSelf', N('good_the_shooting_star.heart_magicka_regen'), 10)]),
})
AURA_NUM.update({'HeartPct': N('good_the_shooting_star.heart_health'), 'HeartMeters': 10})
SECOND_HEART_TEXT = ('Once a day, when your Health falls to {good_the_shooting_star.heart_health}% or less, your second heart beats: enemies within '
                     '10 meters take 500 damage, nothing can hit you for 5 seconds, and your Magicka regenerates '
                     '{good_the_shooting_star.heart_magicka_regen}% faster for 10 seconds.')
_chain_set('good_the_lonely_khajiit_ghost', 'a', text='The undead deal {good_the_lonely_khajiit_ghost.a_undead_taken}% less damage to you. You have the Return '
           'to Rest power: once a day, every hostile undead within 15 meters dies, and bosses burn in sunlight '
           'for 10 damage per second for 30 seconds instead.')
_chain_set('good_one_with_the_snow', 'bm', text=CHAIN_PERKS[('good_one_with_the_snow', 'bm')][1] + ' You have the '
           'Call of Winter power: every 12 hours, three frost atronachs and six ice wraiths fight for you for '
           '60 seconds.')
_chain_set('good_reading_the_dragon_tongue', 'bm', text=CHAIN_PERKS[('good_reading_the_dragon_tongue', 'bm')][1]
           + ' When you shout, a dragon priest fights for you for 30 seconds (one at a time).')
_chain_set('good_the_shooting_star', 'am', text=CHAIN_PERKS[('good_the_shooting_star', 'am')][1] + ' '
           + SECOND_HEART_TEXT)
_chain_set('good_the_shooting_star', 'bm', text=CHAIN_PERKS[('good_the_shooting_star', 'bm')][1] + ' '
           + SECOND_HEART_TEXT, later='the dual-wielding aura')
for (_oid, _part) in (('good_the_lonely_khajiit_ghost', 'a'), ('good_one_with_the_snow', 'bm'),
                      ('good_reading_the_dragon_tongue', 'bm'), ('good_the_shooting_star', 'am'),
                      ('good_the_shooting_star', 'bm')):
    _name, _text, _effs, _entries, _scripts = CHAIN_PERKS[(_oid, _part)]
    _k = chain_key(_oid, _part)
    if _entries:
        SCRIPT_CARRIERS.pop(_k, None)
        PERKS[_k] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[_k] = (_name, _text)

# ==========================================================================================
# Stage 4 step 4 build 4c (0.19.0): the passives, and what step 1 left. Each Good moment gives a script
# bonus (WAY_PlayerAlias.AddBonus -> StartOn); WAY_GoodChains runs the hit / kill ones and
# WAY_ChainAuras the timed ones.
# ==========================================================================================
START_WHATS = ['small_animals_help', 'heal_pulse', 'shock_touch', 'shocking_comeback', 'down_you_go',
               'fire_touch', 'banisher_blast']
SCRIPTS['good_foxy'] = SCRIPTS['good_foxy'] + [('small_animals_help', N('good_foxy.help_chance'), None)]
SCRIPTS['good_heart_and_soul_healing'] = SCRIPTS.get('good_heart_and_soul_healing', []) + [('heal_pulse', 5, None)]
SCRIPTS['good_struck_by_lightning'] = SCRIPTS.get('good_struck_by_lightning', []) + [('shock_touch', 1, None), ('shocking_comeback', 1, None)]
SCRIPTS['good_throwing_hands'] = SCRIPTS.get('good_throwing_hands', []) + [('down_you_go', 1, None)]
SCRIPTS['good_fire_and_flame'] = SCRIPTS.get('good_fire_and_flame', []) + [('fire_touch', 1, None)]
SCRIPTS['good_banisher_of_daedra'] = SCRIPTS.get('good_banisher_of_daedra', []) + [('banisher_blast', 1, None)]
WATCHER_NEEDED |= {'shock_touch', 'down_you_go', 'fire_touch', 'banisher_blast'}   # hits and kills

# numbers the design leaves open are marked "picked" (flagged to Rusted-1)
CHAIN_HIT.update({'ShockTouchStun': N('good_struck_by_lightning.paralyze_chance'),        # picked: "small paralysis chance" -> 5% for 5 s
                  'ShockTouchDrain': 5,       # picked: "drain the target's Magicka to you" -> 5 per hit
                  'BanisherMeters': 7, 'BanisherEvery': 60, 'BanisherFinish': N('good_banisher_of_daedra.finish_health'), 'DownSeconds': 15})
AURA_NUM.update({'FoxyHelp': N('good_foxy.help_chance'), 'FoxyMeters': 20,       # picked: animals within 20 m
                 'FoxyEvery': 10,                        # picked: a new roll every 10 s of a fight
                 'ComebackPct': N('good_struck_by_lightning.comeback_health'), 'ComebackMeters': 10, 'ComebackEvery': 30,
                 'FireStartHeal': 1, 'PulseHeal': 5, 'PulseEvery': 5, 'PulseMeters': 15})
FIRE_TOUCH = {'per_second': 2, 'seconds': 15}            # picked: the 15 s burn deals 2 fire damage a second
BANISH_EFFECTS = ['BanishFFActor50', 'BanishFFActor75', 'EnchBanishFFContact']   # vanilla banishing
BANISHER_EXPLOSION = 'FireBallExp01'                     # vanilla Fireball's blast (look and sound, no damage)

CHAIN_HIT_EFFECTS.update({
    # keeps fire's keywords: the enemy counts as burning (Fire and flame's healing) and a kill as a fire kill
    'WAY_FxGoodBurn': ('FireDamageFFAimed', 'Burning', {}),
    # exact numbers: no keywords and no resistance, so fire / shock perks and resistances don't change them
    'WAY_FxBanisherFire': ('FireDamageFFAimed', 'Banishing Fire', {'drop': ('KSIZ', 'KWDA'), 'resist': -1}),
    'WAY_FxComebackShock': ('ShockDamageFFAimed', 'Shocking Comeback', {'drop': ('KSIZ', 'KWDA'), 'resist': -1}),
})
SCRIPT_SPELLS.update({
    'WAY_SpGoodBurn': ('GoodBurn', 'Burning', [('WAY_FxGoodBurn', FIRE_TOUCH['per_second'], FIRE_TOUCH['seconds'])]),
    'WAY_SpBanisherFire': ('BanisherFire', 'Banishing Fire', [('WAY_FxBanisherFire', 150, 0), ('WAY_FxBanisherFire', 15, 10)]),
    'WAY_SpBanisherFireDaedra': ('BanisherFireDaedra', 'Banishing Fire', [('WAY_FxBanisherFire', 300, 0),
                                                                          ('WAY_FxBanisherFire', 30, 10)]),
    'WAY_SpChainStun15': ('ChainStun15', 'Stunned', [('WAY_FxChainParalyze', 0, 15)]),
})
AURA_SPELLS.update({
    'WAY_SpComeback': ('ChainComeback', 'Shocking Comeback', 3, [('WAY_FxComebackShock', 20, 10),
                                                                  ('WAY_FxChainParalyze', 0, 5)]),
})
TEST_WEAK_DAEDRA = 'EncAtronachFlame'   # level 5
PULSE_SHADER = 'HealFXS'                 # 0.19.1: vanilla healing glow on allies the pulse heals
TEST_FOX = 'EncFox'

SCRIPT_CARRIERS['good_foxy'] = ('Foxy', 'Foxes, rabbits, chickens and goats no longer run from you. In a fight, each '
                                'one within 20 meters has a {good_foxy.help_chance}% chance to fight beside you until the fight ends.')
def _start_text(oid, text):
    name, _old, entries = PERKS[oid]
    PERKS[oid] = (name, text, entries)
_start_text('good_heart_and_soul_healing', 'Healing spells cost {good_heart_and_soul_healing.cost}% less. While you cast a healing spell, and for 5 '
            'seconds after, your followers and summons within 15 meters heal 5 Health every 5 seconds.')
_start_text('good_struck_by_lightning', 'Shock spells are {good_struck_by_lightning.damage}% stronger, drain 5 Magicka from the enemy to you, and '
            'have a {good_struck_by_lightning.paralyze_chance}% chance to paralyze them for 5 seconds. Shocking Comeback: when you fall below {good_struck_by_lightning.comeback_health}% Health, '
            'enemies within 10 meters are stunned for 5 seconds and take 20 shock damage per second for 10 seconds '
            '(at most every 30 seconds).')
_start_text('good_throwing_hands', 'Unarmed attacks deal {good_throwing_hands.damage}% more damage. Down you go: an unarmed power attack that '
            'lands while you are jumping (or just after) knocks the enemy down for 15 seconds.')
_start_text('good_fire_and_flame', 'Fire spells are {good_fire_and_flame.damage}% stronger and leave the enemy burning for 15 seconds (2 fire '
            'damage per second). In a fight, every burning enemy within 20 meters heals you 1 Health per second.')
_start_text('good_banisher_of_daedra', 'Daedra deal {good_banisher_of_daedra.taken}% less damage to you. A daedra you kill or banish explodes in a '
            'fireball: enemies within 7 meters take 150 fire damage and then 15 per second for 10 seconds, daedra '
            'take double, and daedra left under {good_banisher_of_daedra.finish_health}% Health are destroyed. At most once a minute.')

# ==========================================================================================
# Stage 4 step 4 build 4d (0.20.0): Minor Oblivion Gate (Scamps for chores B; B Mastery: two at once).
# The spell runs UsePower(10); WAY_ChainAuras.OpenGate places the gate (WAY_MinorGate), which runs itself
# (0.20.1: its own timer, a floating ball of conjuration light).
# ==========================================================================================
SCHOOL_LEVEL['Expert'] = (75, 'ConjurationExpert75')
GATE_TEXT = ('A small gate to Oblivion, a floating ball of conjuration light, opens in front of you for 2 minutes. '
             'Every 5 seconds a Dremora or a flame atronach comes through to fight for you, up to 5 at a time. '
             'When the gate closes, they go back.')
CHAIN_POWERS['scampsB'] = (10, 'spell', 'Minor Oblivion Gate', 'WAY_SpellMinorOblivionGate', 'Expert', 120,
                           'SummonDremoraLord', GATE_TEXT)
GOOD_POWER_KEYWORDS['WAY_SpellMinorOblivionGate'] = ['MagicSummonFire']   # a daedra summon: Scamps B's cost and speed
ALL_POWERS = sorted(list(GOOD_POWERS.values()) + list(CHAIN_POWERS.values()))
CHAIN_REACTS.update({'scampsB': ('good_scamps_for_chores', 'b'), 'scampsBM': ('good_scamps_for_chores', 'bm')})
AURA_REACTS += ['scampsB', 'scampsBM']
# the design's numbers, plus two picked ones (flagged to Rusted-1)
GATE = {'Seconds': 120, 'Meters': 3,          # WAY_ChainAuras ('Gate' + key)
        'Height': 100}        # picked (0.20.1): the ball floats 100 units (about 1.4 m) up
GATE_SPAWN = {'Every': 5, 'Max': 5,           # WAY_MinorGate ('Gate' + key)
              'LevelPct': 60,     # picked: "medium powered" = the strongest kind whose level is at most 60% of yours
              'DremoraPct': 50,   # picked: half Dremora, half flame atronachs
              'ScalePct': 300}    # picked (0.20.1): the hand's summoning ball, three times as big
GATE_DREMORA = ['EncDremoraMelee01', 'EncDremoraMelee02', 'EncDremoraMelee03', 'EncDremoraMelee04',
                'EncDremoraMelee05']                                   # levels 6, 12, 19, 27, 36 (never 46 / Lord)
GATE_ATRONACH = ['SummonAtronachFlame', 'SummonAtronachFlamePotent']   # levels 5, 10
GATE_MODEL = 'Magic\\SummonHandFX01.nif'   # 0.20.1: vanilla's conjuration casting-hand ball, on its own
GOOD_SUMMONS.update({'WAY_GateDremora%d' % (i + 1): (t, 'Dremora', GATE['Seconds'], False)
                     for i, t in enumerate(GATE_DREMORA)})
GOOD_SUMMONS.update({'WAY_GateAtronach%d' % (i + 1): (t, 'Flame Atronach', GATE['Seconds'], False)
                     for i, t in enumerate(GATE_ATRONACH)})
_chain_set('good_scamps_for_chores', 'b', text='Daedra summoning spells cost {good_scamps_for_chores.b_cost}% less and cast {good_scamps_for_chores.b_cast}% faster. You know '
           'the Minor Oblivion Gate spell (Expert Conjuration, 120 Magicka): ' + GATE_TEXT[0].lower() + GATE_TEXT[1:]
           + ' One gate at a time.')
CHAIN_PERKS[('good_scamps_for_chores', 'bm')] = ('Scamps Mastery: Dagon\'s Heir',   # picked name
                                                 'You can keep two Minor Oblivion Gates open at once.', [], [], [])
CHAIN_LATER[('good_scamps_for_chores', 'bm')] = 'the Breach of Oblivion power'
for (_oid, _part) in (('good_scamps_for_chores', 'b'), ('good_scamps_for_chores', 'bm')):
    _name, _text, _effs, _entries, _scripts_ = CHAIN_PERKS[(_oid, _part)]
    _k = chain_key(_oid, _part)
    if _entries:
        SCRIPT_CARRIERS.pop(_k, None)
        PERKS[_k] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[_k] = (_name, _text)

# ==========================================================================================
# Stage 4 step 4 build 4e-1 (0.21.0): Summon the Legion (Kinship with the dead A Mastery).
# Docs/Undead_Powers_Design.md. The power runs UsePower(11); WAY_Army (a second script on the creator
# quest, with its own timer, so it keeps running through doors) brings the Legion in waves, keeps its
# formation, hands out targets and sends it back after 5 in-game hours. While the Legion is out, a small
# second power (UsePower(12), Rally the Legion) switches where it fights: with its commander or around you.
# Rusted-1 (2026-12-07): fitted armor copies (the skeletons wear real armor), Rally as a small extra power.
# ==========================================================================================
LEGION_TEXT = ('Seventeen armored skeletons fight for you for 5 in-game hours: 8 warriors, 4 archers, 2 battle mages, '
               'and a commander with 2 guardians. They arrive in waves and fight as one, going after big groups and strong enemies first. Within 20 meters '
               'of the commander, you and your allies deal {good_kinship_with_the_dead.am_aura}% more damage and take {good_kinship_with_the_dead.am_aura}% less. Once a day; using '
               'it again while they are out sends them back without using up the day.')
RALLY_TEXT = ('While the Legion is out: switch between following its commander into the fight (going after big '
              'groups and strong enemies) and holding around you (only fighting enemies near you).')
CHAIN_POWERS['kinAM'] = (11, 'lesser', 'Summon the Legion', 'WAY_PowerSummonTheLegion', None, 0, 'NN01PerkEffect',
                         LEGION_TEXT)
# powers that belong to no chain part (given and taken by script): same fields as CHAIN_POWERS
ARMY_POWERS = {'legionRally': (12, 'lesser', 'Rally the Legion', 'WAY_PowerRallyTheLegion', None, 0, 'NN01PerkEffect',
                               RALLY_TEXT)}
ALL_POWERS = sorted(list(GOOD_POWERS.values()) + list(CHAIN_POWERS.values()) + list(ARMY_POWERS.values()))
CHAIN_REACTS.update({'kinAM': ('good_kinship_with_the_dead', 'am')})
AURA_REACTS += ['kinAM']
CHAIN_PERKS[('good_kinship_with_the_dead', 'am')] = (
    'Kinship Mastery: The Legion',   # picked name
    'You know the Summon the Legion power: ' + LEGION_TEXT[0].lower() + LEGION_TEXT[1:], [], [], [])
CHAIN_LATER.pop(('good_kinship_with_the_dead', 'am'), None)
for (_oid, _part) in (('good_kinship_with_the_dead', 'am'),):
    _name, _text, _effs, _entries, _scripts_ = CHAIN_PERKS[(_oid, _part)]
    SCRIPT_CARRIERS[chain_key(_oid, _part)] = (_name, _text)

# The soldiers: copies of vanilla's plain skeleton (EncSkeleton01Melee1Hshield), at your level, in the
# mod's summon faction. kind -> (how many, name, combat style, outfit (vanilla armor, fitted copies),
# items [(vanilla edid, count)], spells (vanilla edids; 'aura' = the commander's aura), Magicka added)
LEGION_TEMPLATE = 'EncSkeleton01Melee1Hshield'
LEGION_UNITS = {
    'Warrior': (8, 'Legion Warrior', 'csDraugrDefensive',
                ['ArmorSteelPlateCuirass', 'ArmorSteelPlateGauntlets', 'ArmorSteelPlateBoots', 'ArmorSteelPlateHelmet',
                 'ArmorSteelShield'], [('SteelSword', 1)], [], 0),
    'Archer': (4, 'Legion Archer', 'csDraugrMissile',
               ['ArmorElvenCuirass', 'ArmorElvenGauntlets', 'ArmorElvenBoots', 'ArmorElvenHelmet'],
               [('ElvenBow', 1), ('ElvenDagger', 1), ('ElvenArrow', 50)], [], 0),
    'FireMage': (1, 'Legion Battle Mage', 'csDraugrMagic', ['TemplateClothesRobesMageAdept', 'ClothesWarlockHoodUnplayable'],
                 [('ElvenDagger', 1)],
                 ['FireballLeftHand'], 300),     # vanilla skeleton mages cast left-handed spells; picked: a dagger to fall back on
    'FrostMage': (1, 'Legion Battle Mage', 'csDraugrMagic', ['TemplateClothesRobesMageAdept', 'ClothesWarlockHoodUnplayable'],
                  [('ElvenDagger', 1)],
                  ['IceStormLeftHand'], 300),
    'Guardian': (2, 'Legion Guardian', 'csDraugrTank',
                 ['ArmorOrcishCuirass', 'ArmorOrcishGauntlets', 'ArmorOrcishBoots', 'ArmorOrcishHelmet',
                  'ArmorOrcishShield'], [('OrcishWarAxe', 1)], [], 0),
    'Commander': (1, 'Legion Commander', 'csDraugrBoss',
                  ['ArmorEbonyCuirass', 'ArmorEbonyGauntlets', 'ArmorEbonyBoots', 'ArmorEbonyHelmet'],
                  [('EbonyGreatsword', 1)], ['aura'], 0),
}
LEGION_ROLE = {'Warrior': 0, 'Archer': 1, 'FireMage': 2, 'FrostMage': 2, 'Guardian': 3, 'Commander': 4}
LEGION_WAVE = {'Warrior': 0, 'Archer': 1, 'FireMage': 2, 'FrostMage': 2, 'Guardian': 3, 'Commander': 3}
# 0.21.2 (Rusted-1: "the orc boots don't fit on the feet, the hoods on the mages were a little too low"): the
# skeleton rig calls its left foot bone "NPC L Foot [LLft ]", human armor "NPC L Foot [Lft ]", so boots,
# cuirasses and robes hung partly where a human's foot would be. Tools/skeleton_meshes.py makes copies of
# those vanilla meshes with the bone renamed. The mages wear the hoodless Adept robes with the hood vanilla's
# own skeleton mages wear (ClothesWarlockHoodUnplayable, already made for skeletons, used as is).
# Formation (picked spacing, 2 m): (right, forward) in game units from you (70 units = 1 m), facing your way.
#            [ six warriors, front line ]
#   [warrior]   [ two archers ]   [warrior]
#      [archer]      (you)      [archer]
#            [mage]       [mage]
#          [guard] [commander] [guard]
LEGION_SLOTS = {
    'Warrior': [(-350, 280), (-210, 280), (-70, 280), (70, 280), (210, 280), (350, 280), (-490, 140), (490, 140)],
    'Archer': [(-70, 140), (70, 140), (-350, 0), (350, 0)],
    'FireMage': [(-140, -140)], 'FrostMage': [(140, -140)],
    'Guardian': [(-105, -280), (105, -280)], 'Commander': [(0, -280)],
}
# WAY_Army's numbers (property 'Legion' + key; meters unless named otherwise)
LEGION = {'Hours': 5.0,            # the design: 5 in-game hours
          'WaveSeconds': 1.5,      # the design: 1-2 s between waves (picked 1.5)
          'TickSeconds': 2.0,      # the design: targets checked every couple of seconds
          'SeekMeters': 40,        # picked: with the commander, targets up to 40 m from you
          'DefendMeters': 20,      # picked: around you, only enemies within 20 m of you
          'FallenMeters': 12,      # picked: once the commander falls, only enemies within 12 m of you
          'AlertMeters': 25,       # 0.21.2 picked: out of a fight, any enemy within 25 m of you is attacked at once
          'GroupMeters': 6,        # picked: enemies within 6 m of each other count as one group
          'LeashMeters': 50}       # picked: out of a fight, a soldier further than 50 m (or left behind a door) catches up
# 0.21.2 (Rusted-1: "They die, really fast"): vanilla's skeleton class starts at 20 Health with skills near
# 20, so on arrival each soldier gets Health as a share of your own base Health (by role: warrior, archer,
# mage, guardian, commander) and its fighting skills set to your level + 30 (at least 40, at most 100).
LEGION_HEALTH_PCT = [100, 75, 75, 150, 200]     # picked
LEGION_SKILL = {'Plus': 30, 'Min': 40}           # picked
# 0.21.2 (Rusted-1: "they all go into each other"): out of a fight they no longer hold slots around you (that
# turned the whole block whenever you turned). Each kind follows you with its own follow package, a copy
# of vanilla's summoned-wolf one with its own distance (min, max game units; 70 = 1 m), so they move as a
# loose group; the guardians still keep by the commander. Picked distances:
LEGION_FOLLOW = {'Warrior': (250, 550), 'Archer': (450, 800), 'FireMage': (400, 700), 'FrostMage': (400, 700),
                 'Guardian': (200, 450), 'Commander': (200, 450)}
LEGION_AGGRESSION = 1    # 0.21.2: aggressive (attack enemies on sight); the mod's other summons stay unaggressive
LEGION_LIFETIME = 7200.0           # safety net: a soldier the controller lost goes back after 2 real hours
LEGION_AURA = {'Meters': 20, 'Pct': N('good_kinship_with_the_dead.am_aura')}
# The aura: +25% damage, and "+25% to all damage resistances" read as 25% less damage from weapons and
# from fire, frost and shock spells (relative, so it stacks with any overhaul's own perks).
LEGION_AURA_ENTRIES = [E('attack_damage', up(LEGION_AURA['Pct'])),
                       E('spell_magnitude', up(LEGION_AURA['Pct']), t1=DAMAGE_SPELL),
                       E('incoming_damage', down(LEGION_AURA['Pct'])),
                       E('incoming_spell', down(LEGION_AURA['Pct']), t1=DAMAGE_EFFECT)]

# ==========================================================================================
# Stage 4 step 4 build 4e-2 (0.22.0): Summon the Swarm (Kinship with the dead B Mastery).
# Docs/Undead_Powers_Design.md. The power runs UsePower(13); the same WAY_Army runs it (one Kinship Mastery,
# so one army at a time). The Swarm arrives in the formation like the Legion, then breaks into squads of 4
# that each hunt their own enemy, the weakest first (bosses and dragons only when nothing else is left), so
# the player can take the big one. The commander stays near the player with his 2 guardians; within 35 m
# of him everyone on the player's side moves and attacks 10% faster. A fallen soldier (not the commander)
# may rise once more, weaker. Everything 0.21.2 gave the Legion (follow packages, Health and skills from
# the player, aggressive, attacking enemies near the player at once, the skeleton-fitted meshes) is used.
# ==========================================================================================
SWARM_TEXT = ('Thirty-one skeletons fight for you for 5 in-game hours: 16 warriors, 8 archers, 4 mages, and a '
              'commander with 2 guardians. They arrive in waves, then split into small groups that hunt the '
              'weakest enemies first. Within 35 meters of the commander, you and your allies move and attack '
              '{good_kinship_with_the_dead.bm_aura}% faster. A fallen skeleton has a {good_kinship_with_the_dead.bm_rise_chance}% chance to rise once more, weaker. Once a day; using it '
              'again while they are out sends them back without using up the day.')
CHAIN_POWERS['kinBM'] = (13, 'lesser', 'Summon the Swarm', 'WAY_PowerSummonTheSwarm', None, 0, 'NN01PerkEffect',
                         SWARM_TEXT)
ALL_POWERS = sorted(list(GOOD_POWERS.values()) + list(CHAIN_POWERS.values()) + list(ARMY_POWERS.values()))
CHAIN_REACTS.update({'kinBM': ('good_kinship_with_the_dead', 'bm')})
AURA_REACTS += ['kinBM']
CHAIN_PERKS[('good_kinship_with_the_dead', 'bm')] = (
    'Kinship Mastery: The Swarm',    # picked name, like the Legion's
    'You know the Summon the Swarm power: ' + SWARM_TEXT[0].lower() + SWARM_TEXT[1:], [], [], [])
CHAIN_LATER.pop(('good_kinship_with_the_dead', 'bm'), None)
for (_oid, _part) in (('good_kinship_with_the_dead', 'bm'),):
    _name, _text, _effs, _entries, _scripts_ = CHAIN_PERKS[(_oid, _part)]
    SCRIPT_CARRIERS[chain_key(_oid, _part)] = (_name, _text)

# kind -> (how many, name, combat style, outfit, items, spells, Magicka added), as LEGION_UNITS
SWARM_UNITS = {
    'Warrior': (16, 'Swarm Warrior', 'csDraugrOffensive',
                ['ArmorIronCuirass', 'ArmorIronGauntlets', 'ArmorIronBoots', 'ArmorIronHelmet', 'ArmorIronShield'],
                [('IronSword', 1)], [], 0),
    'Archer': (8, 'Swarm Archer', 'csDraugrMissile',
               ['ArmorLeatherCuirass', 'ArmorLeatherGauntlets', 'ArmorLeatherBoots', 'ArmorLeatherHelmet'],
               [('HuntingBow', 1), ('IronDagger', 1), ('IronArrow', 50)], [], 0),
    # the design: novice mages. Picked: Novice robes with vanilla's skeleton mage hood (as the Legion's), and
    # vanilla's left-handed Firebolt / Ice Spike (Flames and Frostbite only reach a few meters)
    'FireMage': (2, 'Swarm Mage', 'csDraugrMagic', ['TemplateClothesRobesMageNovice', 'ClothesWarlockHoodUnplayable'],
                 [('IronDagger', 1)], ['FireboltLeftHand'], 150),
    'FrostMage': (2, 'Swarm Mage', 'csDraugrMagic', ['TemplateClothesRobesMageNovice', 'ClothesWarlockHoodUnplayable'],
                  [('IronDagger', 1)], ['IceSpikeLeftHand'], 150),
    'Guardian': (2, 'Swarm Guardian', 'csDraugrTank',
                 ['ArmorSteelCuirassA', 'ArmorSteelGauntletsA', 'ArmorSteelBootsA', 'ArmorSteelHelmetA', 'ArmorSteelShield'],
                 [('SteelWarAxe', 1)], [], 0),
    'Commander': (1, 'Swarm Commander', 'csDraugrBoss',
                  ['ArmorOrcishCuirass', 'ArmorOrcishGauntlets', 'ArmorOrcishBoots', 'ArmorOrcishHelmet'],
                  [('OrcishGreatsword', 1)], ['aura'], 0),
}
SWARM_ROLE = LEGION_ROLE
# Formation (the design's square, wider): (right, forward, wave, squad) in game units from you, facing your
# way. Waves of at most 8: front warriors, the other warriors, archers, mages, the commander and guardians.
# Squads of 4 (picked): warriors 0-3, archers 4-5, mages 6; -1 = the commander and his guardians.
#      [ warriors: four squads, front line and wings ]
#   [archers]  [ archers ]  [archers]
#             [ four mages ]
#        [guard] [commander] [guard]
SWARM_SLOTS = {
    'Warrior': [(-490, 280, 0, 0), (-350, 280, 0, 0), (-210, 280, 0, 0), (-70, 280, 0, 0),
                (70, 280, 0, 1), (210, 280, 0, 1), (350, 280, 0, 1), (490, 280, 0, 1),
                (-770, 280, 1, 2), (-630, 280, 1, 2), (-700, 140, 1, 2), (-560, 140, 1, 2),
                (630, 280, 1, 3), (770, 280, 1, 3), (560, 140, 1, 3), (700, 140, 1, 3)],
    'Archer': [(-420, 0, 2, 4), (-280, 0, 2, 4), (-210, 140, 2, 4), (-70, 140, 2, 4),
               (70, 140, 2, 5), (210, 140, 2, 5), (280, 0, 2, 5), (420, 0, 2, 5)],
    'FireMage': [(-210, -140, 3, 6), (210, -140, 3, 6)], 'FrostMage': [(-70, -140, 3, 6), (70, -140, 3, 6)],
    'Guardian': [(-105, -280, 4, -1), (105, -280, 4, -1)], 'Commander': [(0, -280, 4, -1)],
}
# WAY_Army's numbers for the Swarm (property 'Swarm' + key; meters unless named otherwise). All picked
# unless the design gave them.
SWARM = {'Hours': 5.0,            # the design: 5 in-game hours
         'WaveSeconds': 1.5,      # as the Legion
         'TickSeconds': 2.0,      # as the Legion
         'SeekMeters': 40,        # in a fight, squads hunt enemies up to 40 m from you
         'DefendMeters': 15,      # the commander (and his guardians once he falls) only fight enemies within 15 m of you
         'AlertMeters': 25,       # out of a fight, enemies within 25 m of you are hunted at once (as the Legion)
         'LeashMeters': 60,       # out of a fight, a soldier further than 60 m (or behind a door) catches up
         'RisePct': N('good_kinship_with_the_dead.bm_rise_chance'),           # the design: "a chance to rise once more"
         'RiseHealthPct': 50,     # the design: "as a weaker skeleton": half its Health
         'AuraMeters': 35,        # the design
         'AuraPct': N('good_kinship_with_the_dead.bm_aura'),           # the design: +10% movement and attack speed
         'SquadNearMeters': 15}   # 0.22.1: a squad picks among enemies within 15 m of it before those further away
# Health as % of your base Health (warrior, archer, mage, guardian, commander) and skills: your level + 15
# (at least 30, at most 100). Weaker one by one than the Legion (iron and leather), but nearly twice as many.
SWARM_HEALTH_PCT = [60, 50, 50, 100, 150]
SWARM_SKILL = {'Plus': 15, 'Min': 30}
# Follow distances (min, max game units): spread wider than the Legion; the commander and guardians close.
SWARM_FOLLOW = {'Warrior': (300, 700), 'Archer': (500, 900), 'FireMage': (450, 800), 'FrostMage': (450, 800),
                'Guardian': (150, 350), 'Commander': (150, 350)}
SWARM_AGGRESSION = 1
SWARM_LIFETIME = LEGION_LIFETIME
# The commander's aura: movement speed by a cloak (SpeedMult +10 on top of 100 is relative, and the hidden
# carry-weight nudge makes it apply at once); attack speed by the DLL's attack-speed hook (x1.10 on top of
# whatever the game and other mods worked out), for the player and everyone not hostile to the player
# within 35 m of him.

# Both armies, for the record builder and the checker
ARMIES = {
    'Legion': dict(units=LEGION_UNITS, role=LEGION_ROLE, wave=LEGION_WAVE, slots=LEGION_SLOTS, nums=LEGION,
                   health=LEGION_HEALTH_PCT, skill=LEGION_SKILL, follow=LEGION_FOLLOW, aggression=LEGION_AGGRESSION,
                   lifetime=LEGION_LIFETIME),
    'Swarm': dict(units=SWARM_UNITS, role=SWARM_ROLE, wave=None, slots=SWARM_SLOTS, nums=SWARM,
                  health=SWARM_HEALTH_PCT, skill=SWARM_SKILL, follow=SWARM_FOLLOW, aggression=SWARM_AGGRESSION,
                  lifetime=SWARM_LIFETIME),
}

# ==========================================================================================
# Stage 4 step 4 build 4f (0.23.0): Breach of Oblivion (Scamps for chores B Mastery). The power runs
# UsePower(14); WAY_ChainAuras.OpenBreach places the gate (WAY_Breach, its own timer, like the Minor Gate).
# The design: "summons an oblivion portal onto that location that has a beam on it that will deal continuous
# fire damage to targets around. A constant vortex of fire will be around it as well, dealing fire damage to
# all those who come close. It will constantly summon mid level Dremora that will swarm the battlefield with
# reckless abandon, max 30 on the field at a time. Lasts 5 in-game hours. A Dremora, Flame Atronach, or rarely
# a Dremora Lord is spawned every 4 seconds. Can be used once a day."
# Decided with Rusted-1 (2026-12-07 / 2026-12-08): the gate is The Cause's Oblivion gate (Creation Club) when that
# is installed, never shipped and not required; without it, a vanilla conjuration portal stands in. About 5 m
# tall. No collision (the DLL turns it off; no model edits). The beam burns one enemy at a time. The fire ring
# is a fire cloak around the portal (vanilla Flame Cloak's look). An MCM setting for the maximum (default 30).
BREACH_TEXT = ('A small Oblivion gate opens in front of you for 5 in-game hours. A beam of fire from the gate burns '
               'the nearest enemy, and a cloak of fire around it burns enemies who come close. Every 4 seconds a '
               'Dremora, a flame atronach or, rarely, a Dremora Lord comes through to fight for you, up to 30 at '
               'a time. When the gate closes, they go back. Once a day; using it again while the gate is open '
               'closes it without using up the day.')
CHAIN_POWERS['scampsBM'] = (14, 'lesser', 'Breach of Oblivion', 'WAY_PowerBreachOfOblivion', None, 0, 'NN01PerkEffect',
                            BREACH_TEXT)
ALL_POWERS = sorted(list(GOOD_POWERS.values()) + list(CHAIN_POWERS.values()) + list(ARMY_POWERS.values()))
CHAIN_PERKS[('good_scamps_for_chores', 'bm')] = (
    'Scamps Mastery: Dagon\'s Heir',
    'You can keep two Minor Oblivion Gates open at once. You know the Breach of Oblivion power: '
    + BREACH_TEXT[0].lower() + BREACH_TEXT[1:], [], [], [])
CHAIN_LATER.pop(('good_scamps_for_chores', 'bm'), None)
SCRIPT_CARRIERS[chain_key('good_scamps_for_chores', 'bm')] = CHAIN_PERKS[('good_scamps_for_chores', 'bm')][:2]
# The rare Dremora Lord: vanilla Conjure Dremora Lord's (level 46), as the gate's other daedra
GOOD_SUMMONS['WAY_BreachDremoraLord'] = ('SummonEncDremoraLord', 'Dremora Lord', GATE['Seconds'], False)
BREACH = {'Hours': 5,          # the design
          'Every': 4,          # the design: one every 4 seconds
          'Max': 30,           # the design (and the MCM setting's default)
          'LordPct': 10,       # picked: "rarely" a Dremora Lord, 1 in 10
          'DremoraPct': 55,    # picked: of the rest, Dremora a bit more often than flame atronachs (55 / 35)
          'LevelPct': 60,      # "mid level": as the Minor Gate, the strongest kind at most 60% of your level
          'SpawnMeters': 60,   # picked: daedra come through only while you're within 60 m of the gate
          'BeamMeters': 25,    # picked: the beam reaches enemies within 25 m of the gate
          'RingMeters': 4,     # picked: the fire ring burns enemies within 4 m of the gate's middle
          'Meters': 8}         # picked: the gate opens 8 m in front of you
BREACH_MAX_CHOICES = [30, 25, 20, 15, 10, 5]   # the MCM setting cycles through these (default first)
BREACH_BEAM_PER_SECOND = 20    # picked: fire damage per second from the beam (vanilla Flames: 8)
BREACH_RING_PER_SECOND = 15    # picked: fire damage per second in the ring (vanilla Flame Cloak: 8)
BREACH_BEAM_PROJECTILE = 0x252C6   # vanilla DragonFireProjectile02: a dragon's fire stream, reaching 28 m
# The gate's looks, in the order "Automatic" tries them (0.23.1: Rusted-1's other gate mods as two more looks; the
# MCM's Settings can pick any installed one; 0.23.2: See Through Portals' gate, and the installer can pick the
# look too). Each: (plugins it needs, MCM name, model, scale %, lift, beam height, ring height, ring scale %, solid,
# portal height, portal scale %). Heights in game units (70 = 1 m), from the
# gate's origin (after the lift). "Solid": the model has collision, which the DLL turns off. The portal: the
# conjuration ball placed in the opening of a gate model that is only a frame (0 = none). Other mods' models are
# only pointed at while their plugin is loaded; none of their files are shipped and none is required.
BREACH_CAUSE_PLUGIN = 'ccBGSSSE067-DaedInv.esm'
BREACH_STP_PLUGIN = 'Creation Club better cubemaps.esp'   # See Through Portals and Oblivion Gates (Nexus 156264)
BREACH_LOOKS = {
    # 0.23.2: See Through Portals and Oblivion Gates' version of The Cause's gate: the same model (same size,
    # same opening and closing), with a portal you can see the Deadlands through. Its textures are The Cause's,
    # so it needs both plugins. First for Automatic: players who installed it want it. 0.23.3: its "inside" model
    # (the door that stands in Tamriel) shows the Deadlands; the "outside" one (0.23.2) showed the Tamriel side
    # (Rusted-1: "the portal made for the snow elves").
    'CauseSeeThrough': ((BREACH_CAUSE_PLUGIN, BREACH_STP_PLUGIN), 'The Cause, see-through',
                        'creationclub\\bgssse067\\clutter\\oblivion\\obliviongate_inside.nif', 70, 0, 290, 170, 300, 1, 0, 0),
    # The Cause's gate: 7.3 m tall at full size (its visible model; its collision box reaches further down), so 70%
    # is about 5 m (Rusted-1). Beam from near its top, the cloak around its middle. Its own portal and animation.
    'Cause': ((BREACH_CAUSE_PLUGIN,), 'The Cause',
              'CreationClub\\BGSSSE067\\Clutter\\Oblivion\\OblivionGate.nif', 70, 0, 290, 170, 300, 1, 0, 0),
    # s6o6t Lore - Oblivion Gates (Nexus 50933): an empty gate frame, 5.5 m tall and 4.3 m wide at full size; 90%
    # is about 4.9 m (picked, "about 5 m"). Its opening is about 1.8 m wide, centered 1.9 m up at 90%: the ball at
    # 500% (about 1.6 m) fills it (picked). Beam from near its 4.4 m top, the cloak around its middle (picked).
    'S6o6t': (('s6o6t Lore - Oblivion Gates.esp',), 's6o6t Lore',
              'son6of6tredis\\Deadlands\\OblivionGate.nif', 90, 0, 270, 140, 300, 1, 117, 500),
    # Oblivion Gates Remade (Nexus 9040): an empty gate frame, 11.6 m tall and 11 m wide at full size; 43% is
    # about 5 m (picked). Its opening is about 1.8 m wide at 43%, centered about 1.9 m up: the ball at 500% (picked).
    # Beam from near its 4.9 m top, the cloak around its middle (picked).
    'Remade': (('Oblivion Gates Remade.esp',), 'Gates Remade',
               'pabulum\\oblivion gates remade\\obgatefull01a.nif', 43, 0, 300, 150, 300, 1, 133, 500),
    # Always there: the Minor Gate's conjuration ball, 8 times as big, floating 3.5 m up; the beam from the ball,
    # the cloak around it lower down (picked)
    'Vanilla': ((), 'Conjuration ball', GATE_MODEL, 800, 250, 0, -80, 300, 0, 0, 0),
}
# 0.23.2: the installer's (FOMOD) choice of look: one small file in SKSE\Plugins\WhoAreYou per look, until the
# player picks one in the MCM
BREACH_LOOK_FILES = {'CauseSeeThrough': 'breach_look_cause_see_through.json', 'Cause': 'breach_look_cause.json',
                     'S6o6t': 'breach_look_s6o6t.json', 'Remade': 'breach_look_remade.json',
                     'Vanilla': 'breach_look_ball.json'}
BREACH_RING_MODEL = 'Magic\\FXFireCloak01.nif'   # vanilla Flame Cloak's fire, on its own around the gate
BREACH_BEAM_SOURCE_MODEL = 'Effects\\FXEmptyObject.nif'

# ==========================================================================================
# Stage 4 step 5a (0.24.0): the research parts that need no choice (Docs/Stage4_Step5_Research.md).
# - The ingredient hunter A / A Mastery: brewing 3x / 5x: vanilla's "number of potions created" perk entry
#   (Ordinator's Double Toil and Trouble, Apothecary and Artificer use it; each adds 1). Added, so an
#   overhaul's own extra potions still come on top.
# - The useful lockpick B: a breaking lockpick has a 5% chance to open the lock (WhoAreYou.dll).
# - Bending the world A Mastery: enemies within 10 m of a Magelight that has landed are marked every second
#   (a 2 s effect); the perk makes marked enemies deal you 5% less damage and take 5% more from you.
# - East Empire sailor: holding your breath 5% longer (WhoAreYou.dll stretches the breath timer).
# - The Shooting star B Mastery's dual-wielding aura was built in 2a (0.14.0); its "still to come" label goes.
# ==========================================================================================
EP['potions_created'] = (89, 2)   # tab 1 the potion; as Ordinator's Double Toil and Trouble
_chain_set('good_the_ingredient_hunter', 'a',
           text='Potions you make are {good_the_ingredient_hunter.a_potency}% stronger, and each brew makes three potions.',
           add_entries=[E('potions_created', 2, func='add')])
_chain_set('good_the_ingredient_hunter', 'am', 'Hunter Mastery: Maximum Output', 'Each brew makes five potions.',
           add_entries=[E('potions_created', 2, func='add')], later='getting ingredients back')
LOCK_BREAK_OPEN_PCT = N('good_the_useful_lockpick.b_open_chance')  # the design: "a broken lockpick has a 5% chance to open the lock"
_chain_set('good_the_useful_lockpick', 'b', 'Lockpick: Lucky Break',
           'When a lockpick breaks, there is a {good_the_useful_lockpick.b_open_chance}% chance the lock opens anyway.')
CHAIN_REACTS.update({'lockB': ('good_the_useful_lockpick', 'b'), 'bendAM': ('good_bending_the_world', 'am')})
AURA_REACTS += ['lockB', 'bendAM']
MAGELIGHT_MARK = [c('HasMagicEffect', 'WAY_FxMagelightMark')]
CHAIN_HIT_EFFECTS.update({
    # a hidden mark (no art, no magnitude); Bending Mastery's perk entries look for it
    'WAY_FxMagelightMark': ('NN01PerkEffect', 'Magelight Weakness', {'archetype': 1, 'av': -1,
                                                                     'flags_off': ('no_duration',),
                                                                     'flags_on': ('no_hit_event',)}),
})
SCRIPT_SPELLS.update({'WAY_SpMagelightMark': ('MagelightMark', 'Magelight Weakness', [('WAY_FxMagelightMark', 0, 2)])})
AURA_NUM.update({'MagelightMeters': 10,   # the design: "enemies within 10 meters"
                 'MagelightPct': N('good_bending_the_world.am_mark')})      # the design: 5% less damage dealt, 5% more taken
_chain_set('good_bending_the_world', 'am',
           text=CHAIN_PERKS[('good_bending_the_world', 'am')][1] + ' Where your Magelight lands, enemies within 10 '
           'meters of it deal you {good_bending_the_world.am_mark}% less damage and take {good_bending_the_world.am_mark}% more from you.',
           add_entries=damage_to(N('good_bending_the_world.am_mark'), MAGELIGHT_MARK) + damage_from(N('good_bending_the_world.am_mark'), MAGELIGHT_MARK))
CHAIN_LATER.pop(('good_the_shooting_star', 'bm'), None)   # the aura passed in build 2a; the Second Heart in 4b
BREATH_PCT = N('good_east_empire_sailor.breath')  # the design: "hold breath 5% longer"
START_WHATS.append('hold_breath')
SCRIPTS['good_east_empire_sailor'] = SCRIPTS.get('good_east_empire_sailor', []) + [('hold_breath', BREATH_PCT, None)]
PERKS['good_east_empire_sailor'] = (PERKS['good_east_empire_sailor'][0], PERKS['good_east_empire_sailor'][1][:-1]
                                    + ', and you can hold your breath {good_east_empire_sailor.breath}% longer underwater.',
                                    PERKS['good_east_empire_sailor'][2])
B['good_east_empire_sailor'] = B['good_east_empire_sailor'][:2] + ('all',)
for _key in (('good_the_ingredient_hunter', 'a'), ('good_the_ingredient_hunter', 'am'),
             ('good_the_useful_lockpick', 'b'), ('good_bending_the_world', 'am'), ('good_the_shooting_star', 'bm')):
    _name, _text, _effs, _entries, _scripts = CHAIN_PERKS[_key]
    _k = chain_key(*_key)
    if _entries:
        SCRIPT_CARRIERS.pop(_k, None)
        PERKS[_k] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[_k] = (_name, _text)
# Step 5's log-only research (Testing page switch): what WhoAreYou.dll writes is listed in the research report
AURA_NUM['BreathPct'] = BREATH_PCT
AURA_NUM['LockBreakOpenPct'] = LOCK_BREAK_OPEN_PCT

# ==========================================================================================
# Stage 4 step 5a (0.24.1): A vampire friend B Mastery. The design: "Vampires of the opposite sex may randomly
# switch to the players side and flirt with them once the battle is over. You gain 10% persuasion chance with
# vampires." Rusted-1 (2026-12-08): no lines; "they just walk up to you and give you something, it has to be of some
# value". In a fight, a hostile vampire of the opposite sex (not a boss, not essential) that falls below half Health
# has one roll: it gives up, stops fighting (WAY_VampireGiftEffect), and once the fight is over walks up to you,
# gives you a gift and leaves (fades away). The gift: from vanilla's lists that grow with your level, half the time
# a gem, half the time enchanted jewelry.
# ==========================================================================================
VAMPIRE_TURN = {'Chance': 25,       # picked (decision 15's suggestion): 1 in 4
                'Health': 50,       # picked: the roll comes when the vampire first falls below half Health
                'Meters': 30}       # picked: vampires within 30 m of you
VAMPIRE_GIFTS = (0x068525, 0x101072)   # Skyrim.esm LItemGems, LItemEnchJewelryAll (picked: one of the two, 50/50)
VAMPIRE_PERSUADE_PCT = N('good_a_vampire_friend.bm_persuade')  # the design: "10% persuasion chance with vampires"
_chain_set('good_a_vampire_friend', 'bm', 'Vampire Mastery: Irresistible',
           'Persuading vampires is {good_a_vampire_friend.bm_persuade}% easier. In a fight, a vampire of the opposite sex who falls below half Health '
           'may give up (1 in 4; not leaders or bosses): they stop fighting, and once the fight is over they walk up '
           'to you, give you a gift (a gem or a piece of enchanted jewelry) and leave.')
CHAIN_REACTS.update({'vampBM': ('good_a_vampire_friend', 'bm')})
AURA_REACTS += ['vampBM']
CHAIN_HIT_EFFECTS.update({
    # its script does it all: stop fighting, wait for the fight to end, walk up, give the gift, leave
    'WAY_FxVampireGift': ('NN01PerkEffect', 'Smitten', {'archetype': 1, 'av': -1, 'flags_off': ('no_duration', 'hostile', 'detrimental'),
                                                        'flags_on': ('no_hit_event',), 'script': 'WAY_VampireGiftEffect'}),
})
SCRIPT_SPELLS.update({'WAY_SpVampireGift': ('VampireGift', 'Smitten', [('WAY_FxVampireGift', 0, 300)])})
AURA_NUM.update({'VampireTurnChance': VAMPIRE_TURN['Chance'], 'VampireTurnHealth': VAMPIRE_TURN['Health'],
                 'VampireTurnMeters': VAMPIRE_TURN['Meters'], 'VampirePersuadePct': VAMPIRE_PERSUADE_PCT})
_name, _text, _effs, _entries, _scripts = CHAIN_PERKS[('good_a_vampire_friend', 'bm')]
if _entries:
    SCRIPT_CARRIERS.pop(chain_key('good_a_vampire_friend', 'bm'), None)
    PERKS[chain_key('good_a_vampire_friend', 'bm')] = (_name, _text, _entries)
else:
    SCRIPT_CARRIERS[chain_key('good_a_vampire_friend', 'bm')] = (_name, _text)

# ---- Stage 4 step 5 (0.24.2): extra arrows (Arrow through the window A and A Mastery) --------------------
# WhoAreYou.dll fires the extra arrows (Docs/Stage4_Step5_Research.md, part 1): each arrow the player shoots
# from a bow brings ARROW_EXTRA more with it, fanned out sideways ARROW_SPREAD degrees apart. They use no ammo,
# carry no poison and vanish after they hit. Bows only: a crossbow fires its one bolt (Rusted-1, 0.24.8).
ARROW_EXTRA = {'a': 1, 'am': 3}     # the design: two arrows per shot, five with the Mastery
ARROW_SPREAD = 3.0                  # picked: degrees between neighbouring arrows (about 1 m apart at 20 m)
SPEED_WHATS.add('extra_arrows')
_chain_set('good_arrow_through_the_window', 'a', text='Bows deal {good_arrow_through_the_window.a_damage}% more damage and draw {good_arrow_through_the_window.a_draw}% faster, and each '
           'bow shot fires a second arrow beside the first that costs no ammo. Crossbows still fire one bolt.')
_chain_set('good_arrow_through_the_window', 'am', text='Bows draw {good_arrow_through_the_window.am_draw}% faster again, and each bow shot fires five '
           'arrows in all, fanned out a little; only the first costs ammo.')
for _p, _n in ARROW_EXTRA.items():
    CHAIN_PERKS[('good_arrow_through_the_window', _p)][4].append(('extra_arrows', _n, None))
    _name, _text, _effs, _entries, _sc = CHAIN_PERKS[('good_arrow_through_the_window', _p)]
    if _entries:
        SCRIPT_CARRIERS.pop(chain_key('good_arrow_through_the_window', _p), None)
        PERKS[chain_key('good_arrow_through_the_window', _p)] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[chain_key('good_arrow_through_the_window', _p)] = (_name, _text)

# ---- Stage 4 step 5 (0.24.9): Bending the world B Mastery, magic to Magicka --------------------------------
# Rusted-1 (2026-12-08), in place of reflecting spells and the 20% chance to absorb spells: 80% of the damage
# hostile magic does to you comes back as Magicka, and you take 25% less damage from all magic. WhoAreYou.dll
# measures the Health really lost to magic (Docs/Stage4_Step5_Research.md, part 8); the resistance is the
# vanilla Resist Magic actor value on the ability.
MAGIC_TO_MAGICKA_PCT = N('good_bending_the_world.bm_to_magicka')  # the design
MAGIC_RESIST_BM = N('good_bending_the_world.bm_magic_resist')  # the design
SPEED_WHATS.add('magic_to_magicka')
_bm = ('good_bending_the_world', 'bm')
_name, _text, _effs, _entries, _sc = CHAIN_PERKS[_bm]
_effs = [e for e in _effs if e[0] != 'chain_absorb'] + [('resist_magic', MAGIC_RESIST_BM)]
CHAIN_PERKS[_bm] = (_name, 'Alteration spells are {good_bending_the_world.bm_magnitude}% stronger again, and your thorns also hurt anyone who hits '
                    'your allies. You take {good_bending_the_world.bm_magic_resist}% less damage from magic, and {good_bending_the_world.bm_to_magicka}% of the damage magic does to you '
                    'comes back as Magicka.', _effs, _entries, _sc)
CHAIN_LATER.pop(_bm, None)
CHAIN_PERKS[_bm][4].append(('magic_to_magicka', MAGIC_TO_MAGICKA_PCT, None))
_name, _text, _effs, _entries, _sc = CHAIN_PERKS[_bm]
if _entries:
    SCRIPT_CARRIERS.pop(chain_key(*_bm), None)
    PERKS[chain_key(*_bm)] = (_name, _text, _entries)
else:
    SCRIPT_CARRIERS[chain_key(*_bm)] = (_name, _text)

# ---- Stage 4 step 5c (0.24.13): alchemy (Docs/Stage4_Step5_Research.md, parts 2 and 3) ----------------------
# WhoAreYou.dll does both:
# - Ingredients not used up: at an alchemy lab, after each brew, each ingredient used has a chance to come back
#   (The ingredient hunter: 50% from the start; its A Mastery gives every used-up one a second 50% roll).
# - Potions and poisons you make last longer, as each effect lands (the effect hook): the freezing Argonian 10%
#   from the start; its A Mastery 15% more for potions, its B 15% more for poisons. Only ones you made (their
#   forms are made in the game, index FF); bought and found ones keep their time.
# WAY_PlayerAlias reads the abilities by their permanent IDs, so older saves get these too.
INGREDIENT_KEEP_START = N('good_the_ingredient_hunter.keep_chance')  # the design ("a 50% chance to not use an ingredient")
INGREDIENT_KEEP_AM = N('good_the_ingredient_hunter.am_keep_chance')  # picked: the A Mastery's "chance to get half an ingredient back" as a second 50% roll
ALCHEMY_LONGER_START = N('good_the_freezing_argonian.duration')  # the design (the freezing Argonian: "last for 10% longer")
POTION_LONGER_AM = N('good_the_freezing_argonian.am_duration')  # the design (A Mastery)
POISON_LONGER_B = N('good_the_freezing_argonian.b_duration')  # the design (B)
SPEED_WHATS.add('alchemy_dll')
_n, _t, _e = PERKS['good_the_ingredient_hunter']
PERKS['good_the_ingredient_hunter'] = (_n, 'Potions you make are {good_the_ingredient_hunter.potency}% stronger. A plant you harvest, or ingredients '
                                       'you take from a container or body, have a {good_the_ingredient_hunter.double_chance}% chance to give you double, and '
                                       'each ingredient you brew with has a {good_the_ingredient_hunter.keep_chance}% chance not to be used up.', _e)
_n, _t, _e = PERKS['good_the_freezing_argonian']
PERKS['good_the_freezing_argonian'] = (_n, 'Potions and poisons you make are {good_the_freezing_argonian.potency}% stronger and last {good_the_freezing_argonian.duration}% longer.', _e)
for _oid in ('good_the_ingredient_hunter', 'good_the_freezing_argonian'):
    SCRIPTS[_oid].append(('alchemy_dll', 1, None))
for _key, _text in ((('good_the_ingredient_hunter', 'am'), 'Each brew makes five potions, and an ingredient that is '
                     'used up gets a second {good_the_ingredient_hunter.am_keep_chance}% chance to come back ({=100-(100-good_the_ingredient_hunter.keep_chance)*(100-good_the_ingredient_hunter.am_keep_chance)/100}% in all).'),
                    (('good_the_freezing_argonian', 'am'), 'Potions you make are {good_the_freezing_argonian.am_potency}% stronger again and last {good_the_freezing_argonian.am_duration}% '
                     'longer again, and when you drink one, your followers and summons within 10 meters get it too.'),
                    (('good_the_freezing_argonian', 'b'), 'Poisons you make are {good_the_freezing_argonian.b_potency}% stronger and last {good_the_freezing_argonian.b_duration}% longer '
                     'again, and an enemy that dies poisoned by you spreads the poison to enemies within 5 meters.')):
    _name, _old, _effs, _entries, _sc = CHAIN_PERKS[_key]
    CHAIN_PERKS[_key] = (_name, _text, _effs, _entries, _sc)
    CHAIN_PERKS[_key][4].append(('alchemy_dll', 1, None))
    CHAIN_LATER.pop(_key, None)
    _name, _text, _effs, _entries, _sc = CHAIN_PERKS[_key]
    if _entries:
        SCRIPT_CARRIERS.pop(chain_key(*_key), None)
        PERKS[chain_key(*_key)] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[chain_key(*_key)] = (_name, _text)

# ---- Stage 4 step 5d (0.24.14): combat (Docs/Stage4_Step5_Research.md, parts 6, 10 and 13) ----------------------
# WhoAreYou.dll does all three; WAY_PlayerAlias reads the parts by their permanent ability IDs and sends the numbers.
# - The useful lockpick B Mastery: hitting a locked chest with a melee weapon has a 10% chance per hit to open it
#   (the hit event; not locks that need a key).
# - The ice cream prank B / B Mastery: Illusion spells' areas 10% / 25% bigger (Rusted-1: "Bigger area", option (b)).
#   The DLL changes the spell records while you have the part, so NPCs casting the same spells get it too.
# - Kinship with the dead B: when you raise a corpse with a Novice or Apprentice spell, two of the mod's weak
#   skeletons (30 s) rise beside you (0.24.16, Rusted-1; 0.24.14/15 tried raising a second corpse, which never rose).
LOCK_HIT_OPEN_PCT = N('good_the_useful_lockpick.bm_open_chance')  # the design ("10% chance per swing")
ILLUSION_AREA_B = N('good_the_ice_cream_prank.b_area')  # the design (B "10% more")
ILLUSION_AREA_BM = N('good_the_ice_cream_prank.bm_area')  # the design (B Mastery "25% more"); picked: it adds to B's (35% in all), like its cost
RAISED_SKELETONS = 2          # Rusted-1 (0.24.16): "spawn two weak skeletons who will fight for you" (the mod's 30 s skeleton)
SPEED_WHATS.add('combat_dll')
_chain_set('good_the_useful_lockpick', 'bm', 'Lockpick Mastery: Brute Force',
           'Hitting a locked chest with a melee weapon has a {good_the_useful_lockpick.bm_open_chance}% chance per hit to break the lock open (not locks '
           'that need a key).')
_chain_set('good_the_ice_cream_prank', 'b', text='Illusion spells cost {good_the_ice_cream_prank.b_cost}% less, and those that work on an area '
           '(such as Rout, Pacify and Mayhem) cover a {good_the_ice_cream_prank.b_area}% bigger area.')
_chain_set('good_the_ice_cream_prank', 'bm', text='Illusion spells cost {good_the_ice_cream_prank.bm_cost}% less again and cover a {good_the_ice_cream_prank.bm_area}% bigger area '
           'again, and they have a {good_the_ice_cream_prank.bm_paralyze_chance}% chance to paralyze the enemy for 5 seconds.')
_chain_set('good_kinship_with_the_dead', 'b', text=CHAIN_PERKS[('good_kinship_with_the_dead', 'b')][1] + ' When you '
           'raise a corpse with a Novice or Apprentice spell, two weak skeletons rise beside you to fight for 30 '
           'seconds.')
for _key in (('good_the_useful_lockpick', 'bm'), ('good_the_ice_cream_prank', 'b'), ('good_the_ice_cream_prank', 'bm'),
             ('good_kinship_with_the_dead', 'b')):
    CHAIN_PERKS[_key][4].append(('combat_dll', 1, None))
    _name, _text, _effs, _entries, _sc = CHAIN_PERKS[_key]
    if _entries:
        SCRIPT_CARRIERS.pop(chain_key(*_key), None)
        PERKS[chain_key(*_key)] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[chain_key(*_key)] = (_name, _text)

# ---- Stage 4 step 5e (0.24.18): Pockets and pouches (Docs/Stage4_Step5_Research.md, parts 11 and 12) -----------
# WhoAreYou.dll (WAY_PlayerAlias reads the parts by their permanent ability IDs and sends WAY_Native.SetPockets):
# - Item weights, only in the player's pack (a hook on the pack-weight total, in front of Scrambled Bugs' fix):
#   the starting bonus, items of 10 lb or less weigh half; B, items under 10 lb weigh 1 lb; B Mastery, everything
#   half and items under 5 lb nothing. Where rules overlap, the lowest weight wins (picked).
# - Over-encumbered (a hook on the game's check): A / A Mastery, you can run and fast travel; B, fast travel (the
#   check says "not over" while the map is open).
# - Running over your limit is slower: A 30%, A Mastery 15% (picked; the Stamina cost in the design is set aside).
#   A hidden speed effect on A (-30) and A Mastery (+15 back) while WAY_OverLimitGlobal is 1; WAY_ChainAuras sets
#   it every second from the game's own answer (WAY_Native.PlayerReallyOver).
POCKETS_SLOW_A = N('good_pockets_and_pouches.a_run_slow')  # picked (Docs/Stage4_Step5_Research.md, Rusted-1's answers)
POCKETS_SLOW_AM = N('good_pockets_and_pouches.am_run_slow')  # picked
CHAIN_GLOBALS.append('WAY_OverLimitGlobal')
EFFECT_CONDITIONS['over_limit'] = [c('GetGlobalValue', 'WAY_OverLimitGlobal', '>=', 1)]
SPEED_WHATS.add('pockets_dll')
_chain_set('good_pockets_and_pouches', 'a', text='You can carry 50 more. When you are over-encumbered you can still '
           'run ({good_pockets_and_pouches.a_run_slow}% slower than usual) and fast travel.', add_effs=[('chain_speed', -POCKETS_SLOW_A, 'over_limit')])
_chain_set('good_pockets_and_pouches', 'am', text='You can carry 100 more again, and running while over-encumbered is '
           'only {good_pockets_and_pouches.am_run_slow}% slower than usual.', add_effs=[('chain_speed', POCKETS_SLOW_A - POCKETS_SLOW_AM, 'over_limit')])
_chain_set('good_pockets_and_pouches', 'b', 'Pockets: Featherweight', 'In your pack, items under 10 pounds weigh only '
           '1 pound, and you can fast travel while over-encumbered.')
_chain_set('good_pockets_and_pouches', 'bm', 'Pockets Mastery: Weightless', 'In your pack, everything weighs half as '
           'much and items under 5 pounds weigh nothing.')
for _p in ('a', 'am', 'b', 'bm'):
    _key = ('good_pockets_and_pouches', _p)
    CHAIN_PERKS[_key][4].append(('pockets_dll', 1, None))
    _name, _text, _effs, _entries, _sc = CHAIN_PERKS[_key]
    if _entries:
        SCRIPT_CARRIERS.pop(chain_key(*_key), None)
        PERKS[chain_key(*_key)] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[chain_key(*_key)] = (_name, _text)
SCRIPTS['good_pockets_and_pouches'].append(('pockets_dll', 1, None))
SCRIPT_CARRIERS['good_pockets_and_pouches'] = ('Pockets and Pouches', 'In your pack, items of 10 pounds or less weigh '
    'half as much.')   # 1.0.1: this part had no Active Effects text

# ---- Stage 4 step 5b (0.25.0): Born to smith (Docs/Stage4_Step5_Research.md, part 4) ----------------------------
# WhoAreYou.dll (WAY_PlayerAlias reads the parts by their permanent ability IDs and sends WAY_Native.SetSmithing):
# - Materials: recipes at a forge, the Skyforge, an armor workbench or a grindstone (any bench with those
#   keywords) need half (the starting bonus) or a quarter (A Mastery) of their materials, rounded up.
# - Refunds (materials: misc items and ingredients): improving has a 25% chance to give all its materials back
#   (the starting bonus; A Mastery: always); making at a forge, each kind of material has a 25% chance (A).
# - Made gear: weapons and armor made at a forge come out Epic (B) or Legendary (B Mastery) (WAY_PlayerAlias).
# Perks: worn armor weighs half (A) and a third (A Mastery), the vanilla Conditioning entry point; improvements
# are 10% (B) and 30% (B Mastery) stronger, the tempering entry point the vanilla smithing perks use.
SMITH_REFUND_IMPROVE = N('good_born_to_smith.refund_chance')  # picked: the chance all of an improvement's materials come back (starting bonus)
SMITH_REFUND_MAKE = N('good_born_to_smith.a_refund_chance')  # picked: the chance per kind of material when making at a forge (A)
SPEED_WHATS.add('smith_dll')
SCRIPT_CARRIERS['good_born_to_smith'] = ('Born to Smith', 'Making and improving weapons and armor costs half the '
    'materials (rounded up), and improving has a {good_born_to_smith.refund_chance}% chance to give all its materials back. Weapons and armor you '
    "make count toward this moment's goals.")
SCRIPTS['good_born_to_smith'].append(('smith_dll', 1, None))
_chain_set('good_born_to_smith', 'a', 'Smithing: Lighter Plates', 'Armor you wear weighs half as much. When you '
           'make something at a forge, each kind of material it uses has a {good_born_to_smith.a_refund_chance}% chance to come back.',
           add_entries=[E('armor_weight', 0.5)])
_chain_set('good_born_to_smith', 'am', 'Smithing Mastery: Featherforged', 'Armor you wear weighs a third of its '
           'usual weight. Making and improving cost only a quarter of the materials (rounded up), and improving '
           'gives all its materials back.', add_entries=[E('armor_weight', round(1 / 1.5, 4))])
_chain_set('good_born_to_smith', 'b', "Smithing: Master's Edge", 'Weapons and armor you make at a forge come out '
           'Epic, and your improvements are {good_born_to_smith.b_improve}% stronger.', add_entries=[E('smithing', up(N('good_born_to_smith.b_improve')))])
_chain_set('good_born_to_smith', 'bm', 'Smithing Mastery: Legendary Hands', 'Weapons and armor you make at a forge '
           'come out Legendary, and your improvements are {good_born_to_smith.bm_improve}% stronger.',
           add_entries=[E('smithing', round((100 + N('good_born_to_smith.bm_improve')) / (100 + N('good_born_to_smith.b_improve')), 4))])
for _p in ('a', 'am', 'b', 'bm'):
    _key = ('good_born_to_smith', _p)
    CHAIN_PERKS[_key][4].append(('smith_dll', 1, None))
    _name, _text, _effs, _entries, _sc = CHAIN_PERKS[_key]
    if _entries:
        SCRIPT_CARRIERS.pop(chain_key(*_key), None)
        PERKS[chain_key(*_key)] = (_name, _text, _entries)
    else:
        SCRIPT_CARRIERS[chain_key(*_key)] = (_name, _text)

# ==========================================================================================
# STAGE 5 build 5a (0.26.0): the Conquered perks' "later" parts, fleeing and burning
# (Docs/Stage5_Conquered_Later_Spec.md). WAY_PlayerAlias hears the player's hits and kills (WAY_WatchEffect):
# - Bandits: a bandit kill, 15%: the nearest other bandit fighting you within 20 m flees for 15 s.
# - The Forsworn: each hit, 10%: the Forsworn you hit flees for 15 s.
# - Vampires: every hit gives Burning Sun (5 a second for 10 s; a new hit restarts it). A vampire kill, 10%: a
#   flash of light, 150 sun damage and Burning Sun to hostile undead within 5 m of the body.
# - Spiders: a 1.5 m cloak (texts above); a hostile small frostbite spider it reaches dies at once, your kill.
# Fleeing is vanilla Fear's effect (InfluenceConfDownFFAimed) for any level. Burning Sun copies the fire damage
# effect for its look, without fire's keywords or Fire Resistance, so it's "sun" damage nothing resists.
# ==========================================================================================
CONQ_BANDIT_FLEE = N('bad_the_bandit_raid.conq_flee_chance')  # % per bandit kill (design)
CONQ_FORSWORN_FLEE = N('bad_the_forsworn_ambush.conq_flee_chance')  # % per hit (design; per hit: Rusted-1, 2026-12-09)
CONQ_FLEE_SECONDS = 15        # design (bandits); the Forsworn too
CONQ_FLEE_METERS = 20         # picked: how near the bandit that flees must be
CONQ_SUN_DPS, CONQ_SUN_SECONDS = 5, 10          # design
CONQ_VAMP_BLAST_CHANCE, CONQ_VAMP_BLAST = N('bad_the_vampire_in_the_nursery.conq_explode_chance'), 150   # design
CONQ_VAMP_BLAST_METERS = 5    # picked
CONQ_STOMP_FEET = 5           # picked: 1.5 m (the spider's middle to yours)
CHAIN_HIT_EFFECTS.update({
    'WAY_FxConqFlee': ('InfluenceConfDownFFAimed', 'Fleeing', {}),
    'WAY_FxConqBurningSun': ('FireDamageFFAimed', 'Burning Sun', {'drop': ('KSIZ', 'KWDA'), 'resist': -1}),
})
AURA_SPELLS.update({
    'WAY_SpConqFlee': (None, 'Fleeing', 3, [('WAY_FxConqFlee', 1000, CONQ_FLEE_SECONDS)]),
    'WAY_SpConqBurningSun': (None, 'Burning Sun', 3, [('WAY_FxConqBurningSun', CONQ_SUN_DPS, CONQ_SUN_SECONDS)]),
    'WAY_SpConqSunBlast': (None, 'Sun Blast', 3, [('WAY_FxConqBurningSun', CONQ_VAMP_BLAST, 0)]),
})
AURA_EFFECTS['WAY_FxAuraStompCheck'] = (1, -1, (), [c('GetIsRace', 'FrostbiteSpiderRace')] + HOSTILE, 'stomp')
AURAS['aura_stomp'] = ('WAY_FxCloakStomp', 'WAY_SpAuraStomp', [('WAY_FxAuraStompCheck', 0)])
assert CONQUERED['spiders'][1] == [('aura_stomp', CONQ_STOMP_FEET)]

# ==========================================================================================
# STAGE 5 build 5b (0.27.0): kills that make allies (Docs/Stage5_Conquered_Later_Spec.md). WAY_WatchEffect
# tells WAY_PlayerAlias who killed an enemy near the player; when it's one of the player's summons or raised dead
# (WAY_Native.IsPlayerSummon):
# - Daedra: a weak Dremora warrior (a copy of vanilla's level 12 Dremora, the mod's summon faction) appears where
#   the enemy fell. It's placed, not summoned, so it never counts toward your summon limit, and its own kills
#   don't count (it isn't your summon). It stays until it dies, but leaves after 2 minutes out of combat.
# - The Undead: if the killer is undead (a summon, a raised dead or a risen victim), a living enemy rises for 30 s
#   (vanilla Dread Zombie's raise, cast by the player). Not dragons, daedra, Dwemer machines, ghosts or undead.
# ==========================================================================================
CONQ_DREMORA_MAX = 3          # Rusted-1, 2026-12-09
CONQ_DREMORA_IDLE = 120       # seconds out of combat before it leaves (Rusted-1, 2026-12-09)
CONQ_DREMORA_TEMPLATE = 'EncDremoraMelee02'   # picked: vanilla's level 12 Dremora ("weak", about level 10)
CONQ_RISE_SECONDS = 30        # design
CONQ_RISE_MAX = 4             # picked (agreed 2026-12-09)
CONQ_NPCS = {'WAY_ConqDremora': (CONQ_DREMORA_TEMPLATE, 'Dremora Warrior')}
AURA_SPELLS['WAY_SpConqRise'] = (None, 'Rise', 3, [('ReanimateFFTargetActor75', 1000, CONQ_RISE_SECONDS),
                                                   ('ReanimateSecondayTargetActor', 0, CONQ_RISE_SECONDS)])

# ==========================================================================================
# STAGE 5 build 5c (0.28.0): friendly animals (Docs/Stage5_Conquered_Later_Spec.md)
# - Taming: when the watcher cloak reaches a wild wolf, bear, werewolf or werebear (not unique, essential, a
#   summon or a follower) and its fear is conquered, WAY_PlayerAlias.Tame puts it in WAY_TamedFaction (allied to
#   the player; its rank keeps the old Aggression, Confidence and Assistance), sets Aggression 0 (it never starts
#   a fight) and Assistance 2 (it helps allies). It stays where it is. A Reset tames them back as they're met.
# - Beside you: WAY_ChainAuras' timer sets WAY_WolvesBesideGlobal (and bears, werewolves) while you fight and a
#   friendly one of that kind fights within 20 m (the perks above read them).
# - The bears' gift: when a tamed bear is met while you aren't fighting, 15%, at most once a game day: it walks
#   up to you, and you get honey (vanilla FoodHoney) and 10 Bear Claws.
# - Call Pack (a lesser power, given with Conquered werewolves): only from 8 pm to 6 am, once a day (its own
#   timer); six werewolves at your level fight for you for 60 s (placed like the mod's other summons: no limit).
# ==========================================================================================
CONQ_BESIDE_METERS = 20       # picked (agreed 2026-12-09)
CONQ_BEAR_GIFT = 15           # % (design); at most once a day (Rusted-1, 2026-12-09)
CONQ_BEAR_CLAWS = 10          # design
CONQ_PACK_COUNT, CONQ_PACK_SECONDS = 6, 60     # design
CONQ_PACK_NIGHT = (20, 6)     # picked (agreed): 8 pm to 6 am
CONQ_PACK_TEMPLATE = 'EncWerewolf01'           # picked: at the player's level ("high level")
CHAIN_GLOBALS += ['WAY_WolvesBesideGlobal', 'WAY_BearsBesideGlobal', 'WAY_WerewolvesBesideGlobal']
EFFECT_CONDITIONS['wolves_beside'] = [c('GetGlobalValue', 'WAY_WolvesBesideGlobal')]
CONQ_PACK = {'WAY_PackWerewolf': (CONQ_PACK_TEMPLATE, 'Werewolf')}
CALL_PACK_TEXT = ('Six werewolves fight for you for 60 seconds. Only at night (8 pm to 6 am), once a day.')
ARMY_POWERS['callPack'] = (15, 'lesser', 'Call Pack', 'WAY_PowerCallPack', None, 0, 'NN01PerkEffect', CALL_PACK_TEXT)
ALL_POWERS = sorted(list(GOOD_POWERS.values()) + list(CHAIN_POWERS.values()) + list(ARMY_POWERS.values()))
assert [v[0] for v in ALL_POWERS] == list(range(3, 3 + len(ALL_POWERS)))

# ==========================================================================================
# STAGE 5 build 5d (0.29.0): frostbite venom (Docs/Stage5_Conquered_Later_Spec.md)
# - The bottles: vanilla's own Frostbite Venom poison (Skyrim.esm FrostbiteVenom, ALCH 0x0E41B8), the one a
#   frostbite spider already drops (one; two from a giant). With spiders conquered, a dead frostbite spider ends up
#   with 1 to 5 of them (WAY_PlayerAlias.SpiderVenom tops its own up to a 1-5 roll; it never takes any away).
# - Three times as strong: WhoAreYou.dll multiplies the magnitude of Frostbite Venom the player puts on a target
#   (the AdjustActiveEffect hook that already makes your poisons last longer; WAY_Native.SetVenomBoost).
# ==========================================================================================
CONQ_VENOM_MAX = 5            # design ("up to five bottles")
CONQ_VENOM_MULT = 3           # design ("three times more powerful")
CONQ_VENOM_ITEM = 0x0E41B8    # Skyrim.esm FrostbiteVenom (ALCH, poison)

# ==========================================================================================
# STAGE 5 build 5e (0.30.0): the Falmer lose track of you (Docs/Stage5_Conquered_Later_Spec.md)
# For 5 s after you hit a Falmer (weapon, spell or scroll; each hit starts the 5 s again) WAY_ChainAuras holds
# WAY_FalmerHiddenGlobal at 1, and Conquered: The Falmer adds 1000 to your sneak against Falmer at any distance
# while you sneak (the same entry point as its 1.5 m part, which only adds 100 farther than 1.5 m).
# ==========================================================================================
CONQ_FALMER_SECONDS = 5       # picked (agreed 2026-12-09)
CONQ_FALMER_HIDE = 1000       # picked: far above any sneak skill, so even right beside you they can't tell
CHAIN_GLOBALS.append('WAY_FalmerHiddenGlobal')

# ==========================================================================================
# STAGE 6 build 6a (0.31.0): Namira's pact (Docs/Stage6_Daedric_Pacts_Spec.md; Rusted-1: "Just people")
# A perk with a Feed button on dead people, built like vanilla's DA11Cannibalism (the Ring of Namira): the same
# conditions (a dead person - ActorTypeNPC - not eaten yet; you, the player), and a fragment script
# (WAY_PRKF_NamiraFeed) that plays the game's own feeding (Actor.StartCannibal) and casts Namira's Feast.
# ==========================================================================================
NAMIRA_FEAST = (10, 30)       # design: +10 Health, Stamina and Magicka for 30 s
NAMIRA_BUTTON = 'Feed'        # vanilla's own button text
NAMIRA_FRAGMENT = 'WAY_PRKF_NamiraFeed'
AURA_SPELLS['WAY_SpNamiraFeast'] = (None, "Namira's Feast", 0,
    [(m, NAMIRA_FEAST[0], NAMIRA_FEAST[1]) for m in ('AlchFortifyHealth', 'AlchFortifyStamina', 'AlchFortifyMagicka')])
PERKS['daedric_namira'] = ("Namira's Hunger",
    'You can feed on dead people, like the Ring of Namira: each body once, for 10 more Health, Stamina and '
    'Magicka for 30 seconds.',
    [E('activate', NAMIRA_BUTTON, func='activate', t0=[c('GetIsID', 'Player'), c('GetGlobalValue', 'WAY_NamiraKeyGlobal', value=0)],
       t1=[c('HasBeenEaten', value=0), c('HasKeyword', 'ActorTypeNPC'), c('GetDead')])])
B['daedric_namira'] = ("Namira's Pact", [], 'all')

# ==========================================================================================
# STAGE 6 builds 6b and 6c (0.32.0): Vaermina's and Sheogorath's pacts (Docs/Stage6_Daedric_Pacts_Spec.md,
# Rusted-1's answers 2026-12-09). Both are passives (WAY_PlayerAlias.StartOn), so the creator, a Reset and the
# Testing page turn them on and off alike.
# - Vaermina: you kill an enemy (hostile to you before the fight: a bandit, not a townsperson you murder) who was
#   asleep (WAY_WatchEffect sees them asleep and they never started fighting, or the game still says asleep as
#   they die): a generic ghost (WAY_VaerminaGhost, at your level) rises and fights for you. At most 5; one
#   leaves after 30 s without a fight.
# - Sheogorath: about every 1 to 3 days, when nothing could break, you're moved into a random town house
#   (SKSE/Plugins/WhoAreYou/sheogorath_houses.json, from Tools/sheogorath_houses.py) and 5 s later back. About
#   once a day you burst into flames or frost: 5 damage a second for 20 s, to you only, and it can kill you.
# ==========================================================================================
VAERMINA_MAX, VAERMINA_IDLE = 5, 30                       # Rusted-1: 5 at a time, 30 s without a fight
VAERMINA_NPCS = {'WAY_VaerminaGhost': ('EncBandit01Melee1HNordM', 'Nightmare Ghost')}   # picked: a generic warrior
SHEO_TELEPORT_DAYS = (1.0, 3.0)                           # agreed
SHEO_AWAY = 5                                             # design
SHEO_BURST_DAYS = (0.5, 1.5)                              # agreed: "about once a day"
SHEO_BURST = (5, 20)                                      # design: 5 a second for 20 s
SCRIPTS['daedric_vaermina'] = [('vaermina', 1, None)]
SCRIPTS['daedric_sheogorath'] = [('sheogorath', 1, None)]
SCRIPT_CARRIERS['daedric_vaermina'] = ("Vaermina's Nightmares",
    'When you kill an enemy in their sleep, a ghost rises from them and fights for you. At most 5 at a time; '
    'one fades after 30 seconds without a fight.')
SCRIPT_CARRIERS['daedric_sheogorath'] = ("Sheogorath's Whims",
    "Every few days, Sheogorath moves you into a random person's house for 5 seconds, then back. About once a "
    'day you burst into flames or frost, taking 5 damage a second for 20 seconds.')
B['daedric_vaermina'] = ("Vaermina's Pact", [], 'all')
B['daedric_sheogorath'] = ("Sheogorath's Pact", [], 'all')
CHAIN_HIT_EFFECTS.update({
    # lingering damage (per second, for the duration) on you; no resistance, so it's always 5 a second
    'WAY_FxSheoFlames': ('AlchDamageHealthDuration', "Sheogorath's Flames", {'delivery': 0, 'resist': -1, 'drop': ('KSIZ', 'KWDA')}),
    'WAY_FxSheoFrost': ('AlchDamageHealthDuration', "Sheogorath's Frost", {'delivery': 0, 'resist': -1, 'drop': ('KSIZ', 'KWDA')}),
})
AURA_SPELLS.update({
    'WAY_SpSheoFlames': (None, "Sheogorath's Flames", 0, [('WAY_FxSheoFlames', SHEO_BURST[0], SHEO_BURST[1])]),
    'WAY_SpSheoFrost': (None, "Sheogorath's Frost", 0, [('WAY_FxSheoFrost', SHEO_BURST[0], SHEO_BURST[1])]),
})

# 0.33.0 (Rusted-1: "an option to use a different button bind for the feeding"): the Good moments page's setting
# "Namira: feed with" - the Activate button (the perk's Feed choice, as before) or a key of your own (default G).
# With the key, WAY_NamiraKeyGlobal is 1, the Feed choice leaves the Activate button, and the key feeds on the
# dead person under the crosshair (WAY_PlayerAlias.OnKeyDown).
CHAIN_GLOBALS.append('WAY_NamiraKeyGlobal')
NAMIRA_DEFAULT_KEY = 34       # picked: G (DirectX scan code), unbound in vanilla Skyrim

# ---- Stage 7 (0.34.0): the family tree's unique modifiers (Rusted-1's answers, 2026-12-09) -----------------------------
# Worked out by WAY_Creator.WorkOutFamily from the 8 tree picks (and your own race) and added to the race totals.
# Pure Blood: all 8 one race (only Pure Blood). Intertwined: the male line all one race, the female line all another
# (+2 to both; not Favored or 50-50). Favored: one line all one race. 50-50: 4 and 4 of two races, mixed between
# the lines. Outlier: 7 one race, one parent another (+1 to that parent's race). Genetic Soup: all 8 different
# (+1 to each). How?: your race is neither parent's (+1 from each parent, so +2 if both are one race).
FAMILY_MODS = {k: N('family_tree.' + k) for k in ('pure_blood', 'favored', 'fifty_fifty', 'intertwined', 'outlier',
                                                  'genetic_soup', 'how')}

# ---- Stage 8 (0.36.0): the Thalmor fear (Rusted-1's answers, 2026-12-09) -------------------------------------------------
# Conquered: each Thalmor kill gives a filled black soul gem (SoulGemBlackFilled) and Conjuration experience as if
# you had cast Soul Trap: its cost in Skyrim.esm (107) as skill use (Game.AdvanceSkill).
THALMOR_SOUL_GEM = 'SoulGemBlackFilled'
THALMOR_CONJ_XP = 107

# ==========================================================================================
# STAGE 9 (0.37.0): recognizing DLC and other mods' content (Docs/Stage9_Compatibility_Spec.md). build_plugins
# writes this as SKSE/Plugins/WhoAreYou/Compat/WhoAreYou_Base.json; WhoAreYou.dll reads it (and any other file a
# patch or a player puts in that folder) at every game start and gives each kind's keyword (KIND_KEYWORD) to:
#   - the forms named here: editor ids from Skyrim.esm, or (plugin, ID) for the DLC;
#   - races its rule recognizes: the skeleton is under one of the folders AND the editor id or name holds one of
#     the words, without the "skip" keywords, with all the "need" keywords (tried on Rusted-1's 2,193 plugins:
#     Docs/Stage9_Compatibility_Spec.md lists what they found);
#   - summons by the summoned creature's race (raising the dead is undead), banishing and aimed light by archetype;
#   - poison and breath: the effects of the spells their carriers have (only effects no other spell shares).
# ==========================================================================================
_NOT_UNDEAD_OR_DAEDRA = ['ActorTypeUndead', 'ActorTypeDaedra']
_WOLF_SKELETON = 'actors/canine/character assets wolf/'
COMPAT = {
    'spider': {'forms': SPIDER_RACES, 'skeletons': ['actors/frostbitespider/'], 'words': ['spider'],
               'skip': _NOT_UNDEAD_OR_DAEDRA},
    'wolf': {'forms': ['WolfRace'], 'skeletons': [_WOLF_SKELETON], 'words': ['wolf'], 'skip': _NOT_UNDEAD_OR_DAEDRA},
    'bear': {'forms': BEAR_RACES, 'skeletons': ['actors/bear/'], 'words': ['bear'], 'skip': _NOT_UNDEAD_OR_DAEDRA},
    'falmer': {'forms': ['FalmerRace', ('Dawnguard.esm', 0x01AACC)],            # FalmerFrozenVampRace
               'skeletons': ['actors/falmer/'], 'words': ['falmer'], 'skip': ['ActorTypeDaedra']},
    'werewolf': {'forms': ['WerewolfBeastRace', ('Dragonborn.esm', 0x01E17B)],  # DLC2WerebearBeastRace
                 'skeletons': ['actors/werewolfbeast/'], 'words': ['werewolf', 'werebear'], 'skip': ['ActorTypeDaedra']},
    'frost_atronach': {'forms': ['AtronachFrostRace'], 'skeletons': ['actors/atronachfrost/'],
                       'words': ['frost atronach', 'atronachfrost', 'frostatronach'], 'skip': ['ActorTypeUndead']},
    'small_animal': {'forms': SMALL_ANIMAL_RACES,
                     'skeletons': [_WOLF_SKELETON, 'actors/skeever/', 'actors/mudcrab/', 'actors/ambient/hare/',
                                   'actors/ambient/chicken/', 'actors/goat/', 'actors/canine/character assets dog/'],
                     'words': ['fox', 'skeever', 'rabbit', 'hare', 'mudcrab', 'chicken', 'dog', 'husky', 'goat'],
                     'skip': _NOT_UNDEAD_OR_DAEDRA},
    'fleeing_animal': {'forms': FOXY_ANIMALS,
                       'skeletons': [_WOLF_SKELETON, 'actors/ambient/hare/', 'actors/ambient/chicken/', 'actors/goat/'],
                       'words': ['fox', 'rabbit', 'hare', 'chicken', 'goat'], 'skip': _NOT_UNDEAD_OR_DAEDRA},
    'summon_daedra': {'race_keywords': ['ActorTypeDaedra'],
                      'fallback': DAEDRA_SUMMON_KEYWORDS},   # only when the summoned creature's race can't be found
    'summon_undead': {'race_keywords': ['ActorTypeUndead'], 'fallback': ['MagicSummonUndead']},
    'falmer_poison': {'forms': FALMER_POISON_SPELLS, 'carriers': ['kind:falmer'], 'resists': ['PoisonResist']},
    'spider_venom': {'forms': SPIDER_VENOM_SPELLS, 'carriers': ['kind:spider'], 'resists': ['PoisonResist']},
    'dragon_breath': {'forms': DRAGON_BREATH_SPELLS, 'carriers': ['ActorTypeDragon'],
                      'resists': ['FireResist', 'FrostResist']},
    'banish': {'forms': BANISH_EFFECTS},
    'thrown_light': {'forms': ['Magelight']},
}
# People: the race kind's first form is the vanilla race the others count as (WAY_Native.PeopleRace).
# The words are the vanilla editor ids (DLC1NordRace, NordRaceAstrid, TKAANordRace ...), and for the beast races
# the name too (Khajiit variety mods). Any other custom race counts as nobody unless a file names it (Rusted-1).
for _r, _forms in RACE_FORMS.items():
    _words = [_forms[0]] + ({'khajiit': ['Khajiit'], 'argonian': ['Argonian']}.get(_r, []))
    COMPAT[_r] = {'forms': _forms, 'words': _words, 'need': ['ActorTypeNPC']}
assert set(COMPAT) == set(KIND_KEYWORD), set(COMPAT) ^ set(KIND_KEYWORD)
# Kinds the scripts use for vanilla races (WAY_PlayerAlias.Matches: the fear kills, One with the snow's summons).
KIND_RACES = [(r, 'spider') for r in SPIDER_RACES] + [('WolfRace', 'wolf')] + [(r, 'bear') for r in BEAR_RACES] + \
             [('FalmerRace', 'falmer'), ('WerewolfBeastRace', 'werewolf'), ('AtronachFrostRace', 'frost_atronach')]

# ---- Balance (0.38.0): the Good chains' texts were written with {key} placeholders where they are set (their
# numbers come from Tools/balance.json through N); fill every one that is left, in every table above.
from balance import fill as _fill
for _n, _v in list(globals().items()):
    if not _n.startswith('_') and isinstance(_v, (dict, list, tuple, str)):
        globals()[_n] = _fill(_v)
