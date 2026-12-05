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
import os, sys, struct, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import Plugin, record, group, header, zstr, vmad, script, prop_object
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
                'WAY_FxKyneCalm', 'WAY_SpKyneCalm', 'WAY_FxKyneCloak', 'WAY_AbKyneCalm']
HELPER_ID = {edid: formids.get(IDS, edid) for edid in HELPER_EDIDS}
WATCH_RADIUS = 200      # feet: far enough for bow and spell kills
KYNE_RADIUS = 100       # feet: Kyne's Peace (vanilla shout) reaches 75
KYNE_MAX_LEVEL = 1000   # calm works on animals up to this level, i.e. all of them
ARCHETYPE_CALM, ARCHETYPE_CLOAK = 6, 35
CAST_CONSTANT, CAST_CONCENTRATION = 0, 2
DELIVERY_SELF, DELIVERY_AIMED = 0, 2
ABILITIES = [(formids.get(IDS, edid), edid, name, effs, oid, kind)
             for edid, name, effs, oid, kind in bonuses.all_abilities()]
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
        sk = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'MGEF', 'KYWD', 'RACE', 'FACT', 'PERK', 'GLOB',
                                                             'SPEL', 'MISC', 'SOUN', 'SNDR'})
        _SK = {}
        for r in sk.records:
            _SK.setdefault(r.edid.lower(), r.formid)
    fid = _SK.get(edid.lower())
    assert fid is not None and fid >> 24 == 0, 'not in Skyrim.esm: ' + edid
    return fid

CTDA_OPS = ['==', '!=', '>', '>=', '<', '<=']
def ctda(cond):
    """One 32-byte condition (layout checked against vanilla PerkFistsOfSteel)."""
    func, p1, op, value, OR = cond
    if isinstance(p1, str):
        # our own records (WAY_...) live in WhoAreYou.esp, index 1 in the main plugin
        p1 = (1 << 24 | formids.get(IDS, p1)) if p1.startswith('WAY_') else skyrim_id(p1)
    return struct.pack('<B3xfHHIIIIi', (CTDA_OPS.index(op) << 5) | (1 if OR else 0), value, func, 0, p1, 0, 0, 0, -1)

MGEF_FLAG = {'recover': 0x2, 'no_duration': 0x200, 'no_magnitude': 0x400, 'no_area': 0x800,
             'hide': MGEF_HIDE_IN_UI, 'no_death_dispel': 0x10000000}
def helper_effect(formid, edid, archetype, av, cast, delivery, flags, assoc=0, conds=(), script_blob=None):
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
    struct.pack_into('<I', d, MGEF_PERK_OFFSET, 0)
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
    for e in entries:
        ep, tabs = bonuses.EP[e['ep']]
        func = bonuses.FUNC[e['func']]
        subs += [('PRKE', bytes([2, 0, 0])), ('DATA', bytes([ep, func, tabs]))]
        for t, conds in enumerate(e['tabs']):
            if conds:
                assert t < tabs, (edid, e['ep'], t)
                subs.append(('PRKC', struct.pack('<b', t)))
                subs += [('CTDA', ctda(cnd)) for cnd in conds]
        if e['func'] == 'spell':
            subs += [('EPFT', bytes([5])), ('EPFD', struct.pack('<I', me | HIT_SPELL_ID[e['value']]))]
        else:
            subs += [('EPFT', bytes([1])), ('EPFD', struct.pack('<f', e['value']))]
        subs.append(('PRKF', b''))
    return record('PERK', formid, subs)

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
                subs.append(('CTDA', ctda(bonuses.c(bonuses.EFFECT_CONDITIONS[cond]))))
                if key == 'speed':
                    nudge.add(cond)
        for cond in sorted(nudge):  # speed that switches on/off needs a carry-weight change to apply
            subs += [('EFID', struct.pack('<I', me | EFFECT_ID['carry_nudge'])),
                     ('EFIT', struct.pack('<fII', 0.1, 0, 0)), ('CTDA', ctda(bonuses.c(bonuses.EFFECT_CONDITIONS[cond])))]
        return record('SPEL', formid, subs)
    def hit_spell(formid, edid, name, effects):
        # Fire-and-forget contact spell cast on the target by a perk (like vanilla's falmer poison).
        sp = struct.pack('<IIIfIIffI', 0, 1, 0, 0.0, 1, 1, 0.0, 0.0, 0)
        subs = [('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)), ('SPIT', sp)]
        for mgef_edid, magnitude in effects:
            subs += [('EFID', struct.pack('<I', skyrim_id(mgef_edid))), ('EFIT', struct.pack('<fII', magnitude, 0, 0))]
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
                          ['hide', 'no_magnitude', 'no_area', 'no_death_dispel'], conds=[not_dead],
                          script_blob=script('WAY_WatchEffect', watch_props))
    mgef += helper_effect(H['WAY_FxWatchCloak'], 'WAY_FxWatchCloak', ARCHETYPE_CLOAK, -1, CAST_CONSTANT, DELIVERY_SELF,
                          ['hide', 'no_duration', 'no_area', 'no_death_dispel'], assoc=H['WAY_SpWatch'])
    # Kyne's Peace's calm (archetype Calm, actor value 0 = Aggression, its flags and conditions) + "not provoked"
    mgef += helper_effect(H['WAY_FxKyneCalm'], 'WAY_FxKyneCalm', ARCHETYPE_CALM, 0, CAST_CONCENTRATION, DELIVERY_AIMED,
                          ['hide', 'recover'], conds=calm_conds)
    mgef += helper_effect(H['WAY_FxKyneCloak'], 'WAY_FxKyneCloak', ARCHETYPE_CLOAK, -1, CAST_CONSTANT, DELIVERY_SELF,
                          ['hide', 'no_duration', 'no_area', 'no_death_dispel'], assoc=H['WAY_SpKyneCalm'])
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
    perks = b''.join(perk_record(me | PERK_ID[oid], 'WAY_Perk_' + oid, name, entries, me)
                     for oid, (name, desc, entries) in bonuses.PERKS.items())

    acti = record('ACTI', aid, [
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
                   prop_object('ActorTypeNPC', skyrim_id('ActorTypeNPC'))]
    # Alias 0 = the player, running WAY_PlayerAlias: on every save load it re-applies the family-tree
    # numbers (SKSE's SetNthEffectMagnitude changes the spell only until the game closes).
    creator = record('QUST', cid, [
        ('EDID', zstr('WAY_CreatorQuest')),
        ('VMAD', vmad([script('WAY_Creator', creator_props)],
                      quest_aliases=[(cid, 0, [script('WAY_PlayerAlias', alias_props)])])),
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

    # Groups in the engine's standard order: GLOB, FACT, MGEF, SPEL, ACTI, BOOK, QUST, PERK, MESG.
    body = (group('GLOB', 0, glob) + group('FACT', 0, fact) + group('MGEF', 0, mgef) + group('SPEL', 0, spel) + group('ACTI', 0, acti) +
            group('BOOK', 0, book) + group('QUST', 0, creator + mcm) + group('PERK', 0, perks) +
            group('MESG', 0, messages))
    count = (1 + 2 + len(OWN_EFFECTS) + 4 + len(ABILITIES) + len(bonuses.HIT_SPELLS) + 4 + 1 + 1 + 2
             + len(bonuses.PERKS) + 3)  # GLOB FACT MGEF(+4 helpers) SPEL(+4 helpers) ACTI BOOK QUST PERK MESG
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
