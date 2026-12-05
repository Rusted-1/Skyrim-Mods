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

# ---- abilities per option ----------------------------------------------------------------
# option id: (ability name, [(effect key, number)], status)
#   status 'all'  = everything the design says is built
#          'part' = some of it is built; the rest (perks, scripts, powers) comes in later steps
B = {
    # bloodline: creatures
    'creature_dragon':          ('Bloodline: Dragon', [('resist_fire', 5)], 'part'),
    'creature_frost_dragon':    ('Bloodline: Frost Dragon', [('resist_frost', 5)], 'part'),
    'creature_dragon_priest':   ('Bloodline: Dragon Priest', [('shout_recovery', 5)], 'part'),
    'creature_daedroth':        ('Bloodline: Daedroth', [('resist_fire', 5)], 'part'),
    'creature_xivilai':         ('Bloodline: Xivilai', [('resist_fire', 5)], 'part'),
    'creature_spider_daedra':   ('Bloodline: Spider Daedra', [('speed', 5)], 'part'),
    'creature_werewolf':        ('Bloodline: Werewolf', [('fortify_stamina', 5)], 'part'),
    # Werebear's 5% less damage from ANY source is a perk (step 2); the ability is just the speed.
    'creature_werebear':        ('Bloodline: Werebear', [('speed', 5)], 'part'),
    'creature_lich':            ('Bloodline: Lich', [('regen_magicka', 5)], 'part'),
    'creature_giant':           ('Bloodline: Giant', [('speed', 5)], 'part'),
    'creature_hagraven':        ('Bloodline: Hagraven', [('fortify_magicka', 5)], 'part'),
    'creature_troll':           ('Bloodline: Troll', [('regen_health', 5)], 'part'),
    # bloodline: Divines
    'divine_akatosh':           ('Blessing of Akatosh', [('regen_magicka', 5)], 'part'),
    'divine_arkay':             ('Blessing of Arkay', [('fortify_health', 5), ('regen_health', 5)], 'all'),
    'divine_julianos':          ('Blessing of Julianos', [('resist_magic', 5), ('regen_magicka', 5)], 'all'),
    'divine_kynareth':          ('Blessing of Kynareth', [('fortify_stamina', 5)], 'part'),
    # bloodline: Daedric Princes
    'daedric_peryite':          ("Peryite's Pact", [('resist_poison', 5), ('resist_disease', 5)], 'all'),
    # birth
    'birth_a_loving_home':      ('Born: A Loving Home',
                                 [('fortify_health', 5), ('fortify_stamina', 5), ('fortify_magicka', 5)], 'all'),
    'birth_born_mid_battle':    ('Born: Mid-Battle', [('fortify_health', 2)], 'part'),
    'birth_you_fell_right_out': ('Born: Fell Right Out', [('speed', 2), ('fortify_stamina', 2)], 'all'),
    'birth_born_in_a_library':  ('Born: In a Library', [('fortify_magicka', 2), ('regen_magicka', 2)], 'part'),
    # homeland
    'home_skyrim':              ('Raised in Skyrim', [('resist_frost', 3)], 'all'),
    'home_morrowind':           ('Raised in Morrowind', [('resist_fire', 3)], 'all'),
    'home_summerset_isle':      ('Raised on Summerset Isle', [('regen_magicka', 3)], 'all'),
    'home_black_marsh':         ('Raised in Black Marsh', [('resist_poison', 3), ('resist_disease', 3)], 'all'),
    # youth
    'youth_market_guard_in_training': ('Youth: Market Guard', [('speed', 5)], 'part'),
}

# ---- family tree races: base 2 + generation bonuses, computed in game ---------------------
RACE_BASE = 2
RACES = {
    'race_nord':     ('Heritage: Nord', ['resist_frost'], 'all'),
    'race_breton':   ('Heritage: Breton', ['resist_magic'], 'all'),
    'race_redguard': ('Heritage: Redguard', ['resist_poison'], 'all'),
    'race_dunmer':   ('Heritage: Dunmer', ['resist_fire'], 'all'),
    'race_bosmer':   ('Heritage: Bosmer', ['resist_poison', 'resist_disease'], 'all'),
    'race_altmer':   ('Heritage: Altmer', ['fortify_magicka'], 'all'),
    'race_argonian': ('Heritage: Argonian', ['resist_disease'], 'all'),
}
# How the MCM shows a race's total, e.g. "Heritage: Nord +9%" / "Heritage: Altmer +9 Magicka".
RACE_UNIT = {'race_altmer': ' Magicka'}  # everything else: '%'
# Extra ability given when either PARENT pick is this race (decision 2).
PARENT_BONUS = {'race_argonian': ('Argonian Lungs', [('water_breathing', 1)])}
GEN_BONUS = {'ancestors': 1, 'great_grandparents': 2, 'grandparents': 3, 'parents': 4}

def ability_edid(option_id, extra=''):
    return 'WAY_Ab_' + option_id + extra

def all_abilities():
    """[(editor id, name, [(effect key, game magnitude)], option id, kind)] in a fixed order.
    kind: 'plain' | 'race' (magnitude set in game) | 'parent' (only from a parent pick)."""
    out = []
    for oid, (name, effs, _) in B.items():
        out.append((ability_edid(oid), name, [(k, v * EFFECT_SCALE.get(k, 1)) for k, v in effs], oid, 'plain'))
    for oid, (name, keys, _) in RACES.items():
        out.append((ability_edid(oid), name, [(k, float(RACE_BASE)) for k in keys], oid, 'race'))
    for oid, (name, effs) in PARENT_BONUS.items():
        out.append((ability_edid(oid, '_Parent'), name, effs, oid, 'parent'))
    return out

def status(option_id):
    if option_id in B:
        return B[option_id][2]
    if option_id in RACES:
        return RACES[option_id][2]
    return 'none'
