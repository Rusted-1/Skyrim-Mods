"""Decode vanilla PERK records (entry points, conditions, values) - research aid for the perk builder.

    py -I Tools/perk_dump.py EDID [EDID ...]        full detail of those perks
    py -I Tools/perk_dump.py --entry-points         every entry point index with example perks
    py -I Tools/perk_dump.py --functions            every condition function index with example perks
"""
import os, sys, struct, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import Plugin

DATA = r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data'
sk = Plugin(os.path.join(DATA, 'Skyrim.esm'))
by_id = {r.formid: r for r in sk.records}

def name(fid):
    r = by_id.get(fid)
    return '%s(%s)' % (r.edid, r.type) if r else hex(fid)

def ctda(d):
    op = d[0]
    func = struct.unpack_from('<H', d, 8)[0]
    p1, p2, runon, ref = struct.unpack_from('<IIII', d, 12)
    comp = '%s' % (name(struct.unpack_from('<I', d, 4)[0]) if op & 0x04 else round(struct.unpack_from('<f', d, 4)[0], 4))
    ops = ['==', '!=', '>', '>=', '<', '<='][op >> 5]
    flags = ('OR ' if op & 1 else 'AND') + (' useglobal' if op & 4 else '')
    return 'f%-4d p1=%s p2=%s %s %s  [%s] runon=%d' % (func, name(p1) if p1 > 0xFFF else p1, name(p2) if p2 > 0xFFF else p2,
                                                     ops, comp, flags, runon)

def decode(r):
    out, i, subs = [], 0, r.subs
    in_entry = False
    for sig, d in subs:
        if sig == 'PRKE':
            t, rank, prio = d[0], d[1], d[2]
            out.append('  PRKE type=%d rank=%d prio=%d' % (t, rank, prio)); in_entry = True; etype = t
        elif sig == 'DATA' and in_entry:
            if etype == 2:
                out.append('    entry point=%d function=%d tabs=%d' % (d[0], d[1], d[2]))
            elif etype == 1:
                out.append('    ability %s' % name(struct.unpack('<I', d)[0]))
            else:
                out.append('    quest data %s' % d.hex())
        elif sig == 'DATA':
            out.append('  DATA %s' % d.hex())
        elif sig == 'PRKC':
            out.append('    tab %d:' % d[0])
        elif sig == 'CTDA':
            out.append('      ' + ctda(d))
        elif sig == 'EPFT':
            out.append('    EPFT %d' % d[0])
        elif sig == 'EPFD':
            vals = [round(v, 4) for v in struct.unpack('<%df' % (len(d) // 4), d)] if len(d) % 4 == 0 else d.hex()
            out.append('    EPFD %s  (raw %s)' % (vals, d.hex()))
        elif sig in ('EPF2', 'EPF3'):
            out.append('    %s %s' % (sig, d.hex()))
        elif sig == 'PRKF':
            out.append('  PRKF'); in_entry = False
        elif sig in ('EDID',):
            pass
        else:
            out.append('  %s %s' % (sig, d.hex()[:80]))
    return '\n'.join(out)

perks = [r for r in sk.records if r.type == 'PERK']
args = sys.argv[1:]
if args and args[0] == '--entry-points':
    ex = collections.defaultdict(list)
    for r in perks:
        etype = None
        for sig, d in r.subs:
            if sig == 'PRKE':
                etype = d[0]
            elif sig == 'DATA' and etype == 2:
                ex[d[0]].append('%s/f%d' % (r.edid, d[1])); etype = None
    for k in sorted(ex):
        print('%3d  %3d perks  %s' % (k, len(ex[k]), ', '.join(ex[k][:5])))
elif args and args[0] == '--functions':
    ex = collections.defaultdict(list)
    for r in perks + [x for x in sk.records if x.type in ('MGEF', 'SPEL')]:
        for sig, d in r.subs:
            if sig == 'CTDA':
                f = struct.unpack_from('<H', d, 8)[0]
                p1 = struct.unpack_from('<I', d, 12)[0]
                if len(ex[f]) < 4:
                    ex[f].append('%s:%s' % (r.edid, name(p1) if p1 > 0xFFF else p1))
    for k in sorted(ex):
        print('%4d  %s' % (k, ' | '.join(ex[k])))
else:
    for e in args:
        r = sk.by_edid(e, 'PERK') or sk.by_edid(e)
        if not r:
            print('== %s: not found' % e); continue
        print('== %s %s %s' % (r.edid, r.type, hex(r.formid)))
        print(decode(r) if r.type == 'PERK' else r.subs)
