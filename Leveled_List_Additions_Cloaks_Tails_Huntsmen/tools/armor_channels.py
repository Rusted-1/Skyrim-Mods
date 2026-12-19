# Usage (read only):  py -I armor_channels.py "<game>\Data" "%LOCALAPPDATA%\Skyrim Special Edition\plugins.txt" plugins.txt out.csv
#   plugins.txt here = one armor plugin name per line (the plugins to report on).
# One CSV row per plugin: pieces (playable ARMO it owns), how many reach other mods' leveled lists (nested, winning
# records + SkyPatcher add/remove), NPC outfits/inventories (own vs other mods), containers, SPID Item/Outfit/DeathItem,
# SkyPatcher outfit/NPC/container rules, Base Object Swapper swaps, and loose .pex scripts that call LeveledItem.AddForm.
# Blind spot: scripts packed in a BSA (Immersive Armors' Ecks_IADistributionScript) - check those by hand.
# Also importable: runpy.run_path(this) returns kids / parents / ancestors / kind / edid2key / spid_hits / npc_users.
"""Every way each armor plugin's pieces reach the game world.

Channels: leveled lists (plugins + SkyPatcher add/remove, nested), NPC outfits/inventories,
containers/merchants, SPID (Item/Outfit/DeathItem), SkyPatcher outfit/npc/container rules,
Base Object Swapper world swaps, Papyrus scripts that call LeveledItem.AddForm.
"""
import os, re, struct, sys, zlib, glob, csv, json
from collections import defaultdict

DATA, PTXT, PLUGLIST, OUT = sys.argv[1:5]
present = {f.lower(): f for f in os.listdir(DATA)}
BASE = ['Skyrim.esm', 'Update.esm', 'Dawnguard.esm', 'HearthFires.esm', 'Dragonborn.esm']
ccc = os.path.join(os.path.dirname(DATA), 'Skyrim.ccc')
cc = [l.strip() for l in open(ccc) if l.strip() and l.strip().lower() in present] if os.path.exists(ccc) else []
active = [l[1:].strip() for l in open(PTXT, encoding='utf-8', errors='replace') if l.startswith('*')]
order, seen = [], set()
for p in BASE + cc + active:
    if p.lower() in present and p.lower() not in seen:
        seen.add(p.lower()); order.append(present[p.lower()])
targets = [l.strip() for l in open(PLUGLIST, encoding='utf-8') if l.strip()]
tset = {t.lower() for t in targets}

def header(path):
    with open(path, 'rb') as fh:
        h = fh.read(24); size, flags = struct.unpack('<II', h[4:12]); body = fh.read(size)
    ms, i = [], 0
    while i < len(body):
        t = body[i:i + 4]; s = struct.unpack('<H', body[i + 4:i + 6])[0]
        if t == b'MAST': ms.append(body[i + 6:i + 6 + s].rstrip(b'\0').decode('cp1252'))
        i += 6 + s
    return ms, flags, 24 + size

infos = [(p,) + header(os.path.join(DATA, p)) for p in order]
infos.sort(key=lambda x: 0 if (x[2] & 1 or x[0].lower().endswith('.esm')) else 1)
flags_of = {p.lower(): fl for p, ms, fl, off in infos}
masters_of = {p.lower(): [m.lower() for m in ms] for p, ms, fl, off in infos}

kids = {}                      # LVLI/OTFT/CONT key -> list of child keys (winning record)
kind = {}                      # key -> record type
npcs = {}                      # NPC key -> (doft, cnto list)
armo_own = defaultdict(set)
edid2key = {}
for p, ms, fl, off in infos:
    own = p.lower(); ml = [m.lower() for m in ms]
    g = lambda fid: ((ml[fid >> 24] if (fid >> 24) < len(ml) else own), fid & 0xFFFFFF)
    path = os.path.join(DATA, p); end = os.path.getsize(path)
    with open(path, 'rb') as fh:
        pos = off
        while pos + 24 <= end:
            fh.seek(pos); h = fh.read(24)
            if h[:4] != b'GRUP': break
            gs = struct.unpack('<I', h[4:8])[0]; lab = h[8:12]
            if lab in (b'LVLI', b'OTFT', b'ARMO', b'NPC_', b'CONT'):
                blob = fh.read(gs - 24); i = 0
                while i + 24 <= len(blob):
                    t = blob[i:i + 4]; sz, rfl, fid = struct.unpack('<III', blob[i + 4:i + 16])
                    if t == b'GRUP': i += 24; continue
                    d = blob[i + 24:i + 24 + sz]; i += 24 + sz
                    if rfl & 0x20: continue
                    if rfl & 0x40000:
                        try: d = zlib.decompress(d[4:])
                        except Exception: continue
                    key = g(fid); T = t.decode(); ch = []; doft = None; j = 0
                    while j + 6 <= len(d):
                        st = d[j:j + 4]; s = struct.unpack('<H', d[j + 4:j + 6])[0]; sd = d[j + 6:j + 6 + s]; j += 6 + s
                        if st == b'EDID': edid2key[sd.rstrip(b'\0').decode('cp1252', 'replace').lower()] = key
                        elif st == b'LVLO' and len(sd) >= 8: ch.append(g(struct.unpack('<I', sd[4:8])[0]))
                        elif st == b'INAM' and T == 'OTFT': ch = [g(struct.unpack('<I', sd[q:q + 4])[0]) for q in range(0, len(sd) - 3, 4)]
                        elif st == b'CNTO' and len(sd) >= 4: ch.append(g(struct.unpack('<I', sd[:4])[0]))
                        elif st == b'DOFT': doft = g(struct.unpack('<I', sd[:4])[0])
                    kind[key] = T
                    if T == 'ARMO':
                        if key[0] == own and not rfl & 0x4: armo_own[own].add(key)
                    elif T == 'NPC_': npcs[key] = (doft, ch)
                    else: kids[key] = ch
            pos += gs

def resolve(tok):
    tok = tok.strip().strip('"')
    m = re.match(r'^(.+?\.es[pml])\s*\|\s*(?:0x)?([0-9A-Fa-f]+)', tok)
    if m: return (m.group(1).strip().lower(), int(m.group(2), 16) & 0xFFFFFF)
    m = re.match(r'^(?:0x)?([0-9A-Fa-f]+)\s*~\s*(.+?\.es[pml])', tok)
    if m: return (m.group(2).strip().lower(), int(m.group(1), 16) & 0xFFFFFF)
    return edid2key.get(tok.lower())

# ---- SkyPatcher edits to lists and outfits ----
sky_extra = defaultdict(set)   # channel notes per resolved form
for f in glob.glob(os.path.join(DATA, 'SKSE', 'Plugins', 'SkyPatcher', '**', '*.ini'), recursive=True):
    rel = os.path.relpath(f, os.path.join(DATA, 'SKSE', 'Plugins', 'SkyPatcher'))
    for ln in open(f, encoding='utf-8', errors='replace'):
        ln = ln.strip()
        if not ln or ln[0] in ';#/': continue
        parts = dict()
        for seg in ln.split(':'):
            if '=' in seg:
                k, v = seg.split('=', 1); parts[k.strip().lower()] = v
        def forms(v): return [resolve(x.split('~')[0]) for x in v.split(',') if x.strip()]
        if 'filterbylls' in parts:
            lists = [x for x in forms(parts['filterbylls']) if x]
            for key in ('addtolls', 'addoncetolls'):
                if key in parts:
                    for it in forms(parts[key]):
                        if it:
                            for L in lists: kids.setdefault(L, []).append(it)
            if 'removefromlls' in parts:
                rem = set(x for x in forms(parts['removefromlls']) if x)
                for L in lists:
                    if L in kids: kids[L] = [c for c in kids[L] if c not in rem]
        if 'filterbyoutfits' in parts:
            outs = [x for x in forms(parts['filterbyoutfits']) if x]
            for key in ('formstoadd', 'add'):
                if key in parts:
                    for it in forms(parts[key]):
                        if it:
                            for O in outs: kids.setdefault(O, []).append(it)
        if 'filterbycontainers' in parts and 'addtocontainers' in parts:
            for it in forms(parts['addtocontainers']):
                if it: sky_extra[it].add('container:' + rel)
        if 'filterbynpcs' in parts:
            for key, v in parts.items():
                if key in ('outfitdefault', 'outfitsleep', 'deathitem', 'itemstoadd', 'additems', 'formstoadd'):
                    for it in forms(v):
                        if it: sky_extra[it].add('npc:' + rel)

# ---- parents ----
parents = defaultdict(set)
for k, ch in kids.items():
    for c in ch: parents[c].add(k)
def ancestors(k):
    seen, st = set(), [k]
    while st:
        x = st.pop()
        for p in parents.get(x, ()):
            if p not in seen: seen.add(p); st.append(p)
    return seen
def descendants(k):
    seen, st = set(), [k]
    while st:
        x = st.pop()
        for c in kids.get(x, ()):
            if c not in seen: seen.add(c); st.append(c)
    return seen

# NPC users of outfits / inventories
npc_users = defaultdict(set)
for nk, (doft, cnto) in npcs.items():
    for r in ([doft] if doft else []) + cnto: npc_users[r].add(nk[0])

# ---- SPID ----
spid_hits = defaultdict(set)
for f in glob.glob(os.path.join(DATA, '*_DISTR.ini')):
    for ln in open(f, encoding='utf-8', errors='replace'):
        s = ln.split(';')[0].strip()
        m = re.match(r'(?i)^(Outfit|Item|DeathItem)\s*=\s*([^|]+)', s)
        if not m: continue
        k = resolve(m.group(2))
        if not k: continue
        for x in {k} | descendants(k):
            if kind.get(x) == 'ARMO': spid_hits[x].add(f'{m.group(1)}:{os.path.basename(f)}')
for k, notes in list(sky_extra.items()):
    for x in {k} | descendants(k):
        if kind.get(x) == 'ARMO' and x != k: sky_extra[x] |= notes

# ---- BOS swaps ----
bos_hits = defaultdict(set)
for f in glob.glob(os.path.join(DATA, '*_SWAP.ini')):
    for ln in open(f, encoding='utf-8', errors='replace'):
        s = ln.split(';')[0].strip()
        if '|' not in s or s.startswith('['): continue
        for tok in re.split(r'[|,]', s)[1:]:
            k = resolve(tok)
            if k and kind.get(k) == 'ARMO': bos_hits[k].add(os.path.basename(f))

# ---- scripts that inject into leveled lists ----
dep = json.load(open(os.path.join(DATA, 'vortex.deployment.json'), encoding='utf-8'))['files']
src_of = {f['relPath'].lower(): f['source'] for f in dep}
files_by_src = defaultdict(list)
for f in dep: files_by_src[f['source']].append(f['relPath'])
def script_injectors(pl):
    srcs = {src_of.get(pl)} | {src_of.get(p) for p, ms in masters_of.items() if pl in ms}
    hits = []
    for s in srcs:
        if not s: continue
        for rp in files_by_src[s]:
            if rp.lower().startswith('scripts\\') and rp.lower().endswith('.pex'):
                try: b = open(os.path.join(DATA, rp), 'rb').read().lower()
                except OSError: continue
                if b'addform' in b and b'leveleditem' in b and b'dlcdetection' not in rp.lower().encode(): hits.append(os.path.basename(rp))
    return hits

rows = []
for t in targets:
    pl = t.lower()
    if pl not in flags_of: continue
    pieces = armo_own.get(pl, set())
    c = defaultdict(int); via = defaultdict(set)
    for a in pieces:
        anc = ancestors(a)
        foreign_ll = [x for x in anc if kind.get(x) == 'LVLI' and x[0] != pl]
        if foreign_ll: c['leveled_lists'] += 1; via['leveled_lists'].update(x[0] for x in foreign_ll)
        owners = set().union(*[npc_users.get(x, set()) for x in anc | {a}]) if anc else npc_users.get(a, set())
        if owners: c['npc_gear'] += 1
        if owners - {pl}: c['npc_gear_other_mods'] += 1; via['npc_owner'].update(owners - {pl})
        conts = [x for x in anc if kind.get(x) == 'CONT']
        if conts: c['containers'] += 1
        if [x for x in conts if x[0] != pl]: c['containers_other_mods'] += 1; via['cont_owner'].update(x[0] for x in conts if x[0] != pl)
        if spid_hits.get(a): c['spid'] += 1; via['spid'].update(h.split(':', 1)[1] for h in spid_hits[a])
        if sky_extra.get(a): c['skypatcher_npc_container'] += 1; via['skypatcher_npc_container'].update(sky_extra[a])
        if bos_hits.get(a): c['world_swap'] += 1; via['world_swap'].update(bos_hits[a])
    scr = script_injectors(pl)
    fl = flags_of[pl]
    rows.append({'plugin': present[pl], 'slot': 'Light' if (fl & 0x200 or pl.endswith('.esl')) else 'FULL',
                 'pieces': len(pieces), **{k: c.get(k, 0) for k in ('leveled_lists', 'npc_gear', 'npc_gear_other_mods', 'containers', 'containers_other_mods', 'spid', 'skypatcher_npc_container', 'world_swap')},
                 'script_injection': ' | '.join(sorted(set(scr))[:5]),
                 'll_list_owners': ' | '.join(sorted(via['leveled_lists']))[:300],
                 'spid_files': ' | '.join(sorted(via['spid']))[:200],
                 'swap_files': ' | '.join(sorted(via['world_swap']))[:200],
                 'npc_owners': ' | '.join(sorted(via['npc_owner']))[:200], 'cont_owners': ' | '.join(sorted(via['cont_owner']))[:200],
                 'skypatcher_other': ' | '.join(sorted(via['skypatcher_npc_container']))[:200]})
with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('done', len(rows))
