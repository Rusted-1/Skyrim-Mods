"""Rechecks the built patch against the installed game (read only)."""
import os, sys, struct, re, runpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import Plugin
DATA, BUILD, PTXT = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
CHANNELS = sys.argv[4] if len(sys.argv) > 4 else os.path.join(HERE, "armor_channels.py")
PL80 = sys.argv[5] if len(sys.argv) > 5 else os.path.join(HERE, "armor_plugins.txt")
NAME = 'LLA_CloaksTailsHuntsmen'
ok = True
def check(c, m):
    global ok; print(('  ok   ' if c else '  FAIL ') + m); ok &= bool(c)
raw = open(os.path.join(BUILD, NAME + '.esp'), 'rb').read(); p = Plugin(os.path.join(BUILD, NAME + '.esp'))
print('Plugin')
check(struct.unpack_from('<i', raw, raw.index(b'HEDR') + 10)[0] == len(p.records), 'HEDR count = %d' % len(p.records))
check(p.header_flags & 0x200, 'ESL flag'); check(dict(p.header_subs).get('CNAM') == b'Rusted-1\0', 'author Rusted-1')
active = [l[1:].strip().lower() for l in open(PTXT, encoding='utf-8', errors='replace') if l.startswith('*')]
pos = [active.index(m.lower()) if m.lower() in active else -1 for m in p.masters[1:]]
check(all(x >= 0 for x in pos), 'all masters active: %s' % p.masters)
check(pos == sorted(pos), 'masters listed in load order')
check(all(r.formid >> 24 == len(p.masters) and 0x800 <= r.formid & 0xFFFFFF <= 0xFFF for r in p.records), 'own IDs in ESL range 0x800-0xFFF')
check(len({r.edid for r in p.records}) == len(p.records), 'EditorIDs unique')
mp = {m: Plugin(os.path.join(DATA, m), types={'ARMO', 'ARMA', 'LVLI'}) for m in p.masters}
own = {r.formid: r for r in p.records}
def target(f):
    i = f >> 24
    if i == len(p.masters): return own.get(f)
    m = mp[p.masters[i]]; me = len(m.masters)
    return next((r for r in m.records if r.formid == (me << 24 | f & 0xFFFFFF)), None)
BEAST = {0x13740, 0x13745, 0x8883A, 0x88845}
for r in p.records:
    ent = [(struct.unpack_from('<H', d)[0], struct.unpack_from('<I', d, 4)[0]) for d in r.all('LVLO')]
    tg = [target(f) for _, f in ent]
    good = all(t is not None and t.type in ('ARMO', 'LVLI') and not (t.type == 'ARMO' and t.flags & 4) for t in tg)
    srt = [l for l, _ in ent] == sorted(l for l, _ in ent)
    cnt = r.get('LLCT')[0] == len(ent)
    tail_ok = True
    if r.edid.startswith('LLA_Tails'):
        tm = mp['TailArmors.esp']; arma = {a.formid: a for a in tm.records if a.type == 'ARMA'}
        for t in tg:
            if t.type == 'ARMO':
                for mf in t.all('MODL'):
                    a = arma[struct.unpack('<I', mf)[0]]
                    races = {struct.unpack('<I', d)[0] & 0xFFFFFF for s, d in a.subs if s in ('RNAM', 'MODL')}
                    tail_ok &= races <= BEAST
    check(good and srt and cnt and tail_ok, '%-30s %2d entries, all real playable items, sorted, LLCT ok%s' % (r.edid, len(ent), ', tails fit beast races only' if r.edid.startswith('LLA_Tails') else ''))
print('SkyPatcher')
sk = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'LVLI'}); skl = {r.formid: r for r in sk.records}
sys.argv = ['x', DATA, PTXT, PL80, os.path.join(os.environ.get('TEMP', '.'), 'lla_check_channels.csv')]
kids = runpy.run_path(CHANNELS)['kids']      # winning lists incl. every SkyPatcher addition already installed
n = 0
for line in open(os.path.join(BUILD, 'SKSE', 'Plugins', 'SkyPatcher', 'leveledList', NAME + '.ini'), encoding='utf-8'):
    if not line.startswith('filterByLLs='): continue
    m = re.match(r'filterByLLs=Skyrim\.esm\|([0-9A-F]+):addToLLs=(.*)$', line.strip())
    L = int(m.group(1), 16); adds = [a.strip() for a in m.group(2).split(',')]
    fids = [int(re.match(re.escape(NAME) + r'\.esp\|([0-9A-F]+)~(\d+)~1$', a).group(1), 16) for a in adds]
    have = len(kids.get(('skyrim.esm', L), []))
    check(L in skl and all((len(p.masters) << 24 | f) in own for f in fids) and have + len(adds) <= 255,
          '%-36s +%2d (list now holds %d, limit 255)' % (skl[L].edid, len(adds), have + len(adds))); n += 1
print('SPID')
fact_race = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'FACT', 'RACE'}); fr = {r.formid: r.type for r in fact_race.records}
for line in open(os.path.join(BUILD, NAME + '_DISTR.ini'), encoding='utf-8-sig'):
    if not line.startswith('Item'): continue
    f = line.strip().split('=', 1)[1].strip().split('|')
    item = int(f[0].split('~')[0], 16)
    pairs = [x.split('+') for x in f[2].split(',')]
    okp = all(len(pr) == 2 and fr.get(int(pr[0].split('~')[0], 16)) == 'FACT' and int(pr[1].split('~')[0], 16) in BEAST for pr in pairs)
    check(len(f) == 7 and (len(p.masters) << 24 | item) in own and okp and len(pairs) == 4,
          '%-24s every rule = faction AND a beast race (4 races), chance %s%%' % (own[len(p.masters) << 24 | item].edid, f[6]))
print('ALL CHECKS PASSED' if ok else 'SOME CHECKS FAILED')
