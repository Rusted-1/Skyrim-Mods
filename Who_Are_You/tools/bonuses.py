"""Who Are You? - Stage 2 bonus table: the ONE place that says which choice gives which bonus.

build_plugins.py turns it into magic effects + abilities inside WhoAreYou.esp.
build_options.py links each option in options.json to its ability and marks how much of the
option's design is built ('status': all / part / none -> shown honestly in the MCM).

Numbers follow Docs/Stage2_Bonus_Spec.md:
  - percentages are percent, Health/Stamina/Magicka numbers are points (decision 8)
  - a race's 2% counts ONCE, plus the generation bonus of every family-tree pick of that race
    (ancestors +1, great-grandparents +2, grandparents +3, parents +4)  (decision 1 = option a)
"""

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
    # use <mag>. Only Dragon Priest (5%) uses it; change this text if another option ever does.
    'shout_recovery':  ('WAY_FxShoutRecovery', 'EnchFortifyShoutTimerConstantSelf', None, 'Shout Recovery',
                        'Shouts recharge 5% faster.'),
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
ALWAYS_HIDDEN = {'carry_nudge'}
# Conditions an ability effect can carry (third item of an effect).
EFFECT_CONDITIONS = {'sneaking': 'IsSneaking'}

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
     'IsSneaking': 286, 'HasKeyword': 560, 'GetEquippedItemType': 597, 'IsAdvanceSkill': 681,
     'SpellHasKeyword': 693, 'SpellHasCastingPerk': 713}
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
      'armor_rating': (85, 2)}          # tab 1 armor
FUNC = {'set': 1, 'add': 2, 'mul': 3, 'spell': 10}

def c(func, p1=0, op='==', value=1.0, OR=False):
    """One condition. p1 may be an editor id from Skyrim.esm (resolved by build_plugins)."""
    return (F[func], p1, op, float(value), OR)

def any_of(func, items):
    """Either of these. Skyrim reads OR as "or the NEXT condition", so the last one is AND: that
    way a following condition still applies to the whole group (vanilla does the same)."""
    items = list(items)
    return [c(func, x, OR=(n < len(items) - 1)) for n, x in enumerate(items)]

def E(ep, value, func='mul', t0=(), t1=(), t2=()):
    """One perk entry. value: the multiplier for 'mul' (1.05 = +5%), points for 'add', a spell
    editor id for 'spell'."""
    return {'ep': ep, 'func': func, 'value': value, 'tabs': [list(t0), list(t1), list(t2)]}

def up(pct):   return round(1 + pct / 100.0, 4)
def down(pct): return round(1 - pct / 100.0, 4)

KW = lambda *names: any_of('HasKeyword', names)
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
DRAGON_BREATH = any_of('GetIsID', ['VoiceDragonFire%02d' % i for i in range(1, 6)] +
                       ['VoiceDragonFrost%02d' % i for i in range(1, 6)] +
                       ['VoiceDragonFireBall%02d' % i for i in range(1, 6)] +
                       ['VoiceDragonFrostBall%02d' % i for i in range(1, 6)] +
                       ['L_VoiceDragonFire01', 'L_VoiceDragonFrost01', 'L_VoiceDragonFireBall01',
                        'L_VoiceDragonFrostBall01'])
SPEECH, = (17,)
MALE, FEMALE = 0, 1

def damage_to(pct, target):
    """+pct% weapon, unarmed and damage-spell damage against targets matching `target`."""
    return [E('attack_damage', up(pct), t2=target),
            E('spell_magnitude', up(pct), t1=DAMAGE_SPELL, t2=target)]

def damage_from(pct, attacker):
    """pct% less weapon damage from attackers matching `attacker` (Skyrim can't tell who cast a spell)."""
    return [E('incoming_damage', down(pct), t1=attacker)]

def prices(pct, merchant=()):
    return [E('buy_price', down(pct), t1=merchant), E('sell_price', up(pct), t1=merchant)]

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
    'creature_dragon': ('Dragonfire', 'Fire spells you cast are 5% stronger.',
        [E('spell_magnitude', up(5), t1=any_of('SpellHasKeyword', ['MagicDamageFire']))]),
    'creature_frost_dragon': ('Dragonfrost', 'Frost spells you cast are 5% stronger.',
        [E('spell_magnitude', up(5), t1=any_of('SpellHasKeyword', ['MagicDamageFrost']))]),
    'creature_dragon_priest': ('Voice of the Priests', 'Your shouts are 5% stronger.',
        [E('spell_magnitude', up(5), t1=any_of('SpellHasKeyword', ['MagicShout']))]),
    'creature_daedroth': ('Daedroth Fists', 'Unarmed attacks deal 5% more damage.',
        [E('attack_damage', up(5), t0=UNARMED)]),
    'creature_xivilai': ('Xivilai Fury', 'Melee weapons deal 5% more damage.',
        [E('attack_damage', up(5), t1=MELEE)]),
    'creature_winged_twilight': ('Twilight Wings', 'Bows deal 5% more damage, and you take 5% less fall damage.',
        [E('attack_damage', up(5), t1=BOW), E('fall_damage', down(5))]),
    'creature_golden_saint_aureal': ('Aureal Presence',
        'Intimidation is 5% easier, and you deal 5% more damage to the opposite sex.',
        [E('intimidation', up(5))] + damage_to_sex(5, same=False)),
    'creature_dark_seducer_mazken': ('Mazken Charm', 'Persuasion is 5% easier, and you deal 5% more damage to the same sex.',
        damage_to_sex(5, same=True)),
    'creature_werewolf': ('Werewolf Claws', 'Unarmed attacks deal 5% more damage.',
        [E('attack_damage', up(5), t0=UNARMED)]),
    'creature_vampire_lord': ('Vampiric Strikes',
        'Your melee hits drain 2 health, stamina and magicka from the target to you.',
        [E('hit_spell', 'WAY_SpVampireLordDrain', func='spell', t1=MELEE),
         E('hit_spell', 'WAY_SpVampireLordDrain', func='spell', t0=UNARMED)]),
    'creature_werebear': ('Werebear Hide', 'You take 5% less damage from weapons and damaging spells.',
        [E('incoming_damage', down(5)), E('incoming_spell', down(5), t1=DAMAGE_EFFECT)]),
    'creature_giant': ('Giant Strength', 'Power attacks deal 5% more damage.',
        [E('power_attack_damage', up(5))]),
    'creature_troll': ('Troll Strength', 'Melee attacks, armed or unarmed, deal 5% more damage.',
        [E('attack_damage', up(5), t1=MELEE), E('attack_damage', up(5), t0=UNARMED)]),
    'divine_akatosh': ("Akatosh's Ward", 'You take 5% less damage from dragons, including their breath.',
        damage_from(5, KW('ActorTypeDragon')) + [E('incoming_spell', down(5), t1=DRAGON_BREATH)]),
    'divine_dibella': ("Dibella's Voice", 'Speech improves 5% faster, and persuasion is 5% easier.',
        [E('skill_use', up(5), t0=[c('IsAdvanceSkill', SPEECH)])]),
    'divine_mara': ("Mara's Mercy",
        'Restoration spells are 5% stronger and cost 5% less, and persuading the opposite sex is 5% easier.',
        [E('spell_magnitude', up(5), t1=SCHOOL('Restoration')), E('spell_cost', down(5), t1=SCHOOL('Restoration'))]),
    'divine_stendarr': ("Stendarr's Shield", 'You block 5% more damage and deal 5% more damage to daedra.',
        [E('block', up(5))] + damage_to(5, KW('ActorTypeDaedra'))),
    'divine_talos': ("Talos' Voice", 'Your shouts are 5% stronger, and each shout has a 10% chance to call a Nord '
        'ghost warrior in Ancient Nord armor to fight beside you for 30 seconds.',
        [E('spell_magnitude', up(5), t1=any_of('SpellHasKeyword', ['MagicShout']))]),
    'divine_zenithar': ("Zenithar's Trade", 'You buy 5% cheaper and sell 5% higher.', prices(5)),
    'daedric_azura': ("Azura's Twilight", 'You deal 10% more damage from 5 to 7 am and 6 to 8 pm, and killing '
        'an animal recharges your equipped enchanted weapons by 5%.',
        [e for t in TWILIGHT for e in (E('attack_damage', up(10), t0=t),
                                       E('spell_magnitude', up(10), t0=t, t1=DAMAGE_SPELL))]),
    'daedric_boethiah': ("Boethiah's Command", 'Persuasion and intimidation are 5% easier, and every person you '
        'kill trains the weapon or magic skill you killed them with.', [E('intimidation', up(5))]),
    'daedric_clavicus_vile': ("Clavicus Vile's Bargain", 'Speech improves 5% faster, and you buy 5% cheaper.',
        [E('skill_use', up(5), t0=[c('IsAdvanceSkill', SPEECH)]), E('buy_price', down(5))]),
    'daedric_hermaeus_mora': ("Hermaeus Mora's Lore", 'All skills improve 5% faster.', [E('skill_use', up(5))]),
    'daedric_hircine': ("Hircine's Hunt", 'You deal 5% more damage to animals and take 5% less from them.',
        damage_to(5, KW('ActorTypeAnimal')) + damage_from(5, KW('ActorTypeAnimal'))),
    # Bounty targets: the creator puts the target of any running Jarl bounty quest (BQ01-BQ04, alias
    # "Bounty") into WAY_BountyTargetFaction, since a perk can't look into another quest's aliases.
    'daedric_jyggalag': ("Jyggalag's Order", 'You deal 5% more damage to bandits, the Forsworn and bounty targets.',
        damage_to(5, any_of('GetInFaction', ['BanditFaction', 'ForswornFaction', 'WAY_BountyTargetFaction']))),
    'daedric_malacath': ("Malacath's Might", 'Power attacks deal 5% more damage and cost 5% less stamina.',
        [E('power_attack_damage', up(5)), E('power_attack_stamina', down(5))]),
    'daedric_mehrunes_dagon': ("Dagon's Ruin",
        'Destruction spells are 5% stronger, and two-handed power attacks deal 5% more damage.',
        [E('spell_magnitude', up(5), t1=SCHOOL('Destruction')), E('power_attack_damage', up(5), t1=TWO_HANDED)]),
    'daedric_mephala': ("Mephala's Venom", 'Poisons you make are 5% stronger, and poisons last 5% longer.',
        [E('alchemy', up(5), t0=[(501, 'MagicAlchHarmful', '==', 1.0, False), (500, 0, '==', 1.0, False)]),
         E('spell_duration', up(5), t1=any_of('SpellHasKeyword', ['MagicAlchHarmful']))]),
    'daedric_meridia': ("Meridia's Light", 'You deal 5% more damage to the undead and take 5% less from them.',
        damage_to(5, KW('ActorTypeUndead')) + damage_from(5, KW('ActorTypeUndead'))),
    'daedric_molag_bal': ("Molag Bal's Dominion", 'Intimidation is 5% easier, and enemies you kill are soul '
        'trapped if you carry an empty soul gem big enough for them.', [E('intimidation', up(5))]),
    'daedric_nocturnal': ("Nocturnal's Shadow", 'Pickpocketing is 5% easier, and locks are 5% easier to pick.',
        [E('pickpocket', 5, func='add'), E('lockpick', up(5))]),
    'birth_a_bad_home': ('Hard Lessons',
        'You are 2% harder to detect, light armor gives 2% more protection, and you block 2% more damage.',
        [E('detection', 2, func='add'),
         E('armor_rating', up(2), t1=KW('ArmorLight') + [c('HasKeyword', 'ArmorShield', value=0)]),
         E('block', up(2))]),
    'birth_born_mid_battle': ('Battle-Born',
        'Heavy armor gives 2% more protection, and melee weapons deal 2% more damage.',
        [E('armor_rating', up(2), t1=KW('ArmorHeavy') + [c('HasKeyword', 'ArmorShield', value=0)]),
         E('attack_damage', up(2), t1=MELEE)]),
    'birth_born_in_a_library': ('Well-Spoken', 'You buy 2% cheaper and sell 2% higher.', prices(2)),
    'home_cyrodiil': ('Imperial Markets', 'You buy 2% cheaper and sell 2% higher.', prices(2)),
    'home_high_rock': ('High Rock Leathers', 'Light armor gives 3% more protection.',
        [E('armor_rating', up(3), t1=KW('ArmorLight') + [c('HasKeyword', 'ArmorShield', value=0)])]),
    'home_hammerfell': ('Hammerfell Steel', 'Two-handed weapons deal 3% more damage.',
        [E('attack_damage', up(3), t1=TWO_HANDED)]),
    'home_valenwood': ('Valenwood Hunter', 'You deal 3% more damage to animals.',
        damage_to(3, KW('ActorTypeAnimal'))),
    'youth_market_guard_in_training': ('Guard Training', 'Armor weighs 8% less, so it slows you down less.',
        [E('armor_weight', down(8))]),
    'youth_street_thief': ('Quick Hands', 'Pickpocketing is 10% easier, and you find 5% more gold in containers.',
        [E('pickpocket', 10, func='add')]),
    'youth_budding_alchemist': ('Budding Alchemist',
        'Potions you make are 10% stronger, and you find 10% more ingredients in containers.', [E('alchemy', up(10))]),
    'youth_inspired_by_a_wizard': ("Wizard's Example", 'All spells cost 3% less, and you cast them 2% faster.', [E('spell_cost', down(3))]),
    'youth_a_lord_s_helper': ("Courtly Manners", 'Persuasion and intimidation are 5% easier.',
        [E('intimidation', up(5))]),
    'youth_saved_by_a_healer': ("Healer's Gift", 'Healing spells heal 12% more and cost 6% less.',
        [E('spell_magnitude', up(12), t1=any_of('SpellHasKeyword', ['MagicRestoreHealth'])),
         E('spell_cost', down(6), t1=any_of('SpellHasKeyword', ['MagicRestoreHealth']))]),
    'youth_student_of_the_dwemer': ('Dwemer Studies',
        'You improve weapons and armor 7% better, and soul gems recharge weapons 3% more.',
        [E('smithing', up(7)), E('soul_gem_recharge', up(3))]),
    # family-tree races: 2% plus generation bonuses; the number is set in game (multiplier 1 + total/100)
    'race_orsimer': ('Orsimer Craft', 'Heavy armor gives <mag>% more protection, and smithing improvements are <mag>% better.',
        [E('armor_rating', up(2), t1=KW('ArmorHeavy') + [c('HasKeyword', 'ArmorShield', value=0)]),
         E('smithing', up(2))]),
    'race_khajiit': ('Khajiit Claws', 'Unarmed attacks deal <mag>% more damage.',
        [E('attack_damage', up(2), t0=UNARMED)]),
    # prejudice "No one" (Rusted-1's text): persuasion is a script (SCRIPTS); block, armor and healing are perks
    'prej_none': ('Fair-Minded', 'Persuasion is 5% easier, you block 5% more damage, armor gives 5% more '
        'protection, and healing spells cost 5% less.',
        [E('block', up(5)), E('armor_rating', up(5)),
         E('spell_cost', down(5), t1=any_of('SpellHasKeyword', ['MagicRestoreHealth']))]),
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
PREJ_BASE = {'damage': 5, 'taken': 2, 'intimidate': 5, 'trade': 5}
ATTR_BASE = {'persuade': 10, 'prices': 5}   # persuasion: script (step 3), see SCRIPTS

for key in list(GROUPS) + list(RACE_FORMS):
    k = 1 if key in GROUPS else 2
    races = [f for r in GROUPS.get(key, [key]) for f in RACE_FORMS[r]]
    them = any_of('GetIsRace', races)
    n = {x: v * k for x, v in ATTR_BASE.items()}
    PERKS['attr_' + key] = ('Fond of ' + WHO[key],
        'Persuading %s is %d%% easier, and you get %d%% better prices when trading with them.'
        % (WHO[key], n['persuade'], n['prices']), prices(n['prices'], them))
    n = {x: v * k for x, v in PREJ_BASE.items()}
    PERKS['prej_' + key] = ('Grudge against ' + WHO[key],
        'You deal %d%% more damage to %s and take %d%% less weapon damage from them, and intimidating them is '
        '%d%% easier. Persuading and trading with them are %d%% harder.' % (n['damage'], WHO[key], n['taken'], n['intimidate'], n['trade']),
        damage_to(n['damage'], them) + damage_from(n['taken'], them) +
        [E('intimidation', up(n['intimidate']), t1=them),
         E('buy_price', up(n['trade']), t1=them), E('sell_price', down(n['trade']), t1=them)])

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
    'creature_dark_seducer_mazken': [('persuade', 5, None)],
    'divine_dibella':           [('persuade', 5, None)],
    'divine_kynareth':          [('animals_ignore', 1, None)],
    'divine_mara':              [('persuade', 5, 'opposite_sex')],
    'creature_hagraven':        [('cast_speed', 5, None)],
    'daedric_azura':            [('recharge', 5, None)],
    'daedric_boethiah':         [('persuade', 5, None), ('kill_xp', 3, None)],        # 3% of a level: picked
    'daedric_molag_bal':        [('soul_trap', 1, None)],
    'daedric_sanguine':         [('persuade', 5, 'opposite_sex'), ('drinks', 1, None)],
    'youth_street_thief':       [('gold', 5, None)],                                  # "slightly more": picked
    'youth_budding_alchemist':  [('ingredients', 10, None)],                          # picked
    'youth_minor_clerk':        [('books', 25, None), ('scrolls', 25, None)],         # both picked
    'youth_a_lord_s_helper':    [('persuade', 5, None)],
    'youth_inspired_by_a_wizard': [('cast_speed', 2, None)],
    'divine_talos':             [('talos_ghost', 10, None)],                          # 10%: Rusted-1, 2026-12-05
    'prej_none':                [('persuade', 5, None)],
}
for key in list(GROUPS) + list(RACE_FORMS):
    k = 1 if key in GROUPS else 2
    races = [f for r in GROUPS.get(key, [key]) for f in RACE_FORMS[r]]
    SCRIPTS['attr_' + key] = [('persuade', ATTR_BASE['persuade'] * k, races)]
    SCRIPTS['prej_' + key] = [('persuade', -PREJ_BASE['trade'] * k, races)]
# Script bonuses that need the kill/hit watcher (a hidden cloak on the player).
WATCHER_NEEDED = {'animals_ignore', 'recharge', 'kill_xp', 'soul_trap'}

# Choices whose script bonuses no perk text describes (most have only scripts; Hagraven also has an
# ability) get an effect under Active Effects (a carrier like the perk ones, without a perk), so
# every bonus is listed there.  option id -> (name, text)
SCRIPT_CARRIERS = {
    'divine_kynareth': ("Kynareth's Calm", 'Wild animals ignore you unless you attack them first.'),
    'daedric_sanguine': ("Sanguine's Revelry", 'Persuading the opposite sex is 5% easier, and drinks are twice '
                         'as strong.'),
    'youth_minor_clerk': ("Clerk's Learning", 'A new skill book also gives an extra 25% of a level, and you find 25% more '
                          'scrolls in containers.'),
    'race_imperial': ('Imperial Fortune', 'You find <mag>% more gold in containers.'),
    'creature_hagraven': ("Hagraven's Quickness", 'You cast spells 5% faster.'),
}

# ==========================================================================================
# POWERS (Docs/Stage2_Powers_Spec.md, 0.6.0): powers and spells a choice gives (added when the story
# is written, removed by Reset). Summons are placed by WAY_PlayerAlias, like vanilla Howl of the Pack's
# wolves, so they never count toward the summon limit.
#   option id -> (kind, name, spell editor id, description)
# ==========================================================================================
SUMMON_SECONDS = 30          # every summon: design text
DRAIN_KNOWLEDGE = {'cost': 5, 'damage': 7,  # Magicka per second, Health damage per second (7: Rusted-1, 2026-12-06; was 2)
                   'every': 5, 'xp_pct': 5} # every 5 s on a living target: 5% of a level to a random skill (Rusted-1)
POWERS = {
    # lesser, not greater: Rusted-1 2026-12-05 ("they aren't very powerful"); one pair at a time, like Raise Bones
    'creature_spider_daedra': ('lesser', 'Spider Call', 'WAY_PowerSpiderCall',
        'Two frostbite spiders come to fight for you for 30 seconds. Only one pair at a time.'),
    'creature_lich': ('lesser', 'Raise Bones', 'WAY_PowerRaiseBones',
        'A skeleton rises to fight for you for 30 seconds. Only one at a time.'),
    'daedric_hermaeus_mora': ('spell', 'Drain Knowledge', 'WAY_SpellDrainKnowledge',
        'A beam that drains <mag> points of Health per second. Every 5 seconds it stays on a living '
        'target, one of your skills, picked at random, gains 5% of a level.'),
}

# ==========================================================================================
# ABILITIES per option: (ability name, [(effect key, number[, condition])], status)
#   status 'all'  = everything the design says is built
#          'part' = some of it is built; the rest (summons, powers) later
#   A choice in PERKS gets its perk's carrier effect added to its ability automatically.
# ==========================================================================================
B = {
    # bloodline: creatures
    'creature_dragon':          ('Bloodline: Dragon', [('resist_fire', 5)], 'all'),
    'creature_frost_dragon':    ('Bloodline: Frost Dragon', [('resist_frost', 5)], 'all'),
    'creature_dragon_priest':   ('Bloodline: Dragon Priest', [('shout_recovery', 5)], 'all'),
    'creature_daedroth':        ('Bloodline: Daedroth', [('resist_fire', 5)], 'all'),
    'creature_xivilai':         ('Bloodline: Xivilai', [('resist_fire', 5)], 'all'),
    'creature_spider_daedra':   ('Bloodline: Spider Daedra', [('speed', 5)], 'all'),           # + power: POWERS
    'creature_winged_twilight': ('Bloodline: Winged Twilight', [], 'all'),
    'creature_golden_saint_aureal': ('Bloodline: Golden Saint', [], 'all'),
    'creature_dark_seducer_mazken': ('Bloodline: Dark Seducer', [], 'all'),
    'creature_werewolf':        ('Bloodline: Werewolf', [('fortify_stamina', 5)], 'all'),
    'creature_vampire_lord':    ('Bloodline: Vampire Lord', [], 'all'),
    'creature_werebear':        ('Bloodline: Werebear', [('speed', 5)], 'all'),
    'creature_lich':            ('Bloodline: Lich', [('regen_magicka', 5)], 'all'),            # + power: POWERS
    'creature_giant':           ('Bloodline: Giant', [('speed', 5)], 'all'),
    'creature_hagraven':        ('Bloodline: Hagraven', [('fortify_magicka', 5)], 'all'),      # casting speed: SCRIPTS (plugin)
    'creature_troll':           ('Bloodline: Troll', [('regen_health', 5)], 'all'),
    # bloodline: Divines
    'divine_akatosh':           ('Blessing of Akatosh', [('regen_magicka', 5)], 'all'),
    'divine_arkay':             ('Blessing of Arkay', [('fortify_health', 5), ('regen_health', 5)], 'all'),
    'divine_dibella':           ('Blessing of Dibella', [], 'all'),
    'divine_julianos':          ('Blessing of Julianos', [('resist_magic', 5), ('regen_magicka', 5)], 'all'),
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
    'daedric_nocturnal':        ("Nocturnal's Pact", [('speed', 5, 'sneaking')], 'all'),
    'daedric_peryite':          ("Peryite's Pact", [('resist_poison', 5), ('resist_disease', 5)], 'all'),
    # birth
    'birth_a_loving_home':      ('Born: A Loving Home',
                                 [('fortify_health', 5), ('fortify_stamina', 5), ('fortify_magicka', 5)], 'all'),
    'birth_a_bad_home':         ('Born: A Bad Home', [], 'all'),
    'birth_born_mid_battle':    ('Born: Mid-Battle', [('fortify_health', 2)], 'all'),
    'birth_you_fell_right_out': ('Born: Fell Right Out', [('speed', 2), ('fortify_stamina', 2)], 'all'),
    'birth_born_in_a_library':  ('Born: In a Library', [('fortify_magicka', 2), ('regen_magicka', 2)], 'all'),
    # homeland
    'home_skyrim':              ('Raised in Skyrim', [('resist_frost', 3)], 'all'),
    'home_cyrodiil':            ('Raised in Cyrodiil', [], 'all'),
    'home_high_rock':           ('Raised in High Rock', [], 'all'),
    'home_hammerfell':          ('Raised in Hammerfell', [], 'all'),
    'home_morrowind':           ('Raised in Morrowind', [('resist_fire', 3)], 'all'),
    'home_summerset_isle':      ('Raised on Summerset Isle', [('regen_magicka', 3)], 'all'),
    'home_valenwood':           ('Raised in Valenwood', [], 'all'),
    'home_elsweyr':             ('Raised in Elsweyr', [('speed', 3, 'sneaking')], 'all'),
    'home_black_marsh':         ('Raised in Black Marsh', [('resist_poison', 3), ('resist_disease', 3)], 'all'),
    # youth
    'youth_market_guard_in_training': ('Youth: Market Guard', [('speed', 5)], 'all'),
    'youth_street_thief':       ('Youth: Street Thief', [], 'all'),
    'youth_budding_alchemist':  ('Youth: Budding Alchemist', [], 'all'),
    'youth_inspired_by_a_wizard': ('Youth: Inspired by a Wizard', [], 'all'),                  # casting speed: SCRIPTS (plugin)
    'youth_minor_clerk':        ('Youth: Minor Clerk', [], 'all'),
    'youth_a_lord_s_helper':    ("Youth: A Lord's Helper", [], 'all'),
    'youth_saved_by_a_healer':  ('Youth: Saved by a Healer', [], 'all'),
    'youth_student_of_the_dwemer': ('Youth: Student of the Dwemer', [], 'all'),
}
# attraction / prejudice abilities (prices etc. are perks, persuasion is a script)
for key in list(GROUPS) + list(RACE_FORMS):
    B['attr_' + key] = ('Attraction: ' + WHO[key], [], 'all')
    B['prej_' + key] = ('Prejudice: ' + WHO[key], [], 'all')
B['prej_none'] = ('Prejudice: No One', [], 'all')

# ---- family tree races: base 2 + generation bonuses, computed in game ---------------------
RACE_BASE = 2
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
GEN_BONUS = {'ancestors': 1, 'great_grandparents': 2, 'grandparents': 3, 'parents': 4}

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

def status(option_id):
    if option_id in B:
        return B[option_id][2]
    if option_id in RACES:
        return RACES[option_id][2]
    return 'none'
