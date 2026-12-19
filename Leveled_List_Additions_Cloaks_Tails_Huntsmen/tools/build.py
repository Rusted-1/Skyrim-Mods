"""Leveled List Additions - Cloaks Tails Huntsmen.
  LLA_CloaksTailsHuntsmen.esp      ESL: new sublists only (no vanilla record is overridden)
  SkyPatcher leveledList ini       puts the Huntsmen and cloak sublists into vanilla lists at runtime
  LLA_CloaksTailsHuntsmen_DISTR.ini SPID: tail armor only for Argonian/Khajiit (and their vampire races)
Every sublist sits at the same level, and as many times, as the vanilla piece it matches, so Huntsmen leather
is exactly as common as vanilla leather of that tier."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import Plugin, record, group, header, zstr

DATA, OUT = sys.argv[1:3]
NAME = 'LLA_CloaksTailsHuntsmen'
CC, TA, FH = 'Cloaks&Capes.esp', 'TailArmors.esp', 'Fashions_Of_The_Huntsmen.esp'
MASTERS = ['Skyrim.esm', CC, TA, FH]
IDX = {m: i for i, m in enumerate(MASTERS)}
ME = len(MASTERS) << 24

def own_armo(plugin):
    p = Plugin(os.path.join(DATA, plugin), types={'ARMO'})
    me = len(p.masters)
    return {r.edid: (IDX[plugin] << 24) | (r.formid & 0xFFFFFF) for r in p.records
            if r.type == 'ARMO' and r.formid >> 24 == me and not r.flags & 4}
cc, ta, fh = own_armo(CC), own_armo(TA), own_armo(FH)
sk = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'LVLI', 'ARMO'})
sk_id = {r.edid: r.formid for r in sk.records}
sk_rec = {r.edid: r for r in sk.records if r.type == 'LVLI'}

# ---------------------------------------------------------------- sublists (all pick-one, level 1)
HUNTSMEN = {
    'LLA_HuntsmenCuirassHide':    ['ArmorColonialMilitiaCuirass'],
    'LLA_HuntsmenCuirassLeather': ['BretonicLeatherCuirassVAR2', 'LeatherArmorElvenCuirass', 'ValenwoodLeatherArmorElvenCuirass',
                                   'ValenwoodLeatherArmorElvenCuirassTrimmed', 'KhajiitiLeatherCuirass', 'KhajiitiLeatherCuirassTrimmed',
                                   'OrcishLeatherCuirass', 'OrcishLeatherCuirassTrummed', 'AtmoranLeatherCuirass', 'FletcherLeatherCuirass'],
    'LLA_HuntsmenCuirassScaled':  ['CyrodiilicStuddedCuirassBlue', 'CyrodiilicStuddedCuirassRed', 'CyrodiilicStuddedCuirassBrown', 'BretonicLeatherCuirass'],
    'LLA_HuntsmenBootsHide':      ['ArmorColonialLightBoots'],
    'LLA_HuntsmenBootsLeather':   ['CyrodillicStuddedBoots', 'BretonicLeatherBoots', 'LeatherArmorElvenBoots', 'ValenwoodLeatherArmorElvenBoots',
                                   'OrcishLeatherArmorBoots', 'AtmoranLeatherBoots', 'KhajiitiLeatherBoots', 'FletcherLeatherBoots'],
    'LLA_HuntsmenGauntletsHide':  ['ArmorColonialGlove'],
    'LLA_HuntsmenGauntletsLeather': ['BretonicLeatherGauntlets', 'LeatherArmorElvenGauntlets', 'ValenwoodLeatherArmorElvenGauntlets',
                                   'OrcishLeatherArmorGauntlets', 'AtmoranLeatherGauntlets', 'KhajiitiLeatherGauntlets', 'FletcherLeatherGauntlets'],
    'LLA_HuntsmenGauntletsScaled': ['CyrodiilicGauntlets'],
    'LLA_HuntsmenHelmetLeather':  ['CyrodilicHoodBrown', 'CyrodilicHoodBlue', 'CyrodilicHoodRed', 'ColonialHat', 'LeatherArmorElvenHelmet',
                                   'ValenwoodLeatherArmorElvenHelmet', 'OrcLeatherHelmet', 'KhajiitiLeatherHelmet', 'AtmoranLeatherHelmet', 'FletcherLeatherHelmet'],
}
CLOAKS = ['vol_Cape_Black', 'vol_Cape_Blue', 'vol_Cape_Green', 'vol_Cape_Purple', 'vol_Cape_RED', 'vol_Cape_White', 'vol_Cape_Yellow',
          'vol_Cape_Leather', 'vol_FurCloak_WHITE', 'vol_FurCloak_Black', 'vol_FurCloak_Brown', 'vol_FurCloak_SnowSabre', 'vol_FurCloak_ValeSabre']
# tails: level = where vanilla starts that material (LItemArmorCuirassLight / Heavy)
TAIL_MATERIAL = [('ArmorHideTail', 1), ('ArmorIronTail', 1), ('ArmorLeatherTail', 6), ('ArmorSteelTail', 6), ('ArmorElvenTail', 12),
                 ('ArmorDwarvenTail', 12), ('ArmorSteelPlateTail', 18), ('ArmorScaledTail', 19), ('ArmorOrcishTail', 25),
                 ('ArmorEbonyTail', 32), ('ArmorGlassTail', 36), ('ArmorDragonplateTail', 40), ('ArmorDragonscaleTail', 46), ('ArmorDaedricTail', 48)]
TAILS = {
    'LLA_TailsMaterial': TAIL_MATERIAL,
    'LLA_TailsBandit':   [('ArmorBanditTail', 1), ('ArmorBanditTail', 1), ('LLA_TailsMaterial', 1)],
    'LLA_TailsGuardSoldier': [('ArmorHideTail', 1), ('ArmorBanditTail', 1), ('ArmorIronTail', 1), ('ArmorLeatherTail', 6), ('ArmorSteelTail', 6)],
    'LLA_TailsImperial': [('ArmorImperialLightTail', 1), ('ArmorImperialHeavyTail', 1)],
    'LLA_TailsForsworn': [('ArmorForswornTail', 1)],
    'LLA_TailsBlades':   [('ArmorBladesTail', 1)],
}
ORDER = list(HUNTSMEN) + ['LLA_CloaksGeneric'] + list(TAILS)
FID = {n: ME | (0x800 + i) for i, n in enumerate(ORDER)}

def lvli(edid, entries, flags=0x03):
    subs = [('EDID', zstr(edid)), ('OBND', bytes(12)), ('LVLD', b'\0'), ('LVLF', bytes([flags])), ('LLCT', bytes([len(entries)]))]
    for lvl, fid in sorted(entries, key=lambda e: e[0]):      # the game expects entries sorted by level
        subs.append(('LVLO', struct.pack('<HHIHH', lvl, 0, fid, 1, 0)))
    return record('LVLI', FID[edid], subs, version=44)

recs = []
for n, items in HUNTSMEN.items(): recs.append(lvli(n, [(1, fh[i]) for i in items]))
recs.append(lvli('LLA_CloaksGeneric', [(1, cc[i]) for i in CLOAKS]))
for n, items in TAILS.items(): recs.append(lvli(n, [(l, FID[i] if i in FID else ta[i]) for i, l in items]))
used = {i for v in HUNTSMEN.values() for i in v}
assert used == set(fh), ('Huntsmen pieces not placed', set(fh) - used)
low = [f for r in recs for f in [struct.unpack_from('<I', r, i + 10)[0] for i in range(24, len(r) - 13) if r[i:i + 4] == b'LVLO']
       if 0 < f >> 24 < len(MASTERS) and f & 0xFFFFFF < 0x800]
data = header(MASTERS, len(recs), 0x800 + len(ORDER), esl=True, version=1.71 if low else 1.70,
              desc='Sublists for Cloaks & Capes, Tail Armors and Fashions of the Huntsmen; used by its SkyPatcher and SPID files.') \
       + group('LVLI', 0, b''.join(recs))
open(os.path.join(OUT, NAME + '.esp'), 'wb').write(data)

# ---------------------------------------------------------------- SkyPatcher: sublists into vanilla lists
TWINS = {  # sublist -> vanilla pieces it stands in for
    'LLA_HuntsmenCuirassHide': {'ArmorHideCuirass'}, 'LLA_HuntsmenCuirassLeather': {'ArmorLeatherCuirass'},
    'LLA_HuntsmenCuirassScaled': {'ArmorScaledCuirass', 'SublistScaledCuirassVariants'},
    'LLA_HuntsmenBootsHide': {'ArmorHideBoots'}, 'LLA_HuntsmenBootsLeather': {'ArmorLeatherBoots'},
    'LLA_HuntsmenGauntletsHide': {'ArmorHideGauntlets'}, 'LLA_HuntsmenGauntletsLeather': {'ArmorLeatherGauntlets'},
    'LLA_HuntsmenGauntletsScaled': {'ArmorScaledGauntlets'}, 'LLA_HuntsmenHelmetLeather': {'ArmorLeatherHelmet'},
}
TARGETS = {  # vanilla list -> which sublists may go in it
    'Cuirass': ['LItemArmorCuirassLight', 'LItemArmorCuirassLightBlacksmith', 'LItemArmorCuirassLightTown', 'LItemBanditCuirass'],
    'Boots': ['LItemArmorBootsLight', 'LitemArmorBootsLightBlacksmith', 'LitemArmorBootsLightTown', 'LItemBanditBoots'],
    'Gauntlets': ['LItemArmorGauntletsLight', 'LItemArmorGauntletsLightBlacksmith', 'LItemArmorGauntletsLightTown', 'LItemBanditGauntlets50'],
    'Helmet': ['LItemArmorHelmetLight', 'LItemArmorHelmetLightBlacksmith', 'LItemArmorHelmetLightTown', 'LItemBanditHelmet50'],
}
inv = {v: k for k, v in sk_id.items()}
lines, report = [], []
for slot, lists in TARGETS.items():
    for L in lists:
        r = sk_rec[L]; adds = []
        for d in r.all('LVLO'):
            lvl, f = struct.unpack_from('<H', d)[0], struct.unpack_from('<I', d, 4)[0]
            for sub, tw in TWINS.items():
                if slot in sub and inv.get(f) in tw: adds.append((lvl, sub))
        if adds:
            lines.append('filterByLLs=Skyrim.esm|%X:addToLLs=%s' % (r.formid, ', '.join('%s.esp|%X~%d~1' % (NAME, FID[s] & 0xFFFFFF, l) for l, s in adds)))
            report.append((L, adds))
for L in ('LItemClothesAll', 'LItemClothesRegular'):
    lines.append('filterByLLs=Skyrim.esm|%X:addToLLs=%s.esp|%X~1~1' % (sk_rec[L].formid, NAME, FID['LLA_CloaksGeneric'] & 0xFFFFFF))
    report.append((L, [(1, 'LLA_CloaksGeneric')]))
ini = ['; Leveled List Additions - Cloaks Tails Huntsmen', '; Fashions of the Huntsmen pieces sit next to the vanilla Hide / Leather / Scaled piece they match,',
       '; at the same levels and as often. Generic capes and fur cloaks go to clothing merchants.', ''] + lines
open(os.path.join(OUT, 'SKSE', 'Plugins', 'SkyPatcher', 'leveledList', NAME + '.ini'), 'w', encoding='utf-8', newline='\r\n').write('\n'.join(ini) + '\n')

# ---------------------------------------------------------------- SPID: tails for beast races only
BEAST = [0x13740, 0x13745, 0x8883A, 0x88845]   # ArgonianRace, KhajiitRace, ArgonianRaceVampire, KhajiitRaceVampire
GROUPS = [  # (faction, faction name, tail list, chance %)
    (0x1BCC0, 'BanditFaction', 'LLA_TailsBandit', 50), (0x43599, 'ForswornFaction', 'LLA_TailsForsworn', 50),
    (0x86EEE, 'IsGuardFaction', 'LLA_TailsGuardSoldier', 50), (0x2BF9B, 'CWSonsFaction', 'LLA_TailsGuardSoldier', 50),
    (0x2BF9A, 'CWImperialFaction', 'LLA_TailsImperial', 50), (0x72834, 'BladesFaction', 'LLA_TailsBlades', 100)]
spid = ['; Leveled List Additions - Cloaks Tails Huntsmen: tail armor ONLY for Argonian and Khajiit NPCs (and their vampire races).',
        '; Each rule needs the faction AND one of the four beast races. Material tails follow the NPC\'s level.', '']
for fac, fname, lst, ch in GROUPS:
    filt = ','.join('0x%X~Skyrim.esm+0x%X~Skyrim.esm' % (fac, race) for race in BEAST)
    spid.append('; %s -> %s' % (fname, lst))
    spid.append('Item = 0x%X~%s.esp|NONE|%s|NONE|NONE|1|%d' % (FID[lst] & 0xFFFFFF, NAME, filt, ch))
open(os.path.join(OUT, NAME + '_DISTR.ini'), 'w', encoding='utf-8-sig', newline='\r\n').write('\n'.join(spid) + '\n')

print('plugin records', len(recs), '| HEDR', 1.71 if low else 1.70)
for L, a in report: print('  %-36s %s' % (L, ', '.join('%s@%d' % (s[4:], l) for l, s in a)))
