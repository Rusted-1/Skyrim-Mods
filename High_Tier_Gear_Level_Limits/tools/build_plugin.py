"""High Tier Gear Level Limits.esp (ESL-flagged).
Copies the six vanilla shield lists exactly as Legendary Alpha Shields.esp (their current winner) has them and
changes one thing: the two AR 36 shields (ArmorShieldspikes, ArmorShieldspikesmetal) move from level 12 to 32.
The records are copied byte for byte otherwise (same form version, same entries, same order)."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import Plugin, record, group, header

DATA, OUT = sys.argv[1], sys.argv[2]
SRC = 'Legendary Alpha Shields.esp'
LISTS = ['LItemArmorShieldHeavy', 'LItemArmorShieldHeavyBest', 'LitemArmorShieldHeavyBlacksmith',
         'LItemArmorShieldHeavyReward', 'LItemBanditBossShield', 'LItemDA13ArmorShieldHeavy']
SHIELDS = {'ArmorShieldspikes', 'ArmorShieldspikesmetal'}
NEW_LEVEL = 32

src = Plugin(os.path.join(DATA, SRC), types={'LVLI', 'ARMO'})
own = len(src.masters) << 24
shield_ids = {r.formid for r in src.records if r.type == 'ARMO' and r.edid in SHIELDS and (r.formid >> 24) << 24 == own}
assert len(shield_ids) == 2, shield_ids

recs, changed = [], []
for name in LISTS:
    r = src.by_edid(name, 'LVLI')
    assert r is not None and r.formid >> 24 == 0, name          # override of a Skyrim.esm list
    subs, n = [], 0
    for sig, d in r.subs:
        if sig == 'LVLO' and struct.unpack_from('<I', d, 4)[0] in shield_ids:
            assert struct.unpack_from('<H', d, 0)[0] == 12, (name, d.hex())
            d = struct.pack('<H', NEW_LEVEL) + d[2:]; n += 1
        subs.append((sig, d))
    assert n == 2, (name, n)
    assert r.get('COED') is None
    version = struct.unpack_from('<H', r.raw_header, 20)[0]       # keep the source record's form version
    recs.append(record('LVLI', r.formid, subs, flags=r.flags & ~0x40000, version=version))
    changed.append((name, n, version))

masters = src.masters + [SRC]                                     # same indexes as the source, plus the source itself
# 1.71 if any entry points at a non-Skyrim master's object ID below 0x800 (1.70 would redirect it to Skyrim.esm)
low = any((f >> 24) not in (0,) and (f & 0xFFFFFF) < 0x800
          for r in recs for f in [struct.unpack_from('<I', r, i + 10)[0] for i in range(24, len(r) - 13)
                                  if r[i:i + 4] == b'LVLO'])
data = header(masters, len(recs), 0x800, esl=True,
              desc='Moves the two AR 36 Legendary Alpha Shields from level 12 to level 32 in the heavy shield lists.',
              version=1.71 if low else 1.70) + group('LVLI', 0, b''.join(recs))
path = os.path.join(OUT, 'High Tier Gear Level Limits.esp')
open(path, 'wb').write(data)
for c in changed: print('%-33s %d entries -> level %d (form version %d)' % (c[0], c[1], NEW_LEVEL, c[2]))
print('masters:', masters, '| HEDR', 1.71 if low else 1.70, '| bytes', len(data))
