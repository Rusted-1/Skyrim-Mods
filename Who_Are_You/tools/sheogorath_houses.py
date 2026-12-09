"""Stage 6c (0.32.0): the houses Sheogorath's pact can send you to (Docs/Stage6_Daedric_Pacts_Spec.md).

Reads Skyrim.esm (read only) and writes SKSE/Plugins/WhoAreYou/sheogorath_houses.json: one row per town house
(an interior cell whose location is a LocTypeHouse, not a player home, inn or store, and not a jail, barracks,
cellar, crypt and the like): [the house's own load door (Skyrim.esm local FormID), the offset from that door to
where the game puts you when you walk in (dx, dy, dz), the facing there (degrees), the cell's editor id].
Load doors are persistent references, so a script can reach them while their town isn't loaded.
WAY_PlayerAlias.SheogorathTeleport: PlayerRef.MoveTo(door, dx, dy, dz), then SetAngle(0, 0, facing).
Run: py -I Tools/sheogorath_houses.py
"""
import json, math, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from esp import Plugin
DATA = r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data'
SKIP = ('Jail', 'Barracks', 'HalloftheDead', 'Catacombs', 'Meadery', 'Cellar', 'Basement', 'Blacksmith', 'Stables',
        'Lighthouse', 'MercerFrey', 'Treasury', 'Bunkhouse', 'Orphanage', 'Calixto', 'JarlsLonghouse')   # not "a person's house", or quest places

def main():
    p = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'CELL', 'WRLD', 'LCTN', 'KYWD'})   # WRLD: the outside doors
    kw = {r.edid: r.formid for r in p.records if r.type == 'KYWD'}
    loc = {r.formid: r for r in p.records if r.type == 'LCTN'}
    cells = {r.formid: r for r in p.records if r.type == 'CELL'}
    def keywords(l):
        d = l.get('KWDA')
        return set(struct.unpack('<%dI' % (len(d) // 4), d)) if d else set()
    def cell_of(r):
        cid = None
        for gtype, label in r.path:
            if gtype in (6, 8, 9, 10):
                cid = struct.unpack('<I', label)[0]
        return cells.get(cid)
    bad = {kw['LocTypePlayerHouse'], kw['LocTypeInn'], kw['LocTypeStore']}
    doors = [r for r in p.records if r.type == 'REFR' and r.get('XTEL')]
    arrive = {}   # interior door -> (x, y, z, rot z) where its outside door puts you
    for r in doors:
        x = r.get('XTEL')
        dest = struct.unpack_from('<I', x, 0)[0]
        arrive[dest] = struct.unpack_from('<6f', x, 4)
    rows, seen = [], set()
    for r in doors:
        c = cell_of(r)
        if not c or not (struct.unpack_from('<H', c.get('DATA'), 0)[0] & 1) or c.edid in seen:
            continue
        xl = c.get('XLCN')
        l = loc.get(struct.unpack('<I', xl)[0]) if xl else None
        if not l or kw['LocTypeHouse'] not in keywords(l) or keywords(l) & bad or any(s in c.edid for s in SKIP):
            continue
        if not (r.flags & 0x400) or r.formid not in arrive:
            continue
        px, py, pz = struct.unpack_from('<3f', r.get('DATA'), 0)
        ax, ay, az, _rx, _ry, rz = arrive[r.formid]
        seen.add(c.edid)
        rows.append([r.formid & 0xFFFFFF, round(ax - px, 1), round(ay - py, 1), round(az - pz, 1),
                     round(math.degrees(rz) % 360.0, 1), c.edid])
    rows.sort(key=lambda row: row[5])
    out = os.path.join(HERE, '..', 'SKSE', 'Plugins', 'WhoAreYou', 'sheogorath_houses.json')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rows, f, indent=0)
    print('wrote %s: %d houses' % (os.path.normpath(out), len(rows)))

if __name__ == '__main__':
    main()
