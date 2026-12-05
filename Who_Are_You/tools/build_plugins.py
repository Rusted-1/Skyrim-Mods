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
ID_TEST_SPELL = 0x801  # WAY_TestNordFrost  (options.json: "__formData|WhoAreYou.esp|0x801")
ID_JOURNAL = 0x802     # WAY_JournalBook
ID_CREATOR = 0x803     # WAY_CreatorQuest
ID_PEDESTAL = 0x804    # WAY_PedestalActivator
ID_MCM = 0x805         # WAY_MCMQuest
# Pop-ups have FIXED text: alias text replacement (<Alias=...> + renamed references) showed only
# "[...]" in game (0.1.12), so dynamic text goes in Debug.MessageBox and these just ask.
ID_DETAILS_MSG = 0x806 # WAY_DetailsMsg: "Take this into your past?"  Choose this (0) / Back (1)
# 0x807 was WAY_TextCarrier (removed in 0.1.13) - don't reuse
ID_CONFIRM_MSG = 0x808 # WAY_ConfirmMsg: "Write your past? ..."  Yes (0) / No (1)
ID_TEST_KYNARETH = 0x809  # WAY_TestKynareth: "Kynareth's Gift (test)" +5 stamina ability
ID_TEST_ARKAY = 0x80A     # WAY_TestArkay: "Arkay's Gift (test)" +5 health ability
ID_START_OVER_MSG = 0x80B # WAY_StartOverMsg: "Clear every choice and start over?"  Yes (0) / No (1)
ID_FX_FORTIFY_STAMINA = 0x80C  # WAY_FxFortifyStamina: our own visible Fortify Stamina effect
ID_FX_FORTIFY_HEALTH = 0x80D   # WAY_FxFortifyHealth: our own visible Fortify Health effect
ID_FX_RESIST_FROST = 0x80E     # WAY_FxResistFrost: our own visible Resist Frost effect
ID_PEDESTAL_REF = 0x800  # the placed pedestal inside the AP patch

# Our own magic effects are copies of vanilla's VISIBLE enchantment effects. Vanilla's
# AbFortifyStamina / AbFortifyHealth have the "Hide in UI" flag, so abilities using them never showed
# under Active Effects (in-game test, 0.1.13). Rule: every bonus uses an effect without that flag.
MGEF_HIDE_IN_UI = 0x8000
OWN_EFFECTS = [  # (our id, editor id, vanilla template, name, description)
    (ID_FX_FORTIFY_STAMINA, 'WAY_FxFortifyStamina', 'EnchFortifyStaminaConstantSelf', 'Fortify Stamina',
     'Your stamina is increased by <mag> points.'),
    (ID_FX_FORTIFY_HEALTH, 'WAY_FxFortifyHealth', 'EnchFortifyHealthConstantSelf', 'Fortify Health',
     'Your health is increased by <mag> points.'),
    (ID_FX_RESIST_FROST, 'WAY_FxResistFrost', 'EnchResistFrostConstantSelf', 'Resist Frost',
     'You take <mag>% less frost damage.'),
]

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
    for own_id, edid, template, name, desc in OWN_EFFECTS:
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
                if hidden:
                    flags |= MGEF_HIDE_IN_UI
                d = struct.pack('<I', flags) + d[4:]
            subs.append((sig, d))
        for sig, d in subs:             # every FormID in the copy must point at Skyrim.esm (index 0)
            if sig in ('MDOB', 'ETYP', 'SNDD') and len(d) >= 4:
                assert d[3] == 0, (edid, sig)
        out += record('MGEF', me | own_id, subs)
    return out

def hidden_bonuses_patch():
    """Optional FOMOD choice: overrides every own effect with Hide in UI, so bonuses don't appear under
    Active Effects (they stay listed in the MCM)."""
    masters = ['Skyrim.esm', MAIN]
    return header(masters, len(OWN_EFFECTS), 0x800,
                  desc="Who Are You? - hides the mod's bonuses from Active Effects (see the MCM).") + \
        group('MGEF', 0, own_effects(masters.index(MAIN) << 24, hidden=True))

def main_plugin():
    me = len(['Skyrim.esm']) << 24
    gid, sid, bid, cid, aid, mid = (me | i for i in (ID_GLOBAL, ID_TEST_SPELL, ID_JOURNAL, ID_CREATOR, ID_PEDESTAL, ID_MCM))
    obnd_book = struct.pack('<6h', -6, -9, 0, 6, 8, 1)
    obnd_pedestal = struct.pack('<6h', -36, -35, 1, 36, 35, 102)  # from vanilla NorBookPedestal

    glob = record('GLOB', gid, [('EDID', zstr('WAY_StoryWritten')), ('FNAM', b's'), ('FLTV', struct.pack('<f', 0.0))])

    spit = struct.pack('<IIIfIIffI', 0, 0, 4, 0.0, 0, 0, 0.0, 0.0, 0)  # cost, flags, type=Ability, charge, ConstantEffect, Self
    def ability(formid, edid, name, effect, magnitude):
        # Every bonus is an ability so it shows under Magic > Active Effects.
        return record('SPEL', formid, [
            ('EDID', zstr(edid)), ('OBND', bytes(12)), ('FULL', zstr(name)),
            ('MDOB', struct.pack('<I', SPELL_MENU_OBJ)), ('ETYP', struct.pack('<I', SPELL_EQUIP_TYPE)),
            ('DESC', zstr('')), ('SPIT', spit),
            ('EFID', struct.pack('<I', effect)), ('EFIT', struct.pack('<fII', magnitude, 0, 0))])
    mgef = own_effects(me, hidden=False)

    spel = (ability(sid, 'WAY_TestNordFrost', 'Nord Blood (test)', me | ID_FX_RESIST_FROST, 3.0) +
            ability(me | ID_TEST_KYNARETH, 'WAY_TestKynareth', "Kynareth's Gift (test)", me | ID_FX_FORTIFY_STAMINA, 5.0) +
            ability(me | ID_TEST_ARKAY, 'WAY_TestArkay', "Arkay's Gift (test)", me | ID_FX_FORTIFY_HEALTH, 5.0))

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
                     prop_object('WAY_StartOverMsg', me | ID_START_OVER_MSG)]
    creator = record('QUST', cid, [
        ('EDID', zstr('WAY_CreatorQuest')),
        ('VMAD', vmad([script('WAY_Creator', creator_props)], quest_aliases=[])),
        ('FULL', zstr('Who Are You?')), ('DNAM', QUEST_DNAM), ('NEXT', b''), ('ANAM', struct.pack('<I', 0))])

    mcm = record('QUST', mid, [
        ('EDID', zstr('WAY_MCMQuest')),
        ('VMAD', vmad([script('WAY_MCM', [prop_object('Creator', cid)])],
                      quest_aliases=[(mid, 0, [script('SKI_PlayerLoadGameAlias')])])),
        ('FULL', zstr('Who Are You? MCM')), ('DNAM', QUEST_DNAM), ('NEXT', b''), ('ANAM', struct.pack('<I', 1)),
        ('ALST', struct.pack('<I', 0)), ('ALID', zstr('PlayerAlias')), ('FNAM', struct.pack('<I', 0)),
        ('ALFR', struct.pack('<I', PLAYER_REF)), ('VTCK', struct.pack('<I', 0)), ('ALED', b'')])

    # Groups in the engine's standard order: GLOB, MGEF, SPEL, ACTI, BOOK, QUST, MESG.
    body = (group('GLOB', 0, glob) + group('MGEF', 0, mgef) + group('SPEL', 0, spel) + group('ACTI', 0, acti) +
            group('BOOK', 0, book) + group('QUST', 0, creator + mcm) + group('MESG', 0, messages))
    return header(['Skyrim.esm'], 14, 0x80F, desc='Who Are You? - build your character\'s history.') + body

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
