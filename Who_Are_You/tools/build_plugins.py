"""Generates Who Are You?'s three plugins - no Creation Kit needed.

    py -I Tools/build_plugins.py [--data "<game Data folder>"] [--out "<folder>"]

Reads AlternatePerspective.esp and Alternate Perspective Reborn.esp from the Data folder (their
start-room CELL record is copied into the patches).

Writes into the project folder:
    WhoAreYou.esp                                   main mod (ESL-flagged)
    WhoAreYou - Alternate Perspective.esp           pedestal in AP's start room (ESL)
    WhoAreYou - Alternate Perspective Reborn.esp    moves that pedestal for Reborn's room (ESL)

FormIDs are fixed below, so options.json can reference them safely.
Pedestal positions live in PEDESTAL_* - change them and re-run.
"""
import os, re, sys, struct, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import (Plugin, record, group, header, zstr, wstr, vmad, script, prop_object, prop_int, prop_float,
                 prop_object_array, prop_string_array, prop_int_array)
import bonuses, formids

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DATA = r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data'

MAIN = 'WhoAreYou.esp'
AP_PATCH = 'WhoAreYou - Alternate Perspective.esp'
REBORN_PATCH = 'WhoAreYou - Alternate Perspective Reborn.esp'
HIDDEN_PATCH = 'WhoAreYou - Hidden Bonuses.esp'
AP = 'AlternatePerspective.esp'
REBORN = 'Alternate Perspective Reborn.esp'
VANILLA = ['Skyrim.esm', 'Update.esm', 'Dawnguard.esm', 'HearthFires.esm', 'Dragonborn.esm']

# ---- where the pedestal stands (x, y, z) and which way it faces (degrees, 0 = north)
PEDESTAL_AP = (2290.0, 2330.0, 112.0, 45.0)       # vanilla AP room: beside the player spawn (turned 180 deg with Reborn's, 2026-12-05)
PEDESTAL_REBORN = (1583.38, 2507.62, -287.18, 321.78)  # Reborn room: Rusted-1's spot (2026-12-04); turned 180 deg after in-game test (2026-12-05)

# ---- fixed object IDs inside WhoAreYou.esp (top byte = the plugin's own index, added below)
ID_GLOBAL = 0x800      # WAY_StoryWritten
# 0x801 was WAY_TestNordFrost (Stage 1 test, retired in 0.2.0) - don't reuse
ID_JOURNAL = 0x802     # WAY_JournalBook
ID_CREATOR = 0x803     # WAY_CreatorQuest
ID_PEDESTAL = 0x804    # WAY_PedestalActivator
ID_MCM = 0x805         # WAY_MCMQuest
# Pop-ups have FIXED text: alias text replacement (<Alias=...> + renamed references) showed only
# "[...]" in game (0.1.12), so dynamic text goes in Debug.MessageBox and these just ask.
ID_DETAILS_MSG = 0x806 # WAY_DetailsMsg: "Take this into your past?"  Choose this (0) / Back (1)
# 0x807 was WAY_TextCarrier (removed in 0.1.13) - don't reuse
ID_CONFIRM_MSG = 0x808 # WAY_ConfirmMsg: "Write your past? ..."  Yes (0) / No (1)
# 0x809 / 0x80A were the Stage 1 test abilities (Kynareth / Arkay, retired in 0.2.0) - don't reuse
ID_START_OVER_MSG = 0x80B # WAY_StartOverMsg: "Clear every choice and start over?"  Yes (0) / No (1)
# 0x80C-0x80E: the first three own effects (kept); everything from 0x810 up comes from
# Tools/formids.json, which gives each generated record a permanent ID (see formids.py).
ID_PEDESTAL_REF = 0x800  # the placed pedestal inside the AP patch

# Our own magic effects are copies of vanilla's VISIBLE enchantment effects. Vanilla's
# AbFortifyStamina / AbFortifyHealth have the "Hide in UI" flag, so abilities using them never showed
# under Active Effects (in-game test, 0.1.13). Rule: every bonus uses an effect without that flag.
# The effects and the abilities that use them are listed in Tools/bonuses.py.
MGEF_HIDE_IN_UI = 0x8000
IDS = formids.load()
# (our id, editor id, vanilla template, actor value override, name, description, perk option id or None)
OWN_EFFECTS = [(formids.get(IDS, edid), edid, template, av, name, desc, None)
               for key, (edid, template, av, name, desc) in bonuses.EFFECTS.items()]
EFFECT_ID = {key: formids.get(IDS, v[0]) for key, v in bonuses.EFFECTS.items()}
ALWAYS_HIDDEN = {bonuses.EFFECTS[k][0] for k in bonuses.ALWAYS_HIDDEN}
EFFECT_DATA = {bonuses.EFFECTS[k][0]: v for k, v in bonuses.EFFECT_DATA.items()}
# Perks (step 2): each rides on a "carrier" effect (copy of vanilla NN01PerkEffect, which applies a
# perk while active), made a Script-archetype effect so it changes no stat itself.
PERK_ID = {}
for oid, (name, desc, entries) in bonuses.PERKS.items():
    edid = 'WAY_FxPerk_' + oid
    OWN_EFFECTS.append((formids.get(IDS, edid), edid, 'NN01PerkEffect', None, name, desc, oid))
    EFFECT_ID[bonuses.perk_key(oid)] = formids.get(IDS, edid)
    PERK_ID[oid] = formids.get(IDS, 'WAY_Perk_' + oid)
# Choices whose bonuses are all scripts get the same kind of carrier, without a perk (step 3).
for oid, (name, desc) in bonuses.SCRIPT_CARRIERS.items():
    edid = 'WAY_FxPerk_' + oid
    OWN_EFFECTS.append((formids.get(IDS, edid), edid, 'NN01PerkEffect', None, name, desc, oid))
    EFFECT_ID[bonuses.perk_key(oid)] = formids.get(IDS, edid)
HIT_SPELL_ID = {edid: formids.get(IDS, edid) for edid in bonuses.HIT_SPELLS}
# Step 3 helpers (never shown): the watcher cloak puts WAY_FxWatch (script WAY_WatchEffect) on
# everyone near the player, so kills and hits by the player can be seen; Kynareth's cloak calms
# wild animals with Kyne's Peace's calm effect. Cloaks work like vanilla Flame Cloak: a Cloak
# effect on the player applies a concentration spell to everyone within <magnitude> feet.
HELPER_EDIDS = ['WAY_ProvokedFaction', 'WAY_FxWatch', 'WAY_SpWatch', 'WAY_FxWatchCloak', 'WAY_AbWatcher',
                'WAY_FxKyneCalm', 'WAY_SpKyneCalm', 'WAY_FxKyneCloak', 'WAY_AbKyneCalm',
                # Stage 4: Foxy's calm, the same as Kynareth's for foxes, rabbits, chickens and goats only
                'WAY_FxFoxyCalm', 'WAY_SpFoxyCalm', 'WAY_FxFoxyCloak', 'WAY_AbFoxyCalm']
HELPER_ID = {edid: formids.get(IDS, edid) for edid in HELPER_EDIDS}
# Stage 2 leftovers (Docs/Stage2_Powers_Spec.md): summoned actors, the powers and Drain Knowledge.
POWER_EDIDS = ['WAY_SummonFaction', 'WAY_SummonSpider', 'WAY_SummonSkeleton', 'WAY_TalosGhost',
               'WAY_TalosGhostOutfit', 'WAY_FxSpiderCall', 'WAY_FxRaiseBones', 'WAY_FxDrainKnowledge',
               'WAY_PowerSpiderCall', 'WAY_PowerRaiseBones', 'WAY_SpellDrainKnowledge']
POWER_ID = {edid: formids.get(IDS, edid) for edid in POWER_EDIDS}
WATCH_RADIUS = 200      # feet: far enough for bow and spell kills
KYNE_RADIUS = 100       # feet: Kyne's Peace (vanilla shout) reaches 75
KYNE_MAX_LEVEL = 1000   # calm works on animals up to this level, i.e. all of them
ARCHETYPE_CALM, ARCHETYPE_CLOAK = 6, 35
CAST_CONSTANT, CAST_CONCENTRATION = 0, 2
DELIVERY_SELF, DELIVERY_AIMED = 0, 2
ABILITIES = [(formids.get(IDS, edid), edid, name, effs, oid, kind)
             for edid, name, effs, oid, kind in bonuses.all_abilities() + bonuses.conquer_abilities()
             + bonuses.chain_abilities()]
# Stage 4 step 3b build 2a: an aura is a cloak effect in a perk's ability (see chain_aura_records)
for _k, (_cloak, _sp, _effs) in bonuses.AURAS.items():
    EFFECT_ID[_k] = formids.get(IDS, _cloak)
CHAIN_ABILITY_ID = {key: formids.get(IDS, edid) for edid, _, _, key, _ in bonuses.chain_abilities()}
CONQUER_ID = {key: formids.get(IDS, edid) for edid, _, _, key, kind in bonuses.conquer_abilities() if kind == 'conquer'}
SUMMON_BOOST_ID = {key: formids.get(IDS, edid) for edid, _, _, key, kind in bonuses.conquer_abilities() if kind == 'summon'}
MGEF_NO_MAGNITUDE = 0x400
MGEF_PERK_OFFSET = 0x88      # DATA: perk to apply (checked against vanilla NN01PerkEffect)
ARCHETYPE_SCRIPT = 1

# ---- vanilla forms (Skyrim.esm, index 0)
PLAYER_REF = 0x00000014
VENDOR_ITEM_BOOK = 0x000937A2
BOOK_INV_ART = 0x000B7E3D       # journal inventory art used by vanilla journals
SPELL_MENU_OBJ = 0x000435A5     # MDOB used by vanilla abilities
SPELL_EQUIP_TYPE = 0x00013F44   # ETYP used by vanilla abilities
AP_START_CELL = 0x2C1D00

QUEST_DNAM = bytes.fromhex('110100ff0000000000000000')  # Start Game Enabled + Run Once, as SkyUI's quests

def own_effects(me, hidden):
    """The mod's own magic effects (OWN_EFFECTS), copied from vanilla's visible enchantment effects.
    `me` is WhoAreYou.esp's index in the plugin being written. hidden=True sets Hide in UI: that's
    the optional 'Hidden Bonuses' plugin, which overrides every one of them."""
    sk = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'MGEF'})
    out = b''
    for own_id, edid, template, av_override, name, desc, perk_oid in OWN_EFFECTS:
        t = sk.by_edid(template, 'MGEF')
        assert t, template
        subs = []
        for sig, d in t.subs:
            if sig == 'EDID':
                d = zstr(edid)
            elif sig == 'FULL':
                d = zstr(name)          # vanilla's is a localized-string ID
            elif sig == 'DNAM':
                d = zstr(desc)
            elif sig in ('KSIZ', 'KWDA'):
                continue                # drop enchanting keywords
            elif sig == 'DATA':
                flags = struct.unpack_from('<I', d, 0)[0] & ~MGEF_HIDE_IN_UI
                if hidden or edid in ALWAYS_HIDDEN:
                    flags |= MGEF_HIDE_IN_UI
                if perk_oid and '<mag>' in desc:
                    flags &= ~MGEF_NO_MAGNITUDE  # family-tree perks show their number
                d = struct.pack('<I', flags) + d[4:]
                over = EFFECT_DATA.get(edid)
                if over:                     # e.g. the sun burn: detrimental, no Recover, Fire Resistance
                    fl = (struct.unpack_from('<I', d, 0)[0] | over['flags_on']) & ~over['flags_off']
                    d = struct.pack('<I', fl) + d[4:0x10] + struct.pack('<i', over['resist']) + d[0x14:]
                    if 'delivery' in over:   # e.g. Cleansing Light: a hit spell needs Contact
                        d = d[:0x54] + struct.pack('<I', over['delivery']) + d[0x58:]
                if av_override is not None:  # e.g. Fortify Health copied as a SpeedMult effect
                    d = d[:0x44] + struct.pack('<i', av_override) + d[0x48:]
                if perk_oid:                 # carrier: Script archetype, no actor value, applies our perk
                    perk = me | PERK_ID[perk_oid] if perk_oid in PERK_ID else 0   # script carriers: no perk
                    d = (d[:0x40] + struct.pack('<Ii', ARCHETYPE_SCRIPT, -1) + d[0x48:MGEF_PERK_OFFSET] +
                         struct.pack('<I', perk) + d[MGEF_PERK_OFFSET + 4:])
            subs.append((sig, d))
        for sig, d in subs:             # every FormID in the copy must point at Skyrim.esm (index 0)
            if sig in ('MDOB', 'ETYP', 'SNDD') and len(d) >= 4:
                assert d[3] == 0, (edid, sig)
        out += record('MGEF', me | own_id, subs)
    return out

_SK = None
def skyrim_id(edid):
    """FormID of a Skyrim.esm record by editor id (index 0, so usable as-is in our plugins)."""
    global _SK
    if _SK is None:
        sk = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'MGEF', 'KYWD', 'RACE', 'FACT', 'PERK', 'GLOB', 'WRLD',
                                                             'SPEL', 'MISC', 'SOUN', 'SNDR', 'PACK', 'ACTI',
                                                             'EFSH', 'LVLI', 'ARMO', 'WEAP', 'INGR', 'SLGM', 'NPC_',
                                                             'ALCH', 'LVLN', 'LCRT', 'EXPL', 'MSTT',
                                                             'CSTY', 'AMMO'})
        _SK = {}
        for r in sk.records:
            _SK.setdefault(r.edid.lower(), r.formid)
    fid = _SK.get(edid.lower())
    assert fid is not None and fid >> 24 == 0, 'not in Skyrim.esm: ' + edid
    return fid

def own_or_skyrim(edid):
    """FormID (in WhoAreYou.esp, index 1) of our own WAY_ record or of a Skyrim.esm record."""
    return (1 << 24 | formids.get(IDS, edid)) if edid.startswith('WAY_') else skyrim_id(edid)

def kind_id(k):
    """Stage 9: the keyword WhoAreYou.dll gives to the races / magic effects of kind k."""
    return own_or_skyrim(bonuses.KIND_KEYWORD[k])

def compat_form(x):
    """A form for the compatibility file: "Plugin.esp|0x123"."""
    if isinstance(x, tuple):
        return '%s|0x%06X' % x
    if x.startswith('WAY_'):
        return '%s|0x%03X' % (MAIN, formids.get(IDS, x))
    return 'Skyrim.esm|0x%06X' % skyrim_id(x)

# ---- 0.38.0: Source/Scripts/WAY_Balance.psc, the balance numbers for the scripts ----------------------------------
# A save keeps every script property's value from the day it was made, so an edited Tools/balance.json would never
# reach an older save through the properties alone. These properties are given again on every game load from
# WAY_Balance (each script's LoadBalance), which the build writes from the same values. Every balance number is
# there too, for the scripts that use one directly (WAY_Balance.<owner>__<what>()).
# Tools/check_balance.py checks that every quest-script property the balance changes is listed here.
LIVE_PROPS = {
    'WAY_PlayerAlias': ['FearOvercomeAt', 'FearConquerAt', 'SummonBoostHealthPct', 'SummonBoostStaminaPct',
                        'ConquerBanditBonus', 'FusChance', 'ForgeDaggerChance', 'ForgeFireChance', 'MagicFireChance',
                        'HarvestLoss', 'AlchemyMishapChance', 'InjuryScriptValue'],
    'WAY_GoodChains': ['ChainGoal', 'ChainGoalA', 'ChainGoalB', 'ChainTextA', 'ChainTextB', 'ChainScriptValue',
                       'HitBanisherFinish', 'HitShockStunA', 'HitShockStunAM', 'HitShockBlast', 'HitShockKill',
                       'HitShockRise', 'HitFlyChance', 'HitPrankStun', 'HitFrostExplode', 'HitShockTouchStun'],
    'WAY_ChainAuras': ['AuraHeartPct', 'AuraMagelightPct', 'AuraBreathPct', 'AuraLockBreakOpenPct',
                       'AuraVampirePersuadePct', 'AuraFoxyHelp', 'AuraComebackPct', 'AuraSoulChance',
                       'AuraSkeletonChance', 'AuraWordXpPct'],
    'WAY_Army': ['SwarmRisePct', 'SwarmAuraPct'],
}
BALANCE_PSC = os.path.join('Source', 'Scripts', 'WAY_Balance.psc')
SRC_SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Source', 'Scripts')  # 0.38.5
BALANCE_MAX_FUNCTIONS = 400   # 0.38.5: Skyrim's limit is 511 global functions a script (a 9-bit count)
BALANCE_TEXT, PROPS_DUMP = '', {}

def _psc_str(s):
    return '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')

def _psc_num(v, kind):
    if kind.startswith('float'):
        return repr(float(v))
    return '%d' % int(round(v))   # whole numbers (the probe's fractions are rounded: its scripts are never compiled)

def balance_psc(scripts):
    """WAY_Balance.psc's text. scripts: {script name: its property list (esp.Prop)}."""
    import balance
    out = ['Scriptname WAY_Balance Hidden',
           '{Who Are You? - the balance numbers (Tools/balance.json). Written by Tools/build_plugins.py: do not edit,',
           'change Tools/balance.json (Docs/Balance_Editor.html) and build again.}', '']
    names = set()
    for sname, props in scripts.items():
        by_name = {p.name: p for p in props}
        out.append('; ---- %s: given again on every game load (%s.LoadBalance)' % (sname, sname))
        for pn in LIVE_PROPS[sname]:
            p = by_name[pn]
            assert pn not in names, pn
            names.add(pn)
            base = p.kind.rstrip('[]')
            ptype = {'int': 'int', 'float': 'float', 'string': 'string'}[base]
            if p.kind.endswith('[]'):
                assert 0 < len(p.value) <= 128, (pn, len(p.value))
                out += ['%s[] Function %s() global' % (ptype, pn), '\t%s[] a = new %s[%d]' % (ptype, ptype, len(p.value))]
                for i, v in enumerate(p.value):
                    out.append('\ta[%d] = %s' % (i, _psc_str(v) if base == 'string' else _psc_num(v, base)))
                out += ['\treturn a', 'EndFunction', '']
            else:
                out += ['%s Function %s() global' % (ptype, pn),
                        '\treturn %s' % (_psc_str(p.value) if base == 'string' else _psc_num(p.value, base)), 'EndFunction', '']
    # 0.38.5: only the numbers a script calls. Skyrim keeps a script's count of global functions in 9 bits
    # (ObjectTypeInfo::staticFunctionCount), so a script with 512 or more loses all but count % 512 of them and
    # every other call returns 0. 0.38.0 to 0.38.4 had one for every number (554): the family bonuses and 20 more
    # numbers were 0 in the game.
    import glob
    called = set()
    for src in glob.glob(os.path.join(SRC_SCRIPTS, '*.psc')):
        if os.path.basename(src).lower() != 'way_balance.psc':
            called |= {c.lower() for c in re.findall(r'WAY_Balance\.(\w+)\(', open(src, encoding='cp1252').read())}
    out.append('; ---- the balance numbers the scripts use directly (owner__number)')
    for k in sorted(balance.VALUES):
        fn = k.replace('.', '__')
        if fn.lower() not in called:
            continue
        assert fn.lower() not in {n.lower() for n in names}, fn
        names.add(fn)
        out += ['int Function %s() global' % fn, '\treturn %s' % _psc_num(balance.VALUES[k], 'int'), 'EndFunction']
    assert len(names) <= BALANCE_MAX_FUNCTIONS, ('WAY_Balance would have %d global functions; Skyrim sees at most 511'
                                                 % len(names))
    return '\n'.join(out) + '\n'

COMPAT_FILE = os.path.join('SKSE', 'Plugins', 'WhoAreYou', 'Compat', 'WhoAreYou_Base.json')
def compat_base():
    """Stage 9 (0.37.0): SKSE/Plugins/WhoAreYou/Compat/WhoAreYou_Base.json from bonuses.COMPAT (the format is
    explained at the top of Plugin/src/compat.cpp and in the folder's README.txt)."""
    out = {'_comment': 'Who Are You? - the kinds WhoAreYou.dll recognizes at every game start. Made by the build: '
                       'put your own changes in another .json file in this folder (see README.txt).'}
    for k, rules in bonuses.COMPAT.items():
        out[k + '_keyword'] = compat_form(bonuses.KIND_KEYWORD[k])
        if rules.get('forms'):
            out[k] = [compat_form(f) for f in rules['forms']]
        for field in ('skeletons', 'words', 'resists'):
            if rules.get(field):
                out[k + '_' + field] = list(rules[field])
        for field in ('skip', 'need', 'race_keywords', 'fallback'):
            if rules.get(field):
                out[k + '_' + field] = [compat_form(f) for f in rules[field]]
        if rules.get('carriers'):
            out[k + '_carriers'] = [f if f.startswith('kind:') else compat_form(f) for f in rules['carriers']]
    return out

CTDA_OPS = ['==', '!=', '>', '>=', '<', '<=']
def ctda(cond):
    """One 32-byte condition (layout checked against vanilla PerkFistsOfSteel)."""
    func, p1, op, value, OR = cond[:5]
    p2 = cond[5] if len(cond) > 5 else 0     # 0.16.0: a second parameter (SpellHasKeyword: hand, keyword)
    def form(x):
        if isinstance(x, str):
            # our own records (WAY_...) live in WhoAreYou.esp, index 1 in the main plugin
            return (1 << 24 | formids.get(IDS, x)) if x.startswith('WAY_') else skyrim_id(x)
        return x
    return struct.pack('<B3xfHHIIIIi', (CTDA_OPS.index(op) << 5) | (1 if OR else 0), value, func, 0, form(p1),
                       form(p2), 0, 0, -1)

MGEF_FLAG = {'hostile': 0x1, 'detrimental': 0x4, 'recover': 0x2, 'no_duration': 0x200, 'no_magnitude': 0x400, 'no_area': 0x800,
             'hide': MGEF_HIDE_IN_UI, 'no_death_dispel': 0x10000000,
             # 0.15.2: the effect reaching someone is not reported as a hit (OnHit) by the player. Vanilla uses it
             # for what touches everyone around (Detect Life, Aura Whisper, Voice of the Emperor). Our cloaks
             # need it: other mods' scripts (Animated Carriage's passengers) treat any OnHit from the player as
             # an attack and turn hostile.
             'no_hit_event': 0x10}
def helper_effect(formid, edid, archetype, av, cast, delivery, flags, assoc=0, conds=(), script_blob=None, perk=0):
    """A hidden magic effect built on vanilla NN01PerkEffect (an effect without art, light or sound);
    only flags, associated item, archetype, actor value, casting type and delivery are changed.
    DATA offsets as checked in vanilla: flags 0x0, assoc 0x8, archetype 0x40, AV 0x44, cast 0x50,
    delivery 0x54, perk 0x88."""
    t = _sk_record('NN01PerkEffect', 'MGEF')
    d = bytearray(t.get('DATA'))
    struct.pack_into('<I', d, 0, sum(MGEF_FLAG[f] for f in flags))
    struct.pack_into('<I', d, 0x8, assoc)
    struct.pack_into('<Ii', d, 0x40, archetype, av)
    struct.pack_into('<II', d, 0x50, cast, delivery)
    struct.pack_into('<I', d, MGEF_PERK_OFFSET, perk)   # 0.21.0: the Legion's aura applies a perk
    subs = [('EDID', zstr(edid))]
    if script_blob:
        subs.append(('VMAD', vmad([script_blob])))
    subs += [('FULL', zstr(edid)), ('DATA', bytes(d)), ('DNAM', zstr(''))]
    subs += [('CTDA', c) for c in conds]
    return record('MGEF', formid, subs)

_SKR = {}
def _sk_record(edid, type_):
    if (edid, type_) not in _SKR:
        sk = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={type_})
        _SKR[(edid, type_)] = sk.by_edid(edid, type_)
    return _SKR[(edid, type_)]

def perk_record(formid, edid, name, entries, me):
    """A hidden, non-playable perk with entry points (layout checked against vanilla perks)."""
    subs = [('EDID', zstr(edid)), ('FULL', zstr(name)), ('DESC', zstr('')), ('DATA', bytes([0, 0, 1, 0, 1]))]
    frags = [e for e in entries if e['func'] == 'activate']
    if frags:
        # 0.31.0 (Stage 6a): an activate entry's script, laid out as vanilla DA11Cannibalism's: the fragment
        # script, then fragments version 2, the file name, the count, and per fragment index, 0, 1, script, name.
        assert len(frags) == 1 and entries[0] is frags[0], edid   # its fragment index is 0
        name_ = bonuses.NAMIRA_FRAGMENT
        vm = struct.pack('<hhH', 5, 2, 1) + script(name_, [])
        vm += struct.pack('<b', 2) + wstr(name_) + struct.pack('<H', 1)
        vm += struct.pack('<HHB', 0, 0, 1) + wstr(name_) + wstr('Fragment_0')
        subs.insert(1, ('VMAD', vm))
    for e in entries:
        ep, tabs = bonuses.EP[e['ep']]
        func = bonuses.FUNC[e['func']]
        subs += [('PRKE', bytes([2, 0, e.get('prio', 0)])), ('DATA', bytes([ep, func, tabs]))]
        for t, conds in enumerate(e['tabs']):
            if conds:
                assert t < tabs, (edid, e['ep'], t)
                subs.append(('PRKC', struct.pack('<b', t)))
                subs += [('CTDA', ctda(cnd)) for cnd in conds]
        if e['func'] == 'spell':
            subs += [('EPFT', bytes([5])), ('EPFD', struct.pack('<I', me | HIT_SPELL_ID[e['value']]))]
        elif e['func'] == 'activate':   # the button: text, then flags 0 (adds a choice, keeps the default one)
            subs += [('EPFT', bytes([4])), ('EPF2', zstr(e['value'])), ('EPF3', struct.pack('<I', 0))]
        elif e['func'] == 'add_av':     # (actor value, multiplier), as vanilla AlchemySkillBoosts writes it
            subs += [('EPFT', bytes([2])), ('EPFD', struct.pack('<ff', float(e['value'][0]), float(e['value'][1])))]
        else:
            subs += [('EPFT', bytes([1])), ('EPFD', struct.pack('<f', e['value']))]
        subs.append(('PRKF', b''))
    return record('PERK', formid, subs)

# ---- Stage 2 leftovers: summoned actors, powers, Drain Knowledge -------------------------------
# NPC_ template flags ("use template for ..."): the copies keep what they don't override.
TPL_STATS, TPL_FACTIONS, TPL_AI_DATA, TPL_AI_PACKS, TPL_BASE_DATA, TPL_INVENTORY, TPL_SCRIPT = \
    0x2, 0x4, 0x10, 0x20, 0x80, 0x100, 0x200
ACBS_RESPAWN, ACBS_PC_LEVEL_MULT = 0x8, 0x80
# Talos' ghost (Rusted-1, 2026-12-06): the player's Ancient Nord set. Vanilla has no Ancient Nord shield
# (draugr carry iron ones), so Rusted-1 picked the Banded Iron Shield.
TALOS_GHOST_OUTFIT = ['ArmorDraugrHelmet', 'ArmorDraugrCuirass', 'ArmorDraugrGauntlets', 'ArmorDraugrBoots',
                      'ArmorIronBandedShield']
TALOS_GHOST_WEAPON = 'DraugrSword'   # Ancient Nord Sword
SUMMON_FOLLOW_PACKAGE = 'HowlSummonedWolfFollowPlayer'   # vanilla: Howl of the Pack's wolves follow the player

TPL_SPELLS = 0x8

def gate_records(me):
    """Build 4d (0.20.1): the Minor Oblivion Gate, an activator with the conjuration hand's ball as its
    model and WAY_MinorGate, which sends out the daedra on its own timer. Returns (ACTI bytes, count)."""
    fid = lambda e: me | formids.get(IDS, e)
    props = [prop_object('Story', me | ID_CREATOR, alias=0), prop_object('PlayerRef', PLAYER_REF),
             prop_object('SummonFX', skyrim_id('SummonTargetFXActivator')),
             prop_object_array('GateDremora', [fid('WAY_GateDremora%d' % (i + 1)) for i in range(len(bonuses.GATE_DREMORA))]),
             prop_int_array('GateDremoraLevel', [_sk_level(e) for e in bonuses.GATE_DREMORA]),
             prop_object_array('GateAtronach', [fid('WAY_GateAtronach%d' % (i + 1)) for i in range(len(bonuses.GATE_ATRONACH))]),
             prop_int_array('GateAtronachLevel', [_sk_level(e) for e in bonuses.GATE_ATRONACH])]
    props += [prop_int('Gate' + k, v) for k, v in bonuses.GATE_SPAWN.items()]
    acti = record('ACTI', fid('WAY_MinorGate'), [
        ('EDID', zstr('WAY_MinorGate')), ('VMAD', vmad([script('WAY_MinorGate', props)])),
        ('OBND', struct.pack('<6h', -20, -20, -20, 20, 20, 20)),   # no name: nothing to activate
        ('MODL', zstr(bonuses.GATE_MODEL)), ('FNAM', struct.pack('<H', 0))])
    return acti, 1

BREACH_IDS = (['WAY_FxBreachBeam', 'WAY_SpBreachBeam', 'WAY_FxBreachRing', 'WAY_SpBreachRing']
              + ['WAY_BreachGate' + k for k in bonuses.BREACH_LOOKS]
              + ['WAY_BreachBeamSource', 'WAY_BreachFireRing', 'WAY_BreachPortal'])

def breach_records(me):
    """Build 4f (0.23.0): Breach of Oblivion. The beam (a concentration fire spell shot along a dragon's fire
    stream), the fire ring's burn (Target Actor, so Spell.Cast reaches the enemy), the gates (one per look in
    bonuses.BREACH_LOOKS: The Cause's, s6o6t's and Gates Remade's, each used only when its plugin is loaded, and
    the Minor Gate's ball, always there), each an activator with WAY_Breach and its own look's numbers, the
    beam's invisible source, the ring's fire (vanilla Flame Cloak's model on its own) and the portal ball for
    the gates that are only a frame. Returns ({group: bytes}, record count, WAY_ChainAuras props)."""
    fid = lambda e: me | formids.get(IDS, e)
    B = bonuses.BREACH
    out = {'MGEF': b'', 'SPEL': b'', 'ACTI': b'', 'MSTT': b''}
    proj = _sk_by_id(bonuses.BREACH_BEAM_PROJECTILE, 'PROJ')
    assert proj.edid == 'DragonFireProjectile02', proj.edid
    beam = named_effect(fid('WAY_FxBreachBeam'), 'FireDamageConcAimed', 'WAY_FxBreachBeam', 'Breach Fire', '',
                        projectile=bonuses.BREACH_BEAM_PROJECTILE, keep_vmad=False)
    ring = named_effect(fid('WAY_FxBreachRing'), 'FireDamageFFAimed', 'WAY_FxBreachRing', 'Fire Cloak', '', cast=1,
                        delivery=DELIVERY_TARGET_ACTOR, keep_vmad=False)
    out['MGEF'] = beam + ring
    sp_beam = struct.pack('<IIIfIIffI', 0, 1, SPELL_TYPE['spell'], 0.0, CAST_CONCENTRATION, DELIVERY_AIMED, 0.0, 0.0, 0)
    sp_ring = struct.pack('<IIIfIIffI', 0, 1, SPELL_TYPE['spell'], 0.0, 1, DELIVERY_TARGET_ACTOR, 0.0, 0.0, 0)
    out['SPEL'] = (record('SPEL', fid('WAY_SpBreachBeam'), [
                       ('EDID', zstr('WAY_SpBreachBeam')), ('OBND', bytes(12)), ('FULL', zstr('Breach Fire')),
                       ('SPIT', sp_beam), ('EFID', struct.pack('<I', fid('WAY_FxBreachBeam'))),
                       ('EFIT', struct.pack('<fII', float(bonuses.BREACH_BEAM_PER_SECOND), 0, 0))]) +
                   record('SPEL', fid('WAY_SpBreachRing'), [
                       ('EDID', zstr('WAY_SpBreachRing')), ('OBND', bytes(12)), ('FULL', zstr('Fire Cloak')),
                       ('SPIT', sp_ring), ('EFID', struct.pack('<I', fid('WAY_FxBreachRing'))),
                       ('EFIT', struct.pack('<fII', float(bonuses.BREACH_RING_PER_SECOND), 0, 1))]))
    props = [prop_object('Story', me | ID_CREATOR, alias=0), prop_object('PlayerRef', PLAYER_REF),
             prop_object('SummonFX', skyrim_id('SummonTargetFXActivator')),
             prop_object_array('GateDremora', [fid('WAY_GateDremora%d' % (i + 1)) for i in range(len(bonuses.GATE_DREMORA))]),
             prop_int_array('GateDremoraLevel', [_sk_level(e) for e in bonuses.GATE_DREMORA]),
             prop_object_array('GateAtronach', [fid('WAY_GateAtronach%d' % (i + 1)) for i in range(len(bonuses.GATE_ATRONACH))]),
             prop_int_array('GateAtronachLevel', [_sk_level(e) for e in bonuses.GATE_ATRONACH]),
             prop_object('BreachLord', fid('WAY_BreachDremoraLord')),
             prop_object('BeamSpell', fid('WAY_SpBreachBeam')), prop_object('RingSpell', fid('WAY_SpBreachRing')),
             prop_object('BeamSource', fid('WAY_BreachBeamSource')), prop_object('FireRing', fid('WAY_BreachFireRing')),
             prop_object('Portal', fid('WAY_BreachPortal'))]
    props += [prop_int('Breach' + k, v) for k, v in B.items() if k not in ('Max', 'Meters')]
    for i, (look, (plugin, name, model, scale, lift, beam_h, ring_h, ring_scale, solid, portal_h, portal_scale))             in enumerate(bonuses.BREACH_LOOKS.items()):
        edid = 'WAY_BreachGate' + look
        mine = [prop_int('LookIndex', i), prop_int('IsCause', 1 if look in ('Cause', 'CauseSeeThrough') else 0), prop_int('Solid', solid),
                prop_int('ScalePct', scale), prop_int('Lift', lift), prop_int('BeamHeight', beam_h),
                prop_int('RingHeight', ring_h), prop_int('RingScalePct', ring_scale), prop_int('PortalHeight', portal_h),
                prop_int('PortalScalePct', portal_scale)]
        out['ACTI'] += record('ACTI', fid(edid), [
            ('EDID', zstr(edid)), ('VMAD', vmad([script('WAY_Breach', props + mine)])),
            ('OBND', struct.pack('<6h', -20, -20, -20, 20, 20, 20)),   # no name: nothing to activate
            ('MODL', zstr(model)), ('FNAM', struct.pack('<H', 0))])
    out['ACTI'] += record('ACTI', fid('WAY_BreachBeamSource'), [
        ('EDID', zstr('WAY_BreachBeamSource')), ('OBND', struct.pack('<6h', -4, -4, -4, 4, 4, 4)),
        ('MODL', zstr(bonuses.BREACH_BEAM_SOURCE_MODEL)), ('FNAM', struct.pack('<H', 0))])
    # 0.23.1: the portal in the opening of a gate model that is only a frame (the Minor Gate's ball, no script)
    out['ACTI'] += record('ACTI', fid('WAY_BreachPortal'), [
        ('EDID', zstr('WAY_BreachPortal')), ('OBND', struct.pack('<6h', -20, -20, -20, 20, 20, 20)),
        ('MODL', zstr(bonuses.GATE_MODEL)), ('FNAM', struct.pack('<H', 0))])
    out['MSTT'] = record('MSTT', fid('WAY_BreachFireRing'), [
        ('EDID', zstr('WAY_BreachFireRing')), ('OBND', struct.pack('<6h', -110, -110, -110, 110, 110, 110)),
        ('MODL', zstr(bonuses.BREACH_RING_MODEL)), ('DATA', b'\x00')])
    chain_props = [prop_object('BreachPower', fid('WAY_PowerBreachOfOblivion')),
                   prop_int('BreachMeters', B['Meters']), prop_int('BreachMax', B['Max']),
                   prop_int_array('BreachMaxChoices', bonuses.BREACH_MAX_CHOICES)]
    return out, len(BREACH_IDS), chain_props

_SKP = {}
def _sk_by_id(formid, type_):
    """A Skyrim.esm record by FormID (0.21.0)."""
    if type_ not in _SKP:
        _SKP[type_] = {r.formid: r for r in Plugin(os.path.join(DATA, 'Skyrim.esm'), types={type_}).records}
    return _SKP[type_][formid]

ARMOR_NON_PLAYABLE = 0x4
# 0.21.2: vanilla armor meshes with the left-foot bone renamed for the skeleton rig (Tools/skeleton_meshes.py)
SKELETON_MESHES = json.load(open(os.path.join(ROOT, 'Tools', 'skeleton_meshes.json')))     if os.path.exists(os.path.join(ROOT, 'Tools', 'skeleton_meshes.json')) else {}

def _armature_races(aa):
    """An armature's race and its additional races."""
    return [struct.unpack('<I', aa.get('RNAM'))[0]] + [struct.unpack('<I', d)[0] for s, d in aa.subs if s == 'MODL' and len(d) == 4]

def follow_package(formid, edid, near, far):
    """0.21.2: a copy of vanilla's summoned-wolf follow package (follow the player) with its own distance:
    its two Float parameters are the follow distance's minimum and maximum (300 / 500 in vanilla)."""
    t = _sk_record(SUMMON_FOLLOW_PACKAGE, 'PACK')
    subs, floats, last = [], 0, None
    for s, d in t.subs:
        if s == 'EDID':
            d = zstr(edid)
        elif s == 'CNAM' and last == b'Float\0':
            assert floats < 2, edid
            d = struct.pack('<f', float((near, far)[floats]))
            floats += 1
        if s == 'ANAM':
            last = d
        subs.append((s, d))
    assert floats == 2, edid
    return record('PACK', formid, subs, flags=t.flags, version=_form_version(t))

def _form_version(r):
    """A record's form version (record header, u16 at 20)."""
    return struct.unpack_from('<H', r.raw_header, 20)[0]

def army_records(me):
    """Builds 4e-1 (0.21.0) and 4e-2 (0.22.0): Summon the Legion and Summon the Swarm. Fitted armor (copies
    of each piece's human armature, made for SkeletonRace, which vanilla armor doesn't fit; and
    non-playable copies of the armor that use them; shared by both armies), each kind's outfit, follow
    package and soldier, the commanders' auras and WAY_Army's properties.
    Returns ({group: bytes}, record count, WAY_Army props)."""
    fid = lambda e: me | formids.get(IDS, e)
    skeleton, default_race = skyrim_id('SkeletonRace'), skyrim_id('DefaultRace')
    out = {k: b'' for k in ('ARMA', 'ARMO', 'OTFT', 'NPC_', 'MGEF', 'SPEL', 'PERK', 'PACK')}
    count = 0
    fitted = {}
    props = [prop_object('Story', me | ID_CREATOR, alias=0), prop_object('PlayerRef', PLAYER_REF),
             prop_object('SummonFX', skyrim_id('SummonTargetFXActivator')),
             prop_object('RallyPower', fid('WAY_PowerRallyTheLegion')),
             prop_object('ActorTypeDragon', skyrim_id('ActorTypeDragon')),
             prop_object('BossRefType', skyrim_id('Boss')),                         # 0.22.1: the DLL's boss test
             prop_object('DragonPriestRace', skyrim_id('DragonPriestRace'))]
    for army, a_ in bonuses.ARMIES.items():
        for kind, (n, name, style, outfit, items, spells, magicka) in a_['units'].items():
            for a in outfit:
                if a in fitted:
                    continue
                t = _sk_record(a, 'ARMO')
                assert t, a
                aas = [_sk_by_id(struct.unpack('<I', d)[0], 'ARMA') for s, d in t.subs if s == 'MODL' and len(d) == 4]
                # 0.21.2: the human armature (vanilla lists the Khajiit or Argonian one first for some helmets)
                aa = next((x for x in aas if struct.unpack('<I', x.get('RNAM'))[0] == default_race), aas[0])
                if skeleton in _armature_races(aa):
                    fitted[a] = skyrim_id(a)                # vanilla made it for skeletons too: use it as it is
                    continue
                aa_edid = 'WAY_SkAA_' + aa.edid
                subs = []
                for s, d in aa.subs:
                    if s == 'EDID':
                        d = zstr(aa_edid)
                    elif s == 'RNAM':
                        d = struct.pack('<I', skeleton)
                    elif s == 'MODL' and len(d) == 4:
                        continue                            # no other races: it's the skeletons' own
                    elif s == 'MOD2' and d.split(b'\0')[0].decode() in SKELETON_MESHES:
                        # 0.21.2: the copy with the skeleton rig's left-foot bone (Tools/skeleton_meshes.py)
                        d = zstr(SKELETON_MESHES[d.split(b'\0')[0].decode()])
                    subs.append((s, d))
                # 0.21.1: keep vanilla's form version (39/40 for these): the model and texture data is read by
                # it, and calling it 44 crashed the game while loading the mesh
                out['ARMA'] += record('ARMA', fid(aa_edid), subs, flags=aa.flags, version=_form_version(aa))
                edid, subs, first = 'WAY_Sk_' + a, [], True
                for s, d in t.subs:
                    if s == 'EDID':
                        d = zstr(edid)
                    elif s in ('FULL', 'DESC'):
                        continue                            # vanilla's are localized-string IDs
                    elif s == 'MODL' and len(d) == 4:
                        if not first:
                            continue                        # other races' helmets
                        first, d = False, struct.pack('<I', fid(aa_edid))   # the one armature: ours
                    subs.append((s, d))
                for s, d in subs:
                    if s in ('RNAM', 'ETYP', 'KWDA', 'BIDS', 'BAMT', 'YNAM', 'ZNAM') and len(d) >= 4:
                        assert d[3] == 0, (edid, s)
                out['ARMO'] += record('ARMO', fid(edid), subs, flags=t.flags | ARMOR_NON_PLAYABLE, version=_form_version(t))
                fitted[a] = fid(edid)
                count += 2
            otft = 'WAY_%sOutfit%s' % (army, kind)
            out['OTFT'] += record('OTFT', fid(otft), [('EDID', zstr(otft)),
                                                      ('INAM', b''.join(struct.pack('<I', fitted[a]) for a in outfit))])
            blob = script('WAY_SummonedActor', [prop_object('SummonFX', skyrim_id('SummonTargetFXActivator')),
                                                prop_float('Lifetime', a_['lifetime'])])
            near, far = a_['follow'][kind]
            pack = 'WAY_%sFollow%s' % (army, kind)
            out['PACK'] += follow_package(fid(pack), pack, near, far)
            out['NPC_'] += summon_npc(fid('WAY_' + army + kind), bonuses.LEGION_TEMPLATE, 'WAY_' + army + kind, name,
                                      me | POWER_ID['WAY_SummonFaction'], blob, pc_level=True, outfit=fid(otft),
                                      items=[(skyrim_id(i), c) for i, c in items],
                                      spells=[fid('WAY_Ab%sAura' % army) if s == 'aura' else skyrim_id(s) for s in spells],
                                      combat_style=skyrim_id(style), magicka=magicka,
                                      aggression=a_['aggression'], package=fid(pack))
            count += 3
        # WAY_Army: one entry per soldier, in wave order
        unit, role, wave, sx, sy, squad = [], [], [], [], [], []
        for kind, (n, *_rest) in a_['units'].items():
            for slot in a_['slots'][kind]:
                x, y = slot[:2]
                unit.append(fid('WAY_' + army + kind)); role.append(a_['role'][kind])
                wave.append(slot[2] if len(slot) > 2 else a_['wave'][kind]); squad.append(slot[3] if len(slot) > 3 else -1)
                sx.append(x); sy.append(y)
        order = sorted(range(len(unit)), key=lambda i: wave[i])
        assert len(unit) <= 32, army                    # WAY_Army's unit array
        props += [prop_object_array(army + 'Unit', [unit[i] for i in order]),
                  prop_int_array(army + 'Role', [role[i] for i in order]), prop_int_array(army + 'Wave', [wave[i] for i in order]),
                  prop_int_array(army + 'X', [sx[i] for i in order]), prop_int_array(army + 'Y', [sy[i] for i in order])]
        if army == 'Swarm':
            props += [prop_int_array('SwarmSquad', [squad[i] for i in order])]
        props += [(prop_float if isinstance(v, float) else prop_int)(army + k, v) for k, v in a_['nums'].items()]
        props += [prop_int_array(army + 'HealthPct', a_['health'])]                       # 0.21.2
        props += [prop_int(army + 'Skill' + k, v) for k, v in a_['skill'].items()]
    # the Legion commander's aura: like vanilla Flame Cloak, applied to everyone within 20 m who isn't hostile to you
    out['PERK'] += perk_record(fid('WAY_Perk_LegionAura'), 'WAY_Perk_LegionAura', 'Legion Commander',
                               bonuses.LEGION_AURA_ENTRIES, me)
    out['MGEF'] += helper_effect(fid('WAY_FxLegionAura'), 'WAY_FxLegionAura', ARCHETYPE_SCRIPT, -1, CAST_CONCENTRATION,
                                 DELIVERY_AIMED, ['hide', 'no_area', 'no_duration', 'no_hit_event'],
                                 conds=[ctda(bonuses.c('IsHostileToActor', PLAYER_REF, '==', 0))],
                                 perk=fid('WAY_Perk_LegionAura'))
    # 0.22.0: the Swarm commander's aura: +10% movement speed (SpeedMult, with the carry-weight nudge that
    # makes a speed change apply at once) for everyone within 35 m who isn't hostile to you. Its +10% attack
    # speed is the DLL's (WAY_Army sends WAY_Native.SetArmyHaste).
    allies = [ctda(bonuses.c('IsHostileToActor', PLAYER_REF, '==', 0))]
    out['MGEF'] += helper_effect(fid('WAY_FxSwarmSpeed'), 'WAY_FxSwarmSpeed', 0, AV_SPEED, CAST_CONCENTRATION,
                                 DELIVERY_AIMED, ['hide', 'recover', 'no_area', 'no_duration', 'no_hit_event'], conds=allies)
    out['MGEF'] += helper_effect(fid('WAY_FxSwarmNudge'), 'WAY_FxSwarmNudge', ARCHETYPE_PEAK, AV_CARRY, CAST_CONCENTRATION,
                                 DELIVERY_AIMED, ['hide', 'recover', 'no_area', 'no_duration', 'no_hit_event'], conds=allies)
    for army, eff in (('Legion', [('WAY_FxLegionAura', 0.0)]),
                      ('Swarm', [('WAY_FxSwarmSpeed', float(bonuses.SWARM['AuraPct'])), ('WAY_FxSwarmNudge', 0.1)])):
        meters = bonuses.LEGION_AURA['Meters'] if army == 'Legion' else bonuses.SWARM['AuraMeters']
        out['MGEF'] += helper_effect(fid('WAY_FxCloak' + army), 'WAY_FxCloak' + army, ARCHETYPE_CLOAK, -1, CAST_CONSTANT,
                                     DELIVERY_SELF, ['hide', 'no_duration', 'no_area', 'no_death_dispel'],
                                     assoc=fid('WAY_Sp%sAura' % army))
        sp = struct.pack('<IIIfIIffI', 0, 1, 0, 0.0, CAST_CONCENTRATION, DELIVERY_AIMED, 0.0, 0.0, 0)
        subs = [('EDID', zstr('WAY_Sp%sAura' % army)), ('OBND', bytes(12)), ('FULL', zstr('WAY_Sp%sAura' % army)), ('SPIT', sp)]
        for e, mag in eff:
            subs += [('EFID', struct.pack('<I', fid(e))), ('EFIT', struct.pack('<fII', mag, 0, 1))]
        out['SPEL'] += record('SPEL', fid('WAY_Sp%sAura' % army), subs)
        ab = struct.pack('<IIIfIIffI', 0, 0, 4, 0.0, 0, 0, 0.0, 0.0, 0)   # an ability: constant, self
        out['SPEL'] += record('SPEL', fid('WAY_Ab%sAura' % army), [
            ('EDID', zstr('WAY_Ab%sAura' % army)), ('OBND', bytes(12)), ('FULL', zstr("Commander's Aura")),
            ('MDOB', struct.pack('<I', SPELL_MENU_OBJ)), ('ETYP', struct.pack('<I', SPELL_EQUIP_TYPE)), ('DESC', zstr('')),
            ('SPIT', ab), ('EFID', struct.pack('<I', fid('WAY_FxCloak' + army))),
            ('EFIT', struct.pack('<fII', float(bonuses.feet(meters)), 0, 0))])
    count += 5 + 5                                 # Legion: PERK, 2 MGEF, 2 SPEL; Swarm: 3 MGEF, 2 SPEL
    return out, count, props

def _sk_level(edid):
    """A vanilla actor's fixed level (ACBS, 0.20.0)."""
    return struct.unpack_from('<h', _sk_record(edid, 'NPC_').get('ACBS'), 8)[0]

def _item(i):
    """An inventory entry: a Skyrim.esm editor id, or (FormID or editor id, count). 0.21.0."""
    x, n = i if isinstance(i, tuple) else (i, 1)
    return struct.pack('<Ii', skyrim_id(x) if isinstance(x, str) else x, n)

def summon_npc(formid, src_edid, edid, name, faction, script_blob, tpl_clear=0, pc_level=False,
               outfit=None, items=(), spells=(), combat_style=None, magicka=0, aggression=0, package=None):
    """A copy of a vanilla actor that fights for the player, like vanilla HowlSummonWolf: the mod's
    summon faction (allied to the player), unaggressive but helps allies, follows the player
    (Howl's follow package), no respawn, and WAY_SummonedActor attached (30 s, then banished)."""
    t = _sk_record(src_edid, 'NPC_')
    assert t, src_edid
    pack = package or skyrim_id(SUMMON_FOLLOW_PACKAGE)   # 0.21.2: the Legion's own follow packages
    subs, did_faction, did_items, did_spells = [], False, False, False
    has_snam = any(sig == 'SNAM' for sig, _ in t.subs)
    has_spct = any(sig == 'SPCT' for sig, _ in t.subs)
    has_doft = any(sig == 'DOFT' for sig, _ in t.subs)
    if spells:
        tpl_clear |= TPL_SPELLS                         # 0.17.0: its own spell list (abilities we add)
    for sig, d in t.subs:
        if sig == 'EDID':
            subs += [('EDID', zstr(edid)), ('VMAD', vmad([script_blob]))]
            continue
        if sig == 'VMAD' or sig in ('SHRT', 'FULL', 'PKID'):
            continue                                    # our script / our name / our package instead
        if sig == 'ACBS':
            # ACBS (24 bytes, checked against vanilla): flags u32 @0, magicka/stamina offsets @4/@6,
            # level @8, calc min @10, calc max @12, speed @14, disposition @16, template flags @18.
            d = bytearray(d)
            flags, tpl = struct.unpack_from('<I', d, 0)[0], struct.unpack_from('<H', d, 18)[0]
            flags &= ~ACBS_RESPAWN
            if pc_level:                                # level = player's level x 1.000, between 1 and 81
                flags |= ACBS_PC_LEVEL_MULT
                struct.pack_into('<hHH', d, 8, 1000, 1, 81)
            if magicka:                                 # 0.21.0: the Legion's mages (Magicka offset)
                struct.pack_into('<h', d, 4, magicka)
            struct.pack_into('<I', d, 0, flags)
            struct.pack_into('<H', d, 18, tpl & ~(TPL_FACTIONS | TPL_AI_DATA | TPL_AI_PACKS | TPL_SCRIPT | tpl_clear))
            d = bytes(d)
            if not has_snam:                            # a leveled template with no factions of its own
                subs += [('ACBS', d), ('SNAM', struct.pack('<IB3x', faction, 0))]
                did_faction = True
                continue
        if sig == 'SNAM':
            if not did_faction:
                subs.append(('SNAM', struct.pack('<IB3x', faction, 0)))
                did_faction = True
            continue
        if sig in ('COCT', 'CNTO') and items:
            if not did_items:
                subs.append(('COCT', struct.pack('<I', len(items))))
                subs += [('CNTO', _item(i)) for i in items]
                did_items = True
            continue
        if sig == 'SPCT' and spells:
            subs += [('SPCT', struct.pack('<I', struct.unpack('<I', d)[0] + len(spells)))]
            subs += [('SPLO', struct.pack('<I', x)) for x in spells]
            did_spells = True
            continue
        if sig == 'RNAM' and spells and not has_spct:
            subs += [('RNAM', d), ('SPCT', struct.pack('<I', len(spells)))] + [('SPLO', struct.pack('<I', x)) for x in spells]
            did_spells = True
            continue
        if sig == 'AIDT':
            if items and not did_items:
                subs.append(('COCT', struct.pack('<I', len(items))))
                subs += [('CNTO', _item(i)) for i in items]
                did_items = True
            d = bytearray(d)
            d[0], d[1], d[5] = aggression, 4, 1         # unaggressive (the Legion: aggressive), foolhardy, helps allies
            subs += [('AIDT', bytes(d)), ('PKID', struct.pack('<I', pack))]
            continue
        if sig == 'CNAM':
            subs += [('CNAM', d), ('FULL', zstr(name))]
            continue
        if sig == 'DOFT' and outfit:
            d = struct.pack('<I', outfit)
        if sig == 'ZNAM' and combat_style:              # 0.21.0: the Legion's combat styles
            d = struct.pack('<I', combat_style)
        if sig == 'DPLT' and outfit and not has_doft:   # NPC_ order: ... CSCR, DOFT, SOFT, DPLT
            subs.append(('DOFT', struct.pack('<I', outfit)))
            has_doft = did_outfit = True
        subs.append((sig, d))
    assert did_faction and (did_items or not items) and (did_spells or not spells), edid
    assert not outfit or any(sig == 'DOFT' for sig, _ in subs), edid
    assert not combat_style or any(sig == 'ZNAM' for sig, _ in subs), edid
    for sig, d in subs:                                  # every reference must point at Skyrim.esm or us
        if sig in ('SNAM', 'PKID', 'DOFT', 'TPLT', 'CNTO', 'CNAM', 'RNAM', 'ZNAM', 'SPLO') and len(d) >= 4:
            assert d[3] in (0, 1), (edid, sig)
    return record('NPC_', formid, subs)

def named_effect(formid, template, edid, name, desc, archetype=None, av=None, skill=None, min_skill=None,
                 flags_on=(), flags_off=(), cast=None, delivery=None, scripts=(), keep_vmad=True, drop=(),
                 keywords=None, resist=None, projectile=None):
    """A visible magic effect copied from a vanilla one, with our name, text and (optionally) changed
    archetype, actor value, magic skill, minimum skill level, flags, projectile (0.23.0) and attached
    scripts. Our scripts are added after the template's own (e.g. vanilla's absorb visuals script)."""
    t = _sk_record(template, 'MGEF')
    assert t, template
    subs = []
    for sig, d in t.subs:
        if sig in drop:
            continue
        if keywords is not None and sig in ('KSIZ', 'KWDA'):
            if sig == 'KSIZ' and keywords:
                subs.append(('KSIZ', struct.pack('<I', len(keywords))))
                subs.append(('KWDA', struct.pack('<%dI' % len(keywords), *[skyrim_id(k) for k in keywords])))
            continue
        if sig == 'EDID':
            subs.append(('EDID', zstr(edid)))
            old = t.get('VMAD') if keep_vmad else None
            if old or scripts:
                if old:
                    ver, objfmt, n = struct.unpack_from('<hhH', old, 0)
                    assert objfmt == 2, template
                    blob = struct.pack('<hhH', 5, 2, n + len(scripts)) + old[6:] + b''.join(scripts)
                else:
                    blob = vmad(list(scripts))
                subs.append(('VMAD', blob))
            continue
        if sig == 'VMAD':
            continue
        if sig == 'FULL':
            d = zstr(name)
        elif sig == 'DNAM':
            d = zstr(desc)
        elif sig == 'DATA':
            d = bytearray(d)
            fl = struct.unpack_from('<I', d, 0)[0]
            for f in flags_on:
                fl |= MGEF_FLAG[f]
            for f in flags_off:
                fl &= ~MGEF_FLAG[f]
            struct.pack_into('<I', d, 0, fl)
            if skill is not None:
                struct.pack_into('<i', d, 0xC, skill)
            if resist is not None:
                struct.pack_into('<i', d, 0x10, resist)
            if min_skill is not None:
                struct.pack_into('<I', d, 0x28, min_skill)
            if archetype is not None:
                struct.pack_into('<I', d, 0x40, archetype)
            if av is not None:
                struct.pack_into('<i', d, 0x44, av)
            if cast is not None:
                struct.pack_into('<I', d, 0x50, cast)
            if delivery is not None:
                struct.pack_into('<I', d, 0x54, delivery)
            if projectile is not None:
                struct.pack_into('<I', d, 0x48, projectile)
            struct.pack_into('<I', d, MGEF_PERK_OFFSET, 0)
            d = bytes(d)
        subs.append((sig, d))
    return record('MGEF', formid, subs)

SPELL_TYPE = {'spell': 0, 'greater': 2, 'lesser': 3}
POWER_EQUIP_TYPE = 0x00025BEE    # ETYP vanilla powers use (PowerNordBattleCry, PowerKhajiitNightEye)
EITHER_HAND = 0x00013F44         # ETYP of hand spells (Flames)
HAND_SPELL_MENU_OBJ = 0x00109AC2 # MDOB of vanilla Alteration spells (Stoneflesh)
AV_HEALTH, AV_ALTERATION = 24, 18

def power_records(me):
    """(MGEF bytes, SPEL bytes, NPC_ bytes, OTFT bytes, FACT bytes) for Docs/Stage2_Powers_Spec.md."""
    P = {k: me | v for k, v in POWER_ID.items()}
    cid = me | ID_CREATOR
    story = prop_object('Story', cid, alias=0)
    # Faction of everything the mod summons: allied to the player (like a follower's).
    fact = record('FACT', P['WAY_SummonFaction'], [
        ('EDID', zstr('WAY_SummonFaction')),
        ('XNAM', struct.pack('<IiI', skyrim_id('PlayerFaction'), 0, 2)),       # 2 = Ally
        ('XNAM', struct.pack('<IiI', skyrim_id('PlayerFollowerFaction'), 0, 2)),
        ('XNAM', struct.pack('<IiI', P['WAY_SummonFaction'], 0, 2)),
        ('DATA', struct.pack('<I', 1)), ('CRVA', bytes.fromhex('01010000000000000000000000000000'))])
    fx = skyrim_id('SummonTargetFXActivator')
    def actor_script(ghost):
        props = [prop_object('SummonFX', fx), prop_float('Lifetime', float(bonuses.SUMMON_SECONDS))]
        if ghost:
            props.append(prop_object('GhostShader', skyrim_id('GhostFXShader')))
        return script('WAY_SummonedActor', props)
    outfit = record('OTFT', P['WAY_TalosGhostOutfit'], [
        ('EDID', zstr('WAY_TalosGhostOutfit')),
        ('INAM', b''.join(struct.pack('<I', skyrim_id(e)) for e in TALOS_GHOST_OUTFIT))])
    npcs = (summon_npc(P['WAY_SummonSpider'], 'EncFrostbiteSpider', 'WAY_SummonSpider', 'Frostbite Spider',
                       P['WAY_SummonFaction'], actor_script(False)) +
            summon_npc(P['WAY_SummonSkeleton'], 'dunSummonedSkeleton01Melee1HShield', 'WAY_SummonSkeleton',
                       'Skeleton', P['WAY_SummonFaction'], actor_script(False)) +
            # A Nord man (the bandit template's own race and sex) whose level follows the player's,
            # in Ancient Nord armor with an Ancient Nord sword and a banded iron shield, and the ghost look.
            summon_npc(P['WAY_TalosGhost'], 'EncBandit01Melee1HNordM', 'WAY_TalosGhost', 'Nord Ghost Warrior',
                       P['WAY_SummonFaction'], actor_script(True), tpl_clear=TPL_STATS | TPL_BASE_DATA | TPL_INVENTORY,
                       pc_level=True, outfit=P['WAY_TalosGhostOutfit'], items=[TALOS_GHOST_WEAPON]))
    # Powers: a script effect that asks WAY_PlayerAlias to place the summons.
    def power_effect(edid, name, desc, which):
        return named_effect(P[edid], 'NN01PerkEffect', edid, name, desc, archetype=ARCHETYPE_SCRIPT, av=-1,
                            flags_on=('no_magnitude', 'no_area', 'no_duration'), cast=1, delivery=DELIVERY_SELF,
                            scripts=[script('WAY_PowerEffect', [story, prop_int('Power', which)])])
    pw = bonuses.POWERS
    mgef = power_effect('WAY_FxSpiderCall', pw['creature_spider_daedra'][1], pw['creature_spider_daedra'][3], 1)
    mgef += power_effect('WAY_FxRaiseBones', pw['creature_lich'][1], pw['creature_lich'][3], 2)
    D = bonuses.DRAIN_KNOWLEDGE
    drain_script = script('WAY_DrainKnowledgeEffect', [
        story, prop_object('PlayerRef', PLAYER_REF), prop_object('ActorTypeUndead', skyrim_id('ActorTypeUndead')),
        prop_object('ActorTypeDwarven', skyrim_id('ActorTypeDwarven')),
        prop_float('Every', float(D['every'])), prop_float('XpPercent', float(D['xp_pct']))])
    # Vanilla Absorb Health's beam and visuals, as a plain Health damage effect in Alteration (Apprentice).
    mgef += named_effect(P['WAY_FxDrainKnowledge'], 'AbsorbHealthConcAimed', 'WAY_FxDrainKnowledge',
                         pw['daedric_hermaeus_mora'][1], pw['daedric_hermaeus_mora'][3],
                         archetype=0, av=AV_HEALTH, skill=AV_ALTERATION, min_skill=25, scripts=[drain_script],
                         drop=('CTDA',))   # damage hits anything; only the XP needs a living target (script)
    def spell(edid, name, kind, effect, magnitude, cost=0, cast=1, delivery=DELIVERY_SELF, duration=0,
              charge=0.0, perk=0, etyp=POWER_EQUIP_TYPE, mdob=SPELL_MENU_OBJ):
        flags = 1 if kind == 'spell' else 0             # 1 = manual cost (the design's 5 Magicka per second)
        sp = struct.pack('<IIIfIIffI', cost, flags, SPELL_TYPE[kind], charge, cast, delivery, 0.0, 0.0, perk)
        return record('SPEL', P[edid], [
            ('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)), ('MDOB', struct.pack('<I', mdob)),
            ('ETYP', struct.pack('<I', etyp)), ('DESC', zstr('')), ('SPIT', sp),
            ('EFID', struct.pack('<I', P[effect])), ('EFIT', struct.pack('<fII', magnitude, 0, duration))])
    spel = spell('WAY_PowerSpiderCall', pw['creature_spider_daedra'][1], pw['creature_spider_daedra'][0], 'WAY_FxSpiderCall', 0.0)
    spel += spell('WAY_PowerRaiseBones', pw['creature_lich'][1], pw['creature_lich'][0], 'WAY_FxRaiseBones', 0.0)
    spel += spell('WAY_SpellDrainKnowledge', pw['daedric_hermaeus_mora'][1], 'spell', 'WAY_FxDrainKnowledge',
                  float(D['damage']), cost=D['cost'], cast=CAST_CONCENTRATION, delivery=DELIVERY_AIMED, duration=1,
                  perk=skyrim_id('AlterationApprentice25'), etyp=EITHER_HAND, mdob=HAND_SPELL_MENU_OBJ)
    return mgef, spel, npcs, outfit, fact

# ---- Stage 3: fears (Docs/Stage3_Fears_Spec.md) ------------------------------------------------
FEAR_GLOBALS = [bonuses.UNDERGROUND_GLOBAL] + [bonuses.fight_global(f[0]) for f in bonuses.FEARS if f[5]] + \
               [bonuses.DWEMER_GLOBAL]   # injuries (0.9.0): the Dwemer trap

FEAR_GLOBALS += bonuses.CHAIN_GLOBALS   # Stage 4: the lockpicking flag (built with the fear globals)

INJURIES_BUILT = [o for o in bonuses.INJURIES if o in bonuses.B]   # the ones with an ability so far

# ---- Injuries part 2 (0.9.2): the moment parts' spells, cast on the player by WAY_PlayerAlias -----
M = bonuses.INJURY_MOMENTS
AV_CARRY = 32
AV_SPEED = 30   # SpeedMult (0.22.0: the Swarm commander's aura)
ARCHETYPE_PEAK = 34
def alch_shop_effects():
    """[(effect edid, Skyrim.esm id, weakest magnitude, seconds)]: every effect an ingredient can give
    (Skyrim.esm), at the weakest magnitude any ingredient gives it, for alch_shop_seconds - or
    instantly, for the instant ones (an ingredient gives them with no duration: Restore/Damage Health...)."""
    sk = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'INGR', 'MGEF'})
    mg = {r.formid: r for r in sk.records if r.type == 'MGEF'}
    eff = {}
    for r in sk.records:
        if r.type == 'INGR':
            for e, it in zip(r.all('EFID'), r.all('EFIT')):
                fid = struct.unpack('<I', e)[0]
                mag, _area, dur = struct.unpack('<fII', it)
                eff.setdefault(fid, []).append((mag, dur))
    out = []
    for fid in sorted(eff, key=lambda f: mg[f].edid):
        edid = mg[fid].edid
        if edid in M['alch_shop_skip']:
            continue
        archetype = struct.unpack_from('<I', mg[fid].get('DATA'), 0x40)[0]
        instant = archetype == 0 and min(d for _, d in eff[fid]) == 0
        out.append((edid, fid, min(m for m, _ in eff[fid]), 0 if instant else M['alch_shop_seconds']))
    return out

MOMENT_MGEF = ['WAY_FxBurning', 'WAY_FxShocked', 'WAY_FxNudgeTimed']
MOMENT_SPELLS = ['WAY_SpWeakStomach', 'WAY_SpForgeFire', 'WAY_SpMagicFire', 'WAY_SpAlchemyMishap']

def moment_records(me):
    """(MGEF bytes, SPEL bytes, record count, alias props) for the injuries' moment parts."""
    ids = {e: me | formids.get(IDS, e) for e in MOMENT_MGEF + MOMENT_SPELLS}
    # Fire and shock damage on yourself: vanilla Firebolt / Lightning Bolt (their burning and sparks)
    # delivered to Self, without their keywords so Augmented Flames etc. don't make them stronger.
    # A Value Modifier with a duration does <magnitude> damage per second.
    mgef = named_effect(ids['WAY_FxBurning'], 'FireDamageFFAimed', 'WAY_FxBurning', 'Burning',
                        'You are on fire.', delivery=DELIVERY_SELF, keep_vmad=False, drop=('KSIZ', 'KWDA'))
    mgef += named_effect(ids['WAY_FxShocked'], 'ShockDamageFFAimed', 'WAY_FxShocked', 'Shocked',
                         'Lightning runs through you.', delivery=DELIVERY_SELF, keep_vmad=False, drop=('KSIZ', 'KWDA'))
    # Speed changes only apply with a carry-weight change (see carry_nudge); this one lasts as long as the spell.
    mgef += helper_effect(ids['WAY_FxNudgeTimed'], 'WAY_FxNudgeTimed', ARCHETYPE_PEAK, AV_CARRY, 1, DELIVERY_SELF,
                          ('hide', 'recover', 'no_area'))
    nudge = ids['WAY_FxNudgeTimed']
    def spell(edid, effects):
        sp = struct.pack('<IIIfIIffI', 0, 1, SPELL_TYPE['spell'], 0.0, 1, DELIVERY_SELF, 0.0, 0.0, 0)
        subs = [('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(edid)),
                ('MDOB', struct.pack('<I', HAND_SPELL_MENU_OBJ)), ('ETYP', struct.pack('<I', EITHER_HAND)),
                ('DESC', zstr('')), ('SPIT', sp)]
        for fid, mag, dur in effects:
            subs += [('EFID', struct.pack('<I', fid)), ('EFIT', struct.pack('<fII', float(mag), 0, dur))]
        return record('SPEL', me | formids.get(IDS, edid), subs)
    shop = alch_shop_effects()
    spel = b''
    shop_ids = []
    for edid, fid, mag, dur in shop:
        effs = [(fid, mag, dur)]
        if edid == 'AlchDamageSpeed':
            effs.append((nudge, 0.1, dur))
        spel += spell('WAY_SpAlchShop_' + edid, effs)
        shop_ids.append(me | formids.get(IDS, 'WAY_SpAlchShop_' + edid))
    t = M['stomach_seconds']
    spel += spell('WAY_SpWeakStomach', [(skyrim_id('AlchDamageHealthDuration'), M['stomach_poison'], t),
                                        (skyrim_id('AlchDamageSpeed'), M['stomach_slow'], t),
                                        (skyrim_id('AlchDamageStaminaRate'), 100, t), (nudge, 0.1, t)])
    spel += spell('WAY_SpForgeFire', [(ids['WAY_FxBurning'],) + M['forge_burn']])
    spel += spell('WAY_SpMagicFire', [(ids['WAY_FxBurning'],) + M['magic_burn']])
    spel += spell('WAY_SpAlchemyMishap', [(skyrim_id('AlchParalysis'), 0, M['mishap_paralysis']),
                                          (ids['WAY_FxShocked'],) + M['mishap_shock']])
    props = [
        prop_string_array('InjuryKey', INJURIES_BUILT),
        prop_object_array('AlchShopSpells', shop_ids),
        prop_float('AlchShopEvery', M['alch_shop_every']),
        prop_object_array('RawFoods', [skyrim_id(x) for x in M['raw_foods']]),
        prop_object('WeakStomachSpell', ids['WAY_SpWeakStomach']),
        prop_object_array('FusCreatures', [skyrim_id(x) for x in M['fus_creatures']]),
        prop_int('FusChance', M['fus_chance']), prop_int('FusCount', M['fus_count']),
        prop_object('IronDagger', skyrim_id('IronDagger')),
        prop_int('ForgeDaggerChance', M['forge_dagger']), prop_int('ForgeFireChance', M['forge_fire']),
        prop_object('ForgeFireSpell', ids['WAY_SpForgeFire']),
        prop_float('JumpStamina', M['jump_stamina']),
        prop_int('MagicFireChance', M['magic_fire']), prop_object('MagicFireSpell', ids['WAY_SpMagicFire']),
        prop_float('CastSlow', M['cast_slow']),
        prop_float('HarvestLoss', float(M['harvest_loss'])),
        prop_int('AlchemyMishapChance', M['alchemy_mishap']),
        prop_object('AlchemyMishapSpell', ids['WAY_SpAlchemyMishap']),
        prop_object('TestRawFood', skyrim_id('FoodBeef')),
    ]
    return mgef, spel, len(MOMENT_MGEF) + len(MOMENT_SPELLS) + len(shop), props

DELIVERY_TARGET_ACTOR = 3
CHAIN_HIT_IDS = (list(bonuses.CHAIN_HIT_EFFECTS) + list(bonuses.SCRIPT_SPELLS) + list(bonuses.CHAIN_HELPERS)
                 + list(bonuses.CONQ_NPCS) + list(bonuses.CONQ_PACK) + list(bonuses.VAERMINA_NPCS))   # 0.27.0: Stage 5b's Dremora; 0.28.0: Call Pack

def chain_hit_records(me):
    """Stage 4 step 3b build 1: what the chain perks do on a hit or a kill. The effects and spells
    WAY_GoodChains casts (Target Actor delivery: Spell.Cast reaches the enemy from anywhere) and the
    atronachs a kill leaves behind. Returns (MGEF bytes, SPEL bytes, NPC_ bytes, record count, chain props)."""
    ids = {e: me | formids.get(IDS, e) for e in CHAIN_HIT_IDS}
    mgef = b''
    for edid, (template, name, opt) in bonuses.CHAIN_HIT_EFFECTS.items():
        mgef += named_effect(ids[edid], template, edid, name, '', archetype=opt.get('archetype'), av=opt.get('av'),
                             flags_on=opt.get('flags_on', ()), flags_off=opt.get('flags_off', ()), cast=1,
                             delivery=opt.get('delivery', DELIVERY_TARGET_ACTOR), keep_vmad=False, drop=opt.get('drop', ()),
                             resist=opt.get('resist'),
                             scripts=[script(opt['script'], [])] if opt.get('script') else ())
    spel = b''
    for edid, (_prop, name, effects) in bonuses.SCRIPT_SPELLS.items():
        sp = struct.pack('<IIIfIIffI', 0, 1, SPELL_TYPE['spell'], 0.0, 1, DELIVERY_TARGET_ACTOR, 0.0, 0.0, 0)
        subs = [('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)), ('SPIT', sp)]
        for fx, mag, dur in effects:
            fid = ids[fx] if fx in ids else skyrim_id(fx)
            if fx not in ids:   # a vanilla effect must already be a Target Actor one
                d = _sk_record(fx, 'MGEF').get('DATA')
                assert struct.unpack_from('<I', d, 0x54)[0] == DELIVERY_TARGET_ACTOR, fx
            subs += [('EFID', struct.pack('<I', fid)), ('EFIT', struct.pack('<fII', float(mag), 0, dur))]
        spel += record('SPEL', ids[edid], subs)
    fx = skyrim_id('SummonTargetFXActivator')
    helper_script = script('WAY_SummonedActor', [prop_object('SummonFX', fx),
                                                 prop_float('Lifetime', float(bonuses.SUMMON_SECONDS))])
    npcs = b''.join(summon_npc(ids[edid], template, edid, name, me | POWER_ID['WAY_SummonFaction'], helper_script)
                    for edid, (template, name, _prop) in bonuses.CHAIN_HELPERS.items())
    # 0.27.0 (Stage 5b): stays until it dies, but leaves after CONQ_DREMORA_IDLE seconds out of combat
    conq_script = script('WAY_SummonedActor', [prop_object('SummonFX', fx), prop_float('IdleLeave', float(bonuses.CONQ_DREMORA_IDLE))])
    npcs += b''.join(summon_npc(ids[edid], template, edid, name, me | POWER_ID['WAY_SummonFaction'], conq_script)
                     for edid, (template, name) in bonuses.CONQ_NPCS.items())
    # 0.32.0 (Stage 6b): Vaermina's ghosts, at the player's level, ghostly; stay until killed, leave after
    # VAERMINA_IDLE seconds out of combat
    ghost_script = script('WAY_SummonedActor', [prop_object('SummonFX', fx), prop_object('GhostShader', skyrim_id('GhostFXShader')),
                                                prop_float('IdleLeave', float(bonuses.VAERMINA_IDLE))])
    npcs += b''.join(summon_npc(ids[edid], template, edid, name, me | POWER_ID['WAY_SummonFaction'], ghost_script, pc_level=True)
                     for edid, (template, name) in bonuses.VAERMINA_NPCS.items())
    # 0.28.0 (Stage 5c): Call Pack's werewolves, at the player's level, 60 s
    pack_script = script('WAY_SummonedActor', [prop_object('SummonFX', fx), prop_float('Lifetime', float(bonuses.CONQ_PACK_SECONDS))])
    npcs += b''.join(summon_npc(ids[edid], template, edid, name, me | POWER_ID['WAY_SummonFaction'], pack_script, pc_level=True)
                     for edid, (template, name) in bonuses.CONQ_PACK.items())
    props = [prop_object(prop, ids[edid]) for edid, (prop, _n, _e) in bonuses.SCRIPT_SPELLS.items()]
    props += [prop_object(prop, ids[edid]) for edid, (_t, _n, prop) in bonuses.CHAIN_HELPERS.items()]
    props += [prop_int('Hit' + k, v) for k, v in bonuses.CHAIN_HIT.items()]
    props += [prop_object_array('BanishEffect', [skyrim_id(e) for e in bonuses.BANISH_EFFECTS]),   # 0.19.0
              prop_object('BanishKind', kind_id('banish')),                                        # 0.37.0
              prop_object('BanisherExplosion', skyrim_id(bonuses.BANISHER_EXPLOSION))]
    props += [prop_object('SummonFX', fx), prop_object('ActorTypeNPC', skyrim_id('ActorTypeNPC')),
              prop_object('VoiceEquip', POWER_EQUIP_TYPE),
              prop_string_array('ReactName', list(bonuses.CHAIN_REACTS)),
              prop_string_array('ReactChain', [o for o, _ in bonuses.CHAIN_REACTS.values()]),
              prop_int_array('ReactPart', [bonuses.CHAIN_PARTS.index(p) for _, p in bonuses.CHAIN_REACTS.values()]),
              prop_object('WatcherAbility', me | HELPER_ID['WAY_AbWatcher'])]
    return mgef, spel, npcs, len(CHAIN_HIT_IDS), props

# ---- Stage 4 step 4a (0.17.0): the Good moments' summoning spells and once-a-day powers --------
GOOD_POWER_IDS = ([v[3] for v in bonuses.ALL_POWERS] + ['WAY_Fx' + v[3][4:] for v in bonuses.ALL_POWERS]
                  + list(bonuses.GOOD_SUMMONS))
AV_CONJURATION = 19

def good_power_records(me):
    """(MGEF bytes, SPEL bytes, NPC_ bytes, record count, WAY_PlayerAlias props)."""
    ids = {e: me | formids.get(IDS, e) for e in GOOD_POWER_IDS}
    story = prop_object('Story', me | ID_CREATOR, alias=0)
    fx = skyrim_id('SummonTargetFXActivator')
    hand_mdob = struct.unpack('<I', _sk_record('ConjureFamiliar', 'SPEL').get('MDOB'))[0]
    mgef = spel = npcs = b''
    for oid, (power, kind, name, edid, level, cost, look, desc) in (list(bonuses.GOOD_POWERS.items()) + list(bonuses.CHAIN_POWERS.items())
                                                                    + list(bonuses.ARMY_POWERS.items())):
        fxid = 'WAY_Fx' + edid[4:]
        run = [script('WAY_PowerEffect', [story, prop_int('Power', power)])]
        if kind == 'spell':
            # a vanilla Conjuration effect's look and sounds, as a script effect on yourself
            mgef += named_effect(ids[fxid], look, fxid, name, desc, archetype=ARCHETYPE_SCRIPT, av=-1,
                                 skill=AV_CONJURATION, min_skill=bonuses.SCHOOL_LEVEL[level][0],
                                 flags_on=('no_magnitude', 'no_area', 'no_duration'), cast=1, delivery=DELIVERY_SELF,
                                 scripts=run, keep_vmad=False, drop=('CTDA',),
                                 keywords=bonuses.GOOD_POWER_KEYWORDS.get(edid))
            sp = struct.pack('<IIIfIIffI', cost, 1, SPELL_TYPE['spell'], 0.5, 1, DELIVERY_SELF, 0.0, 0.0,
                             skyrim_id(bonuses.SCHOOL_LEVEL[level][1]))
            etyp, mdob = EITHER_HAND, hand_mdob
        else:
            mgef += named_effect(ids[fxid], 'NN01PerkEffect', fxid, name, desc, archetype=ARCHETYPE_SCRIPT, av=-1,
                                 flags_on=('no_magnitude', 'no_area', 'no_duration'), cast=1, delivery=DELIVERY_SELF,
                                 scripts=run)
            sp = struct.pack('<IIIfIIffI', 0, 0, SPELL_TYPE[kind], 0.0, 1, DELIVERY_SELF, 0.0, 0.0, 0)
            etyp, mdob = POWER_EQUIP_TYPE, SPELL_MENU_OBJ
        spel += record('SPEL', ids[edid], [
            ('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)), ('MDOB', struct.pack('<I', mdob)),
            ('ETYP', struct.pack('<I', etyp)), ('DESC', zstr('')), ('SPIT', sp),
            ('EFID', struct.pack('<I', ids[fxid])), ('EFIT', struct.pack('<fII', 0.0, 0, 0))])
    for edid, (template, name, seconds, ghost) in bonuses.GOOD_SUMMONS.items():
        props = [prop_object('SummonFX', fx), prop_float('Lifetime', float(seconds))]
        if ghost:
            props.append(prop_object('GhostShader', skyrim_id('GhostFXShader')))
        extra = [me | SUMMON_BOOST_ID[bonuses.SUMMON_ABILITY[edid]]] if edid in bonuses.SUMMON_ABILITY else []
        npcs += summon_npc(ids[edid], template, edid, name, me | POWER_ID['WAY_SummonFaction'],
                           script('WAY_SummonedActor', props), spells=extra)
    G = bonuses.GOOD_SUMMONS
    props = [prop_object('BoneShipSkeleton', ids['WAY_BoneShipSkeleton']), prop_object('BoneShipSpell', ids['WAY_SpellBoneShip']),
             prop_object('FoxySpell', ids['WAY_SpellSummonFoxy']), prop_object('FriendOnachSpell', ids['WAY_SpellFriendOnach']), prop_object('FoxyActor', ids['WAY_SummonFoxy']),
             prop_object('FriendOnachActor', ids['WAY_FriendOnach']), prop_object('VigilantActor', ids['WAY_SummonVigilant']),
             prop_object_array('DefenderActor', [ids[e] for e in bonuses.DEFENDERS]),
             prop_int_array('DefenderBandLevel', [lv for lv, _ in bonuses.DEFENDER_BANDS]),
             prop_int_array('DefenderBandA', [x[0] for _, x in bonuses.DEFENDER_BANDS]),
             prop_int_array('DefenderBandB', [x[1] for _, x in bonuses.DEFENDER_BANDS]),
             prop_int_array('DefenderBandC', [x[2] for _, x in bonuses.DEFENDER_BANDS]),
             prop_string_array('GoodPowerName', [v[2] + ' ' for v in bonuses.ALL_POWERS]),
             prop_int_array('GoodPowerCost', [v[5] for v in bonuses.ALL_POWERS]),
             prop_int_array('GoodPowerHours', [bonuses.POWER_HOURS.get(v[0], 24) for v in bonuses.ALL_POWERS]),
             prop_object('ReturnToRestPower', ids['WAY_PowerReturnToRest']), prop_object('WinterPower', ids['WAY_PowerCallOfWinter']),
             prop_object('WinterAtronach', ids['WAY_WinterAtronach']), prop_object('WinterWraith', ids['WAY_WinterWraith']),
             prop_object('DragonPriestActor', ids['WAY_SummonDragonPriest']),
             prop_object('BossRefType', skyrim_id('Boss')), prop_object('DragonPriestRace', skyrim_id('DragonPriestRace')),
             prop_int('RestMeters', bonuses.RETURN_TO_REST_METERS),
             prop_int('FriendOnachStamina', bonuses.FRIEND_ONACH['stamina']),
             prop_int('FriendOnachPerDamage', bonuses.FRIEND_ONACH['per_damage']),
             prop_int('FoxyHealth', bonuses.FOXY_HEALTH)]
    return mgef, spel, npcs, len(GOOD_POWER_IDS), props

AURA_IDS = (list(bonuses.AURA_EFFECTS) + [v[0] for v in bonuses.AURAS.values()] + [v[1] for v in bonuses.AURAS.values()]
            + list(bonuses.AURA_SPELLS))

def chain_aura_records(me):
    """Stage 4 step 3b build 2a: the auras (cloak effect -> concentration spell -> conditioned effects on
    others, like vanilla Flame Cloak) and WAY_ChainAuras' spells. Returns (MGEF, SPEL, count, script props)."""
    ids = {e: me | formids.get(IDS, e) for e in AURA_IDS}
    def fid(edid):
        if edid in ids:
            return ids[edid]
        return me | formids.get(IDS, edid) if edid.startswith('WAY_') else skyrim_id(edid)
    mgef = b''
    for edid, (arch, av, flags, conds, scr) in bonuses.AURA_EFFECTS.items():
        blob = None
        if scr == 'turn':
            blob = script('WAY_AuraTurnEffect', [prop_object('PlayerRef', PLAYER_REF),
                                                 prop_object('TurnSpell', ids['WAY_SpChainTurn']),
                                                 prop_int('Chance', bonuses.AURA_TURN_CHANCE)])
        elif scr == 'stomp':   # Stage 5a (0.26.0): Conquered spiders step on small frostbite spiders
            blob = script('WAY_AuraStompEffect', [prop_object('PlayerRef', PLAYER_REF)])
        mgef += helper_effect(ids[edid], edid, arch, av, CAST_CONCENTRATION, DELIVERY_AIMED,
                              ['hide', 'no_area', 'no_duration', 'no_hit_event'] + list(flags),
                              conds=[ctda(cd) for cd in conds], script_blob=blob)
    spel = b''
    for key, (cloak, applied, effs) in bonuses.AURAS.items():
        mgef += helper_effect(ids[cloak], cloak, ARCHETYPE_CLOAK, -1, CAST_CONSTANT, DELIVERY_SELF,
                              ['hide', 'no_duration', 'no_area', 'no_death_dispel'], assoc=ids[applied])
        sp = struct.pack('<IIIfIIffI', 0, 1, 0, 0.0, CAST_CONCENTRATION, DELIVERY_AIMED, 0.0, 0.0, 0)
        subs = [('EDID', zstr(applied)), ('OBND', bytes(12)), ('FULL', zstr(applied)), ('SPIT', sp)]
        for e, mag in effs:
            subs += [('EFID', struct.pack('<I', ids[e])), ('EFIT', struct.pack('<fII', float(mag), 0, 1))]
        spel += record('SPEL', ids[applied], subs)
    for edid, (_prop, name, delivery, effs) in bonuses.AURA_SPELLS.items():
        sp = struct.pack('<IIIfIIffI', 0, 1, SPELL_TYPE['spell'], 0.0, 1, delivery, 0.0, 0.0, 0)
        subs = [('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)), ('SPIT', sp)]
        for e, mag, dur in effs:
            subs += [('EFID', struct.pack('<I', fid(e))), ('EFIT', struct.pack('<fII', float(mag), 0, dur))]
        spel += record('SPEL', ids[edid], subs)
    props = [prop_object('PlayerRef', PLAYER_REF)]
    props += [prop_object(prop, ids[edid]) for edid, (prop, _n, _d, _e) in bonuses.AURA_SPELLS.items() if prop]
    props += [prop_int('Aura' + k, v) for k, v in bonuses.AURA_NUM.items()]
    props += [prop_object('LockpickingGlobal', me | formids.get(IDS, 'WAY_LockpickingGlobal')),
              prop_object('MagicArmorSpell', skyrim_id('MagicArmorSpell')),
              prop_object('MagicDamageFire', skyrim_id('MagicDamageFire')),
              prop_object('UndeadNearGlobal', me | formids.get(IDS, 'WAY_UndeadNearGlobal')),   # 0.14.1
              prop_object('ActorTypeUndead', skyrim_id('ActorTypeUndead')),
              prop_object('SummonSkeleton', me | POWER_ID['WAY_SummonSkeleton']),                  # 0.15.0
              prop_object('UndeadAlliesGlobal', me | formids.get(IDS, 'WAY_UndeadAlliesGlobal')),
              prop_object('VampireNearGlobal', me | formids.get(IDS, 'WAY_VampireNearGlobal')),      # 0.16.0
              prop_object('VampireKeyword', skyrim_id('Vampire')),
              prop_object('VampireFaction', skyrim_id('VampireFaction')),
              prop_object_array('FoxyRaces', [skyrim_id(r) for r in bonuses.FOXY_ANIMALS]),               # 0.19.0
              prop_object('FleeingAnimalKind', kind_id('fleeing_animal')),                                # 0.37.0
              prop_object('HelperFaction', me | POWER_ID['WAY_SummonFaction']),
              prop_object('ProvokedFaction', me | HELPER_ID['WAY_ProvokedFaction']),
              prop_object('MagicRestoreHealth', skyrim_id('MagicRestoreHealth')),
              prop_object('HealShader', skyrim_id(bonuses.PULSE_SHADER)),                                # 0.19.1
              prop_object('GateSpell', fid('WAY_SpellMinorOblivionGate')),                                # 0.20.0
              prop_object('GateActivator', fid('WAY_MinorGate')),                                         # 0.20.1
              prop_object('LegionPower', fid('WAY_PowerSummonTheLegion')),                                # 0.21.0
              prop_object('SwarmPower', fid('WAY_PowerSummonTheSwarm'))]                                  # 0.22.0
    props += [prop_int('Gate' + k, v) for k, v in bonuses.GATE.items()]
    return mgef, spel, len(AURA_IDS), props

def fear_alias_props(me):
    """WAY_PlayerAlias's fear data, one array slot per bonuses.FEARS entry (same order)."""
    F = bonuses.FEARS
    match = [(bonuses.FEAR_INDEX[k], edid, w) for k, items in bonuses.FEAR_MATCH.items() for _, edid, w in items]
    for k, items in bonuses.FEAR_MATCH.items():      # the form types the script tests for
        for t, edid, _ in items:
            assert _sk_kind(edid) == t, (k, edid, _sk_kind(edid))
    dlc = bonuses.FEAR_DLC
    return [
        prop_object_array('FearAbilities', [me | formids.get(IDS, bonuses.ability_edid(f[1])) for f in F]),
        prop_string_array('FearKeys', [f[0] for f in F]),
        prop_string_array('FearNames', [f[2] + '.' for f in F]),   # the notification's end
        prop_string_array('FearRows', [bonuses.FEAR_ROW[f[0]] for f in F]),
        prop_int_array('FearOvercomeAt', [f[3] for f in F]),
        prop_int_array('FearConquerAt', [f[4] for f in F]),
        prop_object_array('FightGlobals', [me | formids.get(IDS, bonuses.fight_global(f[0])) if f[5] else 0 for f in F]),
        prop_object('UndergroundGlobal', me | formids.get(IDS, bonuses.UNDERGROUND_GLOBAL)),
        prop_object_array('UndergroundTypes', [skyrim_id(k) for k in bonuses.UNDERGROUND]),
        prop_object('BanditCamp', skyrim_id(bonuses.BANDIT_CAMP)),
        prop_object('GemKeyword', skyrim_id(bonuses.GEM_KEYWORD)),
        prop_object_array('MatchForms', [skyrim_id(e) for _, e, _ in match]),
        prop_int_array('MatchFears', [i for i, _, _ in match]),
        prop_int_array('MatchWeights', [w for _, _, w in match]),
        prop_string_array('DlcFile', [d[1] for d in dlc]),
        prop_int_array('DlcId', [d[2] for d in dlc]),
        prop_int_array('DlcFear', [bonuses.FEAR_INDEX[d[0]] for d in dlc]),
        prop_int_array('DlcWeight', [d[3] for d in dlc]),
        prop_string_array('MagicSchools', bonuses.MAGIC_SCHOOLS),
        prop_object('HagravenRace', skyrim_id('HagravenRace')),
        # MCM testing tools (0.7.2)
        prop_string_array('TestLabels', [bonuses.FEAR_TEST[f[0]][0] for f in F]),
        prop_object_array('TestSpawns', [skyrim_id(bonuses.FEAR_TEST[f[0]][1]) if bonuses.FEAR_TEST[f[0]][1] else 0
                                        for f in F]),
        prop_int_array('TestSpawnCounts', [bonuses.FEAR_TEST[f[0]][2] for f in F]),
        prop_int('TestAdd', bonuses.TEST_ADD),
        prop_string_array('TestCell', [bonuses.TEST_CAVE_CELL]),
        prop_object('TestSoulTrap', skyrim_id('SoulTrap')),
        prop_object('TestSoulGem', skyrim_id('SoulGemPetty')),
        prop_object('TestAtronach', skyrim_id('ConjureFlameAtronach')),
        prop_object_array('BearParts', [skyrim_id(x) for x in bonuses.BEAR_PARTS]),
        prop_object_array('DaedraSummonKeywords', [skyrim_id(x) for x in bonuses.DAEDRA_SUMMON_KEYWORDS]),
        # Conquered perks (0.8.0): the ability per fear (none for wolves, bears, werewolves yet)
        prop_object_array('ConquerAbilities', [me | CONQUER_ID[f[0]] if f[0] in CONQUER_ID else 0 for f in F]),
        prop_string_array('SummonBoostFear', list(bonuses.SUMMON_BOOST)),
        prop_object_array('SummonBoost', [me | SUMMON_BOOST_ID[k] for k in bonuses.SUMMON_BOOST]),
        # Good chains (0.15.0): % more Health / Stamina a boosted summon gets (0 = none)
        prop_int_array('SummonBoostHealthPct', [bonuses.SUMMON_BOOST_PCT.get(k, (0, 0))[0] for k in bonuses.SUMMON_BOOST]),
        prop_int_array('SummonBoostStaminaPct', [bonuses.SUMMON_BOOST_PCT.get(k, (0, 0))[1] for k in bonuses.SUMMON_BOOST]),
        prop_int('ConquerBanditBonus', bonuses.CONQUER_BANDIT_BONUS),
        prop_int('ConquerUndeadCast', bonuses.CONQUER_UNDEAD_CAST),
        prop_object('SummonUndeadKeyword', skyrim_id('MagicSummonUndead')),
        # Good moments (Stage 4 step 1)
        prop_object_array('SummonBoostKind', [skyrim_id(bonuses.SUMMON_BOOST_KIND[k]) if k in bonuses.SUMMON_BOOST_KIND
                                              else 0 for k in bonuses.SUMMON_BOOST]),
        prop_object('ActorTypeUndead', skyrim_id('ActorTypeUndead')),
        prop_object('DwarvenAutomatonFaction', skyrim_id('DwarvenAutomatonFaction')),
        prop_object('PlayerFaction', skyrim_id('PlayerFaction')),
        prop_object('VampireKeyword', skyrim_id('Vampire')),
        prop_object('VampireFaction', skyrim_id('VampireFaction')),
        prop_object('VampireDust', skyrim_id('vampireDust')),
        prop_object('Lockpick', skyrim_id('Lockpick')),
        # 0.16.0: casting speed by keyword, and weak foes for the Testing: Good chains page
        # 0.37.0: renamed (were CastKeyword / CastKeywordName) so old saves get the daedra-summon kind
        prop_object_array('CastKeywords', [own_or_skyrim(k) for k in bonuses.CAST_KEYWORDS]),
        prop_string_array('CastKeywordNames', bonuses.CAST_KEYWORDS),
        # 0.37.0 (Stage 9): the kind each vanilla race stands for (Matches), daedra summons, people's races
        prop_object_array('KindRaces', [skyrim_id(r) for r, _k in bonuses.KIND_RACES]),
        prop_object_array('KindKeywords', [kind_id(k) for _r, k in bonuses.KIND_RACES]),
        prop_object('SummonDaedraKind', kind_id('summon_daedra')),
        prop_object('TestWeakUndead', skyrim_id(bonuses.TEST_WEAK_UNDEAD)),
        prop_object('TestWeakVampire', skyrim_id(bonuses.TEST_WEAK_VAMPIRE)),
        prop_object('TestWeakDaedra', skyrim_id(bonuses.TEST_WEAK_DAEDRA)),
        prop_object('TestFox', skyrim_id(bonuses.TEST_FOX)),
        prop_string_array('GoodTestId', [o for o in bonuses.B if o.startswith('good_')]),
        prop_string_array('GoodTestTitle', [bonuses.B[o][0] + ' ' for o in bonuses.B if o.startswith('good_')]),
        # MCM Testing page (0.8.1)
        prop_string_array('FearTitles', [bonuses.B[f[1]][0] + ' ' for f in F]),
        prop_object('WatcherAbility', me | HELPER_ID['WAY_AbWatcher']),
        # injuries and losses (0.9.0): the Dwemer ruin global + the Testing page's Injuries section
        prop_object('DwemerGlobal', me | formids.get(IDS, bonuses.DWEMER_GLOBAL)),
        prop_object('DwemerRuin', skyrim_id(bonuses.DWEMER_RUIN)),
        prop_object_array('InjuryAbility', [me | formids.get(IDS, bonuses.ability_edid(o)) for o in INJURIES_BUILT]),
        prop_string_array('InjuryTitle', [bonuses.B[o][0] + ' ' for o in INJURIES_BUILT]),
        prop_string_array('InjuryScript', [bonuses.SCRIPTS[o][0][0] if o in bonuses.SCRIPTS else '' for o in INJURIES_BUILT]),
        prop_int_array('InjuryScriptValue', [int(bonuses.SCRIPTS[o][0][1]) if o in bonuses.SCRIPTS else 0
                                               for o in INJURIES_BUILT]),
    ]

_SK_KIND = None
def _sk_kind(edid):
    """Record type of a Skyrim.esm editor id (for the fear match table)."""
    global _SK_KIND
    if _SK_KIND is None:
        _SK_KIND = {r.edid.lower(): r.type for r in Plugin(os.path.join(DATA, 'Skyrim.esm'),
                                                            types={'FACT', 'RACE', 'KYWD'}).records}
    return _SK_KIND.get(edid.lower())

def hidden_bonuses_patch():
    """Optional FOMOD choice: overrides every own effect with Hide in UI, so bonuses don't appear under
    Active Effects (they stay listed in the MCM)."""
    masters = ['Skyrim.esm', MAIN]
    return header(masters, len(OWN_EFFECTS), 0x800,
                  desc="Who Are You? - hides the mod's bonuses from Active Effects (see the MCM).") + \
        group('MGEF', 0, own_effects(masters.index(MAIN) << 24, hidden=True))

def main_plugin():
    me = len(['Skyrim.esm']) << 24
    gid, bid, cid, aid, mid = (me | i for i in (ID_GLOBAL, ID_JOURNAL, ID_CREATOR, ID_PEDESTAL, ID_MCM))
    obnd_book = struct.pack('<6h', -6, -9, 0, 6, 8, 1)
    obnd_pedestal = struct.pack('<6h', -36, -35, 1, 36, 35, 102)  # from vanilla NorBookPedestal

    glob = record('GLOB', gid, [('EDID', zstr('WAY_StoryWritten')), ('FNAM', b's'), ('FLTV', struct.pack('<f', 0.0))])
    # Stage 3: 1 while the player is in a dungeon/cave location, and per fear while one of "them" is
    # fighting the player (WAY_PlayerAlias sets them; the fear abilities' conditions read them).
    for g in FEAR_GLOBALS:
        glob += record('GLOB', me | formids.get(IDS, g), [('EDID', zstr(g)), ('FNAM', b's'),
                                                          ('FLTV', struct.pack('<f', 0.0))])
    # Marker faction for the targets of the Jarls' bounty quests (Jyggalag's perk checks it). No
    # relations, so joining it changes nothing else. Layout as vanilla MarriageWitnessFaction.
    fact_id = me | formids.get(IDS, 'WAY_BountyTargetFaction')
    fact = record('FACT', fact_id, [('EDID', zstr('WAY_BountyTargetFaction')), ('DATA', struct.pack('<I', 1)),
                                    ('CRVA', bytes.fromhex('01010000000000000000000000000000'))])
    # Same kind of marker: animals Kynareth's calm leaves alone - ones the player attacked, and the
    # player's own companions (WAY_WatchEffect puts them in).
    H = {k: me | v for k, v in HELPER_ID.items()}
    fact += record('FACT', H['WAY_ProvokedFaction'], [('EDID', zstr('WAY_ProvokedFaction')),
                   ('DATA', struct.pack('<I', 1)), ('CRVA', bytes.fromhex('01010000000000000000000000000000'))])
    # Stage 5c (0.28.0): wild wolves, bears and werewolves the Conquered perks tamed (WAY_PlayerAlias.Tame): allied
    # to the player, the player's followers and the mod's summons. Its rank keeps the animal's old AI values.
    fact += record('FACT', me | formids.get(IDS, 'WAY_TamedFaction'), [
        ('EDID', zstr('WAY_TamedFaction')),
        ('XNAM', struct.pack('<IiI', skyrim_id('PlayerFaction'), 0, 2)),          # 2 = Ally
        ('XNAM', struct.pack('<IiI', skyrim_id('PlayerFollowerFaction'), 0, 2)),
        ('XNAM', struct.pack('<IiI', me | POWER_ID['WAY_SummonFaction'], 0, 2)),
        ('DATA', struct.pack('<I', 1)), ('CRVA', bytes.fromhex('01010000000000000000000000000000'))])

    spit = struct.pack('<IIIfIIffI', 0, 0, 4, 0.0, 0, 0, 0.0, 0.0, 0)  # cost, flags, type=Ability, charge, ConstantEffect, Self
    def ability(formid, edid, name, effects):
        # Every bonus is an ability so it shows under Magic > Active Effects (one per choice, with
        # all of that choice's effects). effects: [(effect key, magnitude)].
        subs = [('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)),
                ('MDOB', struct.pack('<I', SPELL_MENU_OBJ)), ('ETYP', struct.pack('<I', SPELL_EQUIP_TYPE)),
                ('DESC', zstr('')), ('SPIT', spit)]
        nudge = set()
        for key, magnitude, cond in effects:
            subs += [('EFID', struct.pack('<I', me | EFFECT_ID[key])), ('EFIT', struct.pack('<fII', magnitude, 0, 0))]
            if cond:
                subs += [('CTDA', ctda(cd)) for cd in bonuses.EFFECT_CONDITIONS[cond]]   # all must be true
            if key in bonuses.SPEED_KEYS:
                nudge.add(cond or '')
        # Skyrim applies a SpeedMult change only when carry weight changes too: every speed effect gets
        # a tiny carry-weight effect with the same conditions. Unconditioned ones need it as well, or an
        # ability added mid-game (injuries, the Testing page) changes nothing until the inventory does
        # (0.9.1; found when Damaged Lungs / Bad Legs didn't slow the player).
        for cond in sorted(nudge):
            subs += [('EFID', struct.pack('<I', me | EFFECT_ID['carry_nudge'])),
                     ('EFIT', struct.pack('<fII', 0.1, 0, 0))]
            if cond:
                subs += [('CTDA', ctda(cd)) for cd in bonuses.EFFECT_CONDITIONS[cond]]
        return record('SPEL', formid, subs)
    def hit_spell(formid, edid, name, effects):
        # Fire-and-forget contact spell cast on the target by a perk (like vanilla's falmer poison).
        sp = struct.pack('<IIIfIIffI', 0, 1, 0, 0.0, 1, 1, 0.0, 0.0, 0)
        subs = [('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)), ('SPIT', sp)]
        for mgef, magnitude, *seconds in effects:   # (effect, magnitude[, seconds]); own effects by key
            fid = me | EFFECT_ID[mgef] if mgef in EFFECT_ID else skyrim_id(mgef)
            subs += [('EFID', struct.pack('<I', fid)),
                     ('EFIT', struct.pack('<fII', magnitude, 0, seconds[0] if seconds else 0))]
        return record('SPEL', formid, subs)
    mgef = own_effects(me, hidden=False)
    # ---- step 3 helpers (see HELPER_EDIDS)
    watch_props = [prop_object('PlayerRef', PLAYER_REF), prop_object('Story', cid, alias=0),
                   prop_object('WAY_ProvokedFaction', H['WAY_ProvokedFaction']),
                   prop_object('ActorTypeAnimal', skyrim_id('ActorTypeAnimal'))]
    not_dead = ctda((46, 0, '==', 0.0, False))                                   # GetDead == 0
    kyne = _sk_record('VoiceKynesPeaceEffect1', 'MGEF')
    calm_conds = kyne.all('CTDA') + [ctda(bonuses.c('GetInFaction', 'WAY_ProvokedFaction', value=0))]
    mgef += helper_effect(H['WAY_FxWatch'], 'WAY_FxWatch', ARCHETYPE_SCRIPT, -1, CAST_CONCENTRATION, DELIVERY_AIMED,
                          ['hide', 'no_magnitude', 'no_area', 'no_death_dispel', 'no_hit_event'], conds=[not_dead],
                          script_blob=script('WAY_WatchEffect', watch_props))
    mgef += helper_effect(H['WAY_FxWatchCloak'], 'WAY_FxWatchCloak', ARCHETYPE_CLOAK, -1, CAST_CONSTANT, DELIVERY_SELF,
                          ['hide', 'no_duration', 'no_area', 'no_death_dispel'], assoc=H['WAY_SpWatch'])
    # Kyne's Peace's calm (archetype Calm, actor value 0 = Aggression, its flags and conditions) + "not provoked"
    mgef += helper_effect(H['WAY_FxKyneCalm'], 'WAY_FxKyneCalm', ARCHETYPE_CALM, 0, CAST_CONCENTRATION, DELIVERY_AIMED,
                          ['hide', 'recover', 'no_hit_event'], conds=calm_conds)
    mgef += helper_effect(H['WAY_FxKyneCloak'], 'WAY_FxKyneCloak', ARCHETYPE_CLOAK, -1, CAST_CONSTANT, DELIVERY_SELF,
                          ['hide', 'no_duration', 'no_area', 'no_death_dispel'], assoc=H['WAY_SpKyneCalm'])
    foxy_conds = calm_conds + [ctda(cd) for cd in bonuses.or_all(bonuses.any_of('GetIsRace', bonuses.FOXY_ANIMALS) +
                                                                  [bonuses.kind('fleeing_animal')])]   # 0.37.0
    mgef += helper_effect(H['WAY_FxFoxyCalm'], 'WAY_FxFoxyCalm', ARCHETYPE_CALM, 0, CAST_CONCENTRATION, DELIVERY_AIMED,
                          ['hide', 'recover', 'no_hit_event'], conds=foxy_conds)
    mgef += helper_effect(H['WAY_FxFoxyCloak'], 'WAY_FxFoxyCloak', ARCHETYPE_CLOAK, -1, CAST_CONSTANT, DELIVERY_SELF,
                          ['hide', 'no_duration', 'no_area', 'no_death_dispel'], assoc=H['WAY_SpFoxyCalm'])
    spel = b''.join(ability(me | fid, edid, name, effs) for fid, edid, name, effs, _, _ in ABILITIES)
    spel += b''.join(hit_spell(me | HIT_SPELL_ID[edid], edid, name, effs) for edid, (name, effs) in bonuses.HIT_SPELLS.items())
    def cloak_spell(formid, edid, effect, magnitude):
        # What a cloak applies, like vanilla FlameCloakDmg: a concentration spell aimed at the target.
        sp = struct.pack('<IIIfIIffI', 0, 1, 0, 0.0, CAST_CONCENTRATION, DELIVERY_AIMED, 0.0, 0.0, 0)
        return record('SPEL', formid, [('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(edid)), ('SPIT', sp),
                                       ('EFID', struct.pack('<I', effect)),
                                       ('EFIT', struct.pack('<fII', magnitude, 0, 1))])
    def helper_ability(formid, edid, name, effect, radius):
        return record('SPEL', formid, [('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)),
                                       ('MDOB', struct.pack('<I', SPELL_MENU_OBJ)),
                                       ('ETYP', struct.pack('<I', SPELL_EQUIP_TYPE)), ('DESC', zstr('')), ('SPIT', spit),
                                       ('EFID', struct.pack('<I', effect)),
                                       ('EFIT', struct.pack('<fII', float(radius), 0, 0))])
    spel += cloak_spell(H['WAY_SpWatch'], 'WAY_SpWatch', H['WAY_FxWatch'], 0.0)
    spel += helper_ability(H['WAY_AbWatcher'], 'WAY_AbWatcher', 'Who Are You? watcher', H['WAY_FxWatchCloak'], WATCH_RADIUS)
    spel += cloak_spell(H['WAY_SpKyneCalm'], 'WAY_SpKyneCalm', H['WAY_FxKyneCalm'], float(KYNE_MAX_LEVEL))
    spel += helper_ability(H['WAY_AbKyneCalm'], 'WAY_AbKyneCalm', "Kynareth's Calm", H['WAY_FxKyneCloak'], KYNE_RADIUS)
    spel += cloak_spell(H['WAY_SpFoxyCalm'], 'WAY_SpFoxyCalm', H['WAY_FxFoxyCalm'], float(KYNE_MAX_LEVEL))
    spel += helper_ability(H['WAY_AbFoxyCalm'], 'WAY_AbFoxyCalm', 'Foxy', H['WAY_FxFoxyCloak'], KYNE_RADIUS)
    perks = b''.join(perk_record(me | PERK_ID[oid], 'WAY_Perk_' + oid, name, entries, me)
                     for oid, (name, desc, entries) in bonuses.PERKS.items())
    # ---- Stage 2 leftovers: summons, powers, Drain Knowledge (see power_records)
    p_mgef, p_spel, p_npcs, p_outfit, p_fact = power_records(me)
    mgef += p_mgef
    spel += p_spel
    fact += p_fact
    m_mgef, m_spel, m_count, m_props = moment_records(me)
    mgef += m_mgef
    spel += m_spel
    h_mgef, h_spel, h_npcs, h_count, h_props = chain_hit_records(me)   # Stage 4 step 3b build 1
    mgef += h_mgef
    spel += h_spel
    a_mgef, a_spel, a_count, a_props = chain_aura_records(me)           # Stage 4 step 3b build 2a
    mgef += a_mgef
    spel += a_spel
    p_npcs += h_npcs
    g_mgef, g_spel, g_npcs, g_count, g_props = good_power_records(me)   # Stage 4 step 4a
    mgef += g_mgef
    spel += g_spel
    p_npcs += g_npcs

    gate_acti, gate_count = gate_records(me)                            # Stage 4 step 4d (0.20.1)
    army, army_count, army_props = army_records(me)                     # Stage 4 step 4e-1 (0.21.0), 4e-2 (0.22.0)
    mgef += army['MGEF']
    spel += army['SPEL']
    p_npcs += army['NPC_']
    p_outfit += army['OTFT']
    perks += army['PERK']
    breach, breach_count, breach_props = breach_records(me)              # Stage 4 step 4f (0.23.0)
    mgef += breach['MGEF']
    spel += breach['SPEL']
    acti = gate_acti + breach['ACTI'] + record('ACTI', aid, [
        ('EDID', zstr('WAY_PedestalActivator')),
        ('VMAD', vmad([script('WAY_Pedestal', [prop_object('Creator', cid), prop_object('PlayerRef', PLAYER_REF)])])),
        ('OBND', obnd_pedestal), ('FULL', zstr('Who Are You?')),
        ('MODL', zstr('Furniture\\Nordic\\RuinsBookPedestal.nif')),
        ('RNAM', zstr('Read')), ('FNAM', struct.pack('<H', 0))])

    book_text = ('<p align="center"><font size="40">Who Are You?</font></p>'
                 '<p>The pages are blank, waiting for your story.</p>')
    book = record('BOOK', bid, [
        ('EDID', zstr('WAY_JournalBook')),
        ('VMAD', vmad([script('WAY_Journal', [prop_object('Creator', cid)])])),
        ('OBND', obnd_book), ('FULL', zstr('Who Are You?')),
        ('MODL', zstr('Clutter\\Books\\JournalLowPoly01.nif')),
        ('DESC', zstr(book_text)),
        ('KSIZ', struct.pack('<I', 1)), ('KWDA', struct.pack('<I', VENDOR_ITEM_BOOK)),
        ('DATA', struct.pack('<BBHIIf', 0, 0, 0, 0xFFFFFFFF, 0, 0.0)),
        ('INAM', struct.pack('<I', BOOK_INV_ART))])

    def popup(formid, edid, text, buttons):
        # A standard Skyrim message box with FIXED text and real buttons (button 0, 1, ...).
        return record('MESG', formid, [
            ('EDID', zstr(edid)), ('DESC', zstr(text)), ('INAM', struct.pack('<I', 0)),
            ('QNAM', struct.pack('<I', cid)), ('DNAM', struct.pack('<I', 1))] +
            [('ITXT', zstr(b)) for b in buttons])
    messages = (popup(me | ID_DETAILS_MSG, 'WAY_DetailsMsg', 'Take this into your past?', ['Choose this', 'Back']) +
                popup(me | ID_CONFIRM_MSG, 'WAY_ConfirmMsg', "Write your past? It can't be changed afterwards.",
                      ['Yes', 'No']) +
                popup(me | ID_START_OVER_MSG, 'WAY_StartOverMsg', 'Clear every choice and start over?', ['Yes', 'No']))

    # Stage 4 step 2: the Good moments' chains. One choice pop-up per chain with two perks.
    G = bonuses.GOOD_CHAINS
    C = bonuses.COUNTERS
    chain_msg = {}
    for c in G:
        if c[0] in bonuses.CHAIN_CHOICES:
            a, b = bonuses.CHAIN_CHOICES[c[0]]
            chain_msg[c[0]] = me | formids.get(IDS, 'WAY_ChainChoice_' + c[0][5:])
            messages += popup(chain_msg[c[0]], 'WAY_ChainChoice_' + c[0][5:],
                              bonuses.chain_title(c[0]) + ': you can choose a perk.' + '\n\nFirst perk: ' + a +
                              '\n\nSecond perk: ' + b + "\n\nYour pick can't be changed later.",
                              ['First perk', 'Second perk', 'Later'])
    def chain_col(pos, missing):
        return [bonuses.COUNTER_INDEX[c[pos]] if len(c) > pos else missing for c in G]
    def goal_col(pos):
        return [c[pos] if len(c) > pos else 0 for c in G]
    chain_props = [
        prop_object('PlayerRef', PLAYER_REF),
        prop_string_array('ChainKey', [c[0] for c in G]),
        prop_string_array('ChainTitle', [bonuses.chain_title(c[0]) + ' ' for c in G]),
        prop_int_array('ChainCounter', chain_col(1, -1)), prop_int_array('ChainGoal', goal_col(2)),
        prop_int_array('ChainCounterA', chain_col(3, -1)), prop_int_array('ChainGoalA', goal_col(4)),
        prop_int_array('ChainCounterB', chain_col(5, -1)), prop_int_array('ChainGoalB', goal_col(6)),
        prop_object_array('ChainChoice', [chain_msg.get(c[0], 0) for c in G]),
        prop_string_array('ChainTextA', [bonuses.CHAIN_CHOICES[c[0]][0] if c[0] in bonuses.CHAIN_CHOICES else '' for c in G]),
        prop_string_array('ChainTextB', [bonuses.CHAIN_CHOICES[c[0]][1] if c[0] in bonuses.CHAIN_CHOICES else '' for c in G]),
        prop_string_array('CounterKey', [k[0] for k in C]),
        prop_string_array('CounterRow', [k[1] for k in C]),
        prop_string_array('CounterKind', [k[2] for k in C]),
        prop_string_array('CounterStat', [k[3] for k in C]),
        prop_string_array('CounterStat2', [k[4] for k in C]),
        prop_string_array('CounterAV', [k[5] for k in C]),
        prop_int('TestAddCount', bonuses.CHAIN_TEST_ADD),
        prop_object('ActorTypeDragon', skyrim_id('ActorTypeDragon')),
        prop_object('ActorTypeUndead', skyrim_id('ActorTypeUndead')),
        prop_object('VampireKeyword', skyrim_id('Vampire')),
        prop_object('VampireFaction', skyrim_id('VampireFaction')),
        prop_object('MagicDamageFire', skyrim_id('MagicDamageFire')),
        prop_object('MagicDamageFrost', skyrim_id('MagicDamageFrost')),
        prop_object('MagicDamageShock', skyrim_id('MagicDamageShock')),
        prop_object('MagicRestoreHealth', skyrim_id('MagicRestoreHealth')),
        prop_object('SummonUndeadKeyword', skyrim_id('MagicSummonUndead')),
        prop_object('ActorTypeDaedra', skyrim_id('ActorTypeDaedra')),
        prop_object_array('DaedraSummonKeywords', [skyrim_id(x) for x in bonuses.DAEDRA_SUMMON_KEYWORDS]),
        prop_object('Gold001', skyrim_id('Gold001'))]
    # Stage 4 step 3a: each chain's perk abilities (0 = nothing built yet) and script bonuses
    def part_ability(c, part):
        key = bonuses.chain_key(c[0], part)
        return me | CHAIN_ABILITY_ID[key] if key in CHAIN_ABILITY_ID else 0
    parts = bonuses.CHAIN_PARTS
    chain_scripts = [(gi * 4 + parts.index(part), what, int(value), who or '')
                     for gi, c in enumerate(G) for part in parts
                     for what, value, who in bonuses.CHAIN_PERKS.get((c[0], part), (0, 0, 0, 0, []))[4]]
    for part, prop in zip(parts, ('ChainAbilityA', 'ChainAbilityAM', 'ChainAbilityB', 'ChainAbilityBM')):
        chain_props.append(prop_object_array(prop, [part_ability(c, part) for c in G]))
    for part, prop in zip(parts, ('ChainLaterA', 'ChainLaterAM', 'ChainLaterB', 'ChainLaterBM')):
        chain_props.append(prop_string_array(prop, [bonuses.CHAIN_LATER.get((c[0], part), '') for c in G]))
    # 0.24.12: the same "still to come" texts as a file WAY_GoodChains reads fresh (saves keep the old
    # property arrays, so a save made before a part was built kept saying it was still to come).
    _later = {c[0]: [bonuses.CHAIN_LATER.get((c[0], part), '') for part in parts] for c in G}
    with open(os.path.join(ROOT, 'SKSE', 'Plugins', 'WhoAreYou', 'chain_later.json'), 'w', encoding='utf-8', newline='\n') as _f:
        json.dump(_later, _f, indent=1, ensure_ascii=True, sort_keys=True)
    # 0.24.14: each part's ability by its permanent ID, also read fresh: a save made before a part was built has
    # None for it in the ChainAbility arrays, so granting it gave nothing (WAY_GoodChains.PartAbility).
    _abil = {c[0]: [CHAIN_ABILITY_ID.get(bonuses.chain_key(c[0], part), 0) for part in parts] for c in G}
    with open(os.path.join(ROOT, 'SKSE', 'Plugins', 'WhoAreYou', 'chain_abilities.json'), 'w', encoding='utf-8', newline='\n') as _f:
        json.dump(_abil, _f, indent=1, ensure_ascii=True, sort_keys=True)
    chain_props += [prop_int_array('ChainScriptPart', [x[0] for x in chain_scripts]),
                    prop_string_array('ChainScriptWhat', [x[1] for x in chain_scripts]),
                    prop_int_array('ChainScriptValue', [x[2] for x in chain_scripts]),
                    prop_string_array('ChainScriptWho', [x[3] for x in chain_scripts])] + h_props

    creator_props = [prop_object('PlayerRef', PLAYER_REF), prop_object('WAY_JournalBook', bid),
                     prop_object('WAY_StoryWritten', gid), prop_object('WAY_DetailsMsg', me | ID_DETAILS_MSG),
                     prop_object('WAY_ConfirmMsg', me | ID_CONFIRM_MSG),
                     prop_object('WAY_StartOverMsg', me | ID_START_OVER_MSG),
                     prop_object('WAY_BountyTargetFaction', fact_id)]
    # WAY_PlayerAlias runs the script bonuses (step 3) and needs these vanilla forms.
    alias_props = [prop_object('PlayerRef', PLAYER_REF), prop_object('Gold001', skyrim_id('Gold001')),
                   prop_object('SpeechEasy', skyrim_id('SpeechEasy')),
                   prop_object('SpeechAverage', skyrim_id('SpeechAverage')),
                   prop_object('SpeechHard', skyrim_id('SpeechHard')),
                   prop_object('SpeechVeryHard', skyrim_id('SpeechVeryHard')),
                   prop_object('ITMPotionUse', skyrim_id('ITMPotionUse')),
                   prop_object('SoulTrap', skyrim_id('SoulTrap')),
                   prop_object('SoulCaptureSound', skyrim_id('MAGMysticismSoulTrapCapture')),
                   prop_object('ActorTypeAnimal', skyrim_id('ActorTypeAnimal')),
                   prop_object('ActorTypeNPC', skyrim_id('ActorTypeNPC')),
                   prop_object('SummonSpider', me | POWER_ID['WAY_SummonSpider']),
                   prop_object('SummonSkeleton', me | POWER_ID['WAY_SummonSkeleton']),
                   prop_object('TalosGhost', me | POWER_ID['WAY_TalosGhost']),
                   prop_object('SummonFX', skyrim_id('SummonTargetFXActivator'))] + fear_alias_props(me) + m_props + g_props
    # Alias 0 = the player, running WAY_PlayerAlias: on every save load it re-applies the family-tree
    # numbers (SKSE's SetNthEffectMagnitude changes the spell only until the game closes).
    global BALANCE_TEXT
    PROPS_DUMP.update({s: {p.name: p.value for p in ps} for s, ps in (
        ('WAY_Creator', creator_props), ('WAY_Army', army_props), ('WAY_PlayerAlias', alias_props),
        ('WAY_GoodChains', chain_props), ('WAY_ChainAuras', a_props + breach_props))})
    BALANCE_TEXT = balance_psc({'WAY_PlayerAlias': alias_props, 'WAY_GoodChains': chain_props,
                                'WAY_ChainAuras': a_props + breach_props, 'WAY_Army': army_props})
    creator = record('QUST', cid, [
        ('EDID', zstr('WAY_CreatorQuest')),
        ('VMAD', vmad([script('WAY_Creator', creator_props), script('WAY_Army', army_props)],
                      quest_aliases=[(cid, 0, [script('WAY_PlayerAlias', alias_props),
                                                script('WAY_GoodChains', chain_props),
                                                script('WAY_ChainAuras', a_props + breach_props)])])),
        ('FULL', zstr('Who Are You?')), ('DNAM', QUEST_DNAM), ('NEXT', b''), ('ANAM', struct.pack('<I', 1)),
        ('ALST', struct.pack('<I', 0)), ('ALID', zstr('Player')), ('FNAM', struct.pack('<I', 0)),
        ('ALFR', struct.pack('<I', PLAYER_REF)), ('VTCK', struct.pack('<I', 0)), ('ALED', b'')])

    mcm = record('QUST', mid, [
        ('EDID', zstr('WAY_MCMQuest')),
        ('VMAD', vmad([script('WAY_MCM', [prop_object('Creator', cid)])],
                      quest_aliases=[(mid, 0, [script('SKI_PlayerLoadGameAlias')])])),
        ('FULL', zstr('Who Are You? MCM')), ('DNAM', QUEST_DNAM), ('NEXT', b''), ('ANAM', struct.pack('<I', 1)),
        ('ALST', struct.pack('<I', 0)), ('ALID', zstr('PlayerAlias')), ('FNAM', struct.pack('<I', 0)),
        ('ALFR', struct.pack('<I', PLAYER_REF)), ('VTCK', struct.pack('<I', 0)), ('ALED', b'')])

    # Stage 9 (0.37.0): the kind keywords WhoAreYou.dll gives at game start (no other data: like vanilla's own)
    kywd = b''.join(record('KYWD', me | formids.get(IDS, e), [('EDID', zstr(e))]) for e in bonuses.KIND_KEYWORD.values())
    # Groups in the engine's standard order: KYWD, GLOB, FACT, MGEF, SPEL, ACTI, ARMO, BOOK, MSTT, NPC_, QUST, PERK,
    # ARMA, MESG, OTFT.
    body = (group('KYWD', 0, kywd) + group('GLOB', 0, glob) + group('FACT', 0, fact) + group('MGEF', 0, mgef) + group('SPEL', 0, spel) + group('ACTI', 0, acti) +
            group('ARMO', 0, army['ARMO']) +
            group('BOOK', 0, book) + group('MSTT', 0, breach['MSTT']) + group('NPC_', 0, p_npcs) +
            group('QUST', 0, creator + mcm) +
            group('PACK', 0, army['PACK']) + group('PERK', 0, perks) +
            group('ARMA', 0, army['ARMA']) + group('MESG', 0, messages) + group('OTFT', 0, p_outfit))
    count = (1 + 2 + len(OWN_EFFECTS) + 4 + len(ABILITIES) + len(bonuses.HIT_SPELLS) + 4 + 1 + 1 + 2
             + len(bonuses.PERKS) + 3   # GLOB FACT MGEF(+4 helpers) SPEL(+4 helpers) ACTI BOOK QUST PERK MESG
             + 4                        # Foxy's calm: 2 MGEF, 2 SPEL (Stage 4)
             + len(chain_msg)           # the chains' choice pop-ups (Stage 4 step 2)
             + len(POWER_EDIDS)         # summons: FACT, 3 NPC_, OTFT, 3 MGEF, 3 SPEL
             + len(FEAR_GLOBALS)        # Stage 3 globals
             + m_count                  # injuries' moment parts: 3 MGEF, the spells
             + h_count                  # the chain perks' hit and kill spells and atronachs (Stage 4 step 3b)
             + a_count                  # the chain perks' auras and WAY_ChainAuras' spells (step 3b build 2a)
             + g_count                  # the Good moments' summoning spells, powers and summons (step 4a)
             + gate_count               # the Minor Oblivion Gate's activator (step 4d, 0.20.1)
             + army_count               # the Legion and the Swarm: fitted armor, outfits, soldiers, auras (4e-1, 4e-2)
             + breach_count             # Breach of Oblivion: 2 MGEF, 2 SPEL, 6 ACTI, 1 MSTT (4f, 0.23.1)
             + 1                        # WAY_TamedFaction (Stage 5c, 0.28.0)
             + len(bonuses.KIND_KEYWORD))  # Stage 9 kind keywords (0.37.0)
    formids.save(IDS)
    return header(['Skyrim.esm'], count, IDS['next'], desc='Who Are You? - build your character\'s history.') + body

def placed_ref(formid, base, pos):
    x, y, z, facing = pos
    rot = math.radians(facing)
    return record('REFR', formid, [('NAME', struct.pack('<I', base)), ('DATA', struct.pack('<6f', x, y, z, 0.0, 0.0, rot))])

def cell_block(cell_rec_bytes, cell_formid, block, subblock, refs):
    children = group(struct.pack('<I', cell_formid), 6, group(struct.pack('<I', cell_formid), 9, refs))
    return group('CELL', 0, group(struct.pack('<i', block), 2, group(struct.pack('<i', subblock), 3, cell_rec_bytes + children)))

def copy_cell(source_plugin_path, source_ap_index):
    """Copy APStartCell's record (as the given plugin has it). Its FormIDs keep working because our
    patches list the same masters, in the same order, at the start of their master lists."""
    pl = Plugin(source_plugin_path, types={'CELL'})
    cell = pl.find((source_ap_index << 24) | AP_START_CELL)
    assert cell, 'APStartCell not found in ' + source_plugin_path
    (_, blk), (_, sub) = [(t, l) for t, l in cell.path if t in (2, 3)]
    rec = record('CELL', cell.formid, cell.subs, flags=cell.flags & ~0x40000)
    return rec, cell.formid, struct.unpack('<i', blk)[0], struct.unpack('<i', sub)[0], pl.masters

FORMID_FIELDS = ('LTMP', 'XOWN', 'XCCM', 'XCAS', 'XCMO', 'XCIM', 'XCWT', 'XEZN', 'XLCN', 'XILL')

def low_id_refs(cell_bytes):
    """FormIDs in a copied cell header that point at a non-Skyrim.esm master's object ID < 0x800.
    Those only resolve correctly in a plugin with file version 1.71."""
    from esp import parse_subrecords
    out = []
    for sig, d in parse_subrecords(cell_bytes[24:]):
        if sig in FORMID_FIELDS and len(d) == 4:
            fid = struct.unpack('<I', d)[0]
            if fid >> 24 and (fid & 0xFFFFFF) < 0x800:
                out.append((sig, hex(fid)))
    return out

def ap_patch():
    masters = VANILLA + [AP, MAIN]
    rec, cfid, blk, sub, src_masters = copy_cell(os.path.join(DATA, AP), len(VANILLA))
    assert src_masters == VANILLA, src_masters
    assert not low_id_refs(rec), 'AP patch needs version=1.71: %s' % low_id_refs(rec)
    me = len(masters) << 24
    ref = placed_ref(me | ID_PEDESTAL_REF, (masters.index(MAIN) << 24) | ID_PEDESTAL, PEDESTAL_AP)
    return header(masters, 2, 0x801, desc='Who Are You? - pedestal for Alternate Perspective.') + \
        cell_block(rec, cfid, blk, sub, ref)

def reborn_patch():
    masters = VANILLA + [AP, REBORN, MAIN, AP_PATCH]
    rec, cfid, blk, sub, src_masters = copy_cell(os.path.join(DATA, REBORN), len(VANILLA))
    assert src_masters == VANILLA + [AP], src_masters
    ref = placed_ref((masters.index(AP_PATCH) << 24) | ID_PEDESTAL_REF, (masters.index(MAIN) << 24) | ID_PEDESTAL,
                     PEDESTAL_REBORN)
    # Reborn's cell header points at Reborn's own low IDs (0xC4/0xC5), which need file version 1.71.
    return header(masters, 2, 0x800, desc='Who Are You? - pedestal moved for Alternate Perspective Reborn.',
                  version=1.71) + \
        cell_block(rec, cfid, blk, sub, ref)

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default=DATA, help='Skyrim SE Data folder')
    ap.add_argument('--out', default=ROOT, help='folder to write the plugins into')
    args = ap.parse_args()
    DATA, ROOT = args.data, args.out
    for name, build in ((MAIN, main_plugin), (AP_PATCH, ap_patch), (REBORN_PATCH, reborn_patch),
                        (HIDDEN_PATCH, hidden_bonuses_patch)):
        data = build()
        with open(os.path.join(ROOT, name), 'wb') as f:
            f.write(data)
        print('wrote %-48s %6d bytes' % (name, len(data)))
    import json
    path = os.path.join(ROOT, COMPAT_FILE)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(compat_base(), f, indent=1)
        f.write('\n')
    print('wrote', COMPAT_FILE)
    path = os.path.join(ROOT, BALANCE_PSC)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='cp1252', newline='\n') as f:
        f.write(BALANCE_TEXT)
    print('wrote', BALANCE_PSC)
    if os.environ.get('WAY_PROPS_DUMP'):   # Tools/check_balance.py: every quest script's properties
        with open(os.environ['WAY_PROPS_DUMP'], 'w', encoding='utf-8') as f:
            json.dump(PROPS_DUMP, f)
