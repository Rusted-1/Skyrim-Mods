"""Rechecks the built patch against the installed game files (read only)."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import Plugin
DATA, BUILD, PTXT = sys.argv[1:4]
ok = True
def check(cond, msg):
    global ok
    print(('  ok   ' if cond else '  FAIL ') + msg); ok &= bool(cond)

print('Plugin')
path = os.path.join(BUILD, 'High Tier Gear Level Limits.esp'); raw = open(path, 'rb').read()
p = Plugin(path)
check(struct.unpack_from('<i', raw, raw.index(b'HEDR') + 10)[0] == len(p.records), 'HEDR record count = %d records' % len(p.records))
check(p.header_flags & 0x200, 'ESL flag set')
check(dict(p.header_subs).get('CNAM') == b'Rusted-1\0', 'author is Rusted-1')
active = [l[1:].strip().lower() for l in open(PTXT, encoding='utf-8', errors='replace') if l.startswith('*')]
present = {f.lower() for f in os.listdir(DATA)}
for m in p.masters:
    check(m.lower() in present and (m.lower() in active or m.lower().endswith('.esm')), 'master present and active: ' + m)
src = Plugin(os.path.join(DATA, 'Legendary Alpha Shields.esp'), types={'LVLI', 'ARMO'})
check(src.masters == p.masters[:-1], 'source masters keep their indexes')
spikes = {r.formid for r in src.records if r.type == 'ARMO' and r.edid in ('ArmorShieldspikes', 'ArmorShieldspikesmetal')}
for r in p.records:
    s = src.find(r.formid)
    check(s is not None and s.type == 'LVLI' and s.edid == r.edid, '%s overrides the same Skyrim.esm list (%08X)' % (r.edid, r.formid))
    check(r.raw_header[20:22] == s.raw_header[20:22], '   form version kept (%d)' % struct.unpack_from('<H', r.raw_header, 20)[0])
    diffs = [(a, b) for a, b in zip(s.subs, r.subs) if a != b]
    check(len(s.subs) == len(r.subs) and len(diffs) == 2, '   same %d subrecords, exactly 2 differ' % len(s.subs))
    check(all(a[0] == 'LVLO' and a[1][2:] == b[1][2:] and struct.unpack_from('<I', b[1], 4)[0] in spikes
              and struct.unpack_from('<H', a[1], 0)[0] == 12 and struct.unpack_from('<H', b[1], 0)[0] == 32 for a, b in diffs),
          '   only the two AR 36 shields changed, level 12 -> 32')
    cnt = struct.unpack('<B', r.get('LLCT'))[0] if r.get('LLCT') else None
    check(cnt is None or cnt == len(r.all('LVLO')), '   entry count LLCT matches (%s)' % cnt)

print('Load order: nothing after Legendary Alpha Shields edits these lists')
ids = {r.formid & 0xFFFFFF for r in p.records}
after = active[active.index('legendary alpha shields.esp') + 1:]
hits = []
for pl in after:
    if not os.path.exists(os.path.join(DATA, pl)): continue
    q = Plugin(os.path.join(DATA, pl), types={'LVLI'})
    for r in q.records:
        if r.type == 'LVLI' and r.formid >> 24 < len(q.masters) and q.masters[r.formid >> 24].lower() == 'skyrim.esm' and r.formid & 0xFFFFFF in ids:
            hits.append((pl, r.edid))
check(not hits, 'no later plugin overrides them %s' % (hits or ''))

print('SPID files')
for name, lvl in (('NorthernGodArmorSpid_DISTR.ini', 30), ('Nites4thDaedricLord_DISTR.ini', 45), ('NitesDremoraMarkynaz_DISTR.ini', 45)):
    old = open(os.path.join(DATA, name), encoding='utf-8-sig').read().lstrip('\ufeff').splitlines()
    newraw = open(os.path.join(BUILD, name), 'rb').read()
    check(newraw.startswith(b'\xef\xbb\xbf') and not newraw.startswith(b'\xef\xbb\xbf\xef\xbb\xbf') and b'\r\n' in newraw, name + ': one UTF-8 BOM, CRLF')
    new = newraw.decode('utf-8-sig').splitlines()
    check(new[0].startswith(';') and len(new) == len(old) + 1, '   one comment line added, no rule lost (%d lines)' % len(old))
    bad = 0; limited = 0
    for a, b in zip(old, new[1:]):
        if a == b: continue
        fa, fb = a.split('|'), b.split('|')
        if not (len(fa) == len(fb) == 7 and fa[:3] == fb[:3] and fa[4:] == fb[4:] and fa[3] == 'NONE' and fb[3] == str(lvl)
                and not fa[1].lower().startswith(('dremora', 'redoran'))):
            bad += 1
        limited += 1
    check(bad == 0, '   %d rules changed, and only their level field (NONE -> %d)' % (limited, lvl))
    left = [b for b in new if '|' in b and not b.lstrip().startswith(';') and b.split('|')[3] == 'NONE'
            and not b.split('|')[1].lower().startswith(('dremora', 'redoran'))]
    check(not left, '   no non-Dremora rule left without a level limit')

print('Other SPID files handing out the same gear')
import glob
for f in glob.glob(os.path.join(DATA, '*_DISTR.ini')):
    bn = os.path.basename(f)
    if bn in ('NorthernGodArmorSpid_DISTR.ini', 'Nites4thDaedricLord_DISTR.ini', 'NitesDremoraMarkynaz_DISTR.ini'): continue
    t = open(f, encoding='utf-8', errors='replace').read().lower()
    for key in ("nite's daedric lord outfit", "nite's markynaz outfit", 'northerngodarmorspid.esp', 'xtudo_daedric'):
        if key in t: print('  note', bn, 'also uses', key)
print('ALL CHECKS PASSED' if ok else 'SOME CHECKS FAILED')
