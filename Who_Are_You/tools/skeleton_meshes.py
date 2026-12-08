r"""Who Are You? 0.21.2 / 0.22.1: armor meshes the armies' skeletons can wear.

    py -I Tools/skeleton_meshes.py

Vanilla's skeleton rig (Actors\Draugr\Character Assets\skeleton.nif) names its left foot bone
"NPC L Foot [LLft ]", but human armor is skinned to "NPC L Foot [Lft ]". On a skeleton, every part of a
boot, cuirass or robe weighted to that bone stays where a human's foot would be (Rusted-1, 0.21.1: "the orc
boots don't fit on the feet"). This copies each such mesh the Legion wears (the male _0 and _1 weights)
out of vanilla's own archives (Skyrim - Meshes0/1.bsa, never another mod's replacer), renames that one
bone, and writes it to Meshes\WhoAreYou\Skeleton\<vanilla path>. Tools/skeleton_meshes.json lists them;
build_plugins.py points the fitted armatures at them. Reads the game's Data folder only; writes only into
the project. Run again when the Legion's (or the Swarm's) armor changes.

0.22.1 (Rusted-1's first Swarm test: "some of them just straight up have human skin/parts on them"): many
vanilla armor meshes carry the bare human skin they leave showing (arms, hands, the body under a robe) as
shapes drawn with the skin-tint shader and the human body texture. A skeleton's own bones are one mesh in
the head slot (SkinSkeleton), drawn under any armor, so those human parts were drawn over its bones. Each
mesh with such shapes is copied too, with them hidden (the shape's Hidden flag), so the bones show through.
"""
import os, sys, struct, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import Plugin
import bonuses

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DATA = r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data'
OUT = os.path.join(ROOT, 'Meshes', 'WhoAreYou', 'Skeleton')
MAP = os.path.join(ROOT, 'Tools', 'skeleton_meshes.json')
HUMAN, SKELETON = b'NPC L Foot [Lft ]', b'NPC L Foot [LLft ]'
SKIN_TINT = 5          # BSLightingShaderProperty shader type: skin (drawn with the human body texture)
HIDDEN = 0x1           # NiAVObject flag: not drawn

def lz4_block(src, out):
    i = 0
    while i < len(src):
        tok = src[i]; i += 1
        lit = tok >> 4
        if lit == 15:
            while True:
                x = src[i]; i += 1; lit += x
                if x != 255: break
        out += src[i:i+lit]; i += lit
        if i >= len(src): break
        offs = src[i] | (src[i+1] << 8); i += 2
        ml = tok & 15
        if ml == 15:
            while True:
                x = src[i]; i += 1; ml += x
                if x != 255: break
        ml += 4
        start = len(out) - offs
        for k in range(ml):
            out.append(out[start + k])

def lz4_frame(d):
    assert struct.unpack_from('<I', d, 0)[0] == 0x184D2204
    flg = d[4]; bd = d[5]
    p = 6 + (8 if flg & 0x08 else 0) + (4 if flg & 0x01 else 0) + 1
    out = bytearray()
    while True:
        bs = struct.unpack_from('<I', d, p)[0]; p += 4
        if bs == 0: break
        raw = bs & 0x80000000; bs &= 0x7FFFFFFF
        blk = d[p:p+bs]; p += bs
        if raw: out += blk
        else: lz4_block(blk, out)
        if flg & 0x10: p += 4
    return bytes(out)



def bsa_files(path, wanted):
    """{lower-case path: bytes} for the wanted files (paths under meshes, lower case) in a SE BSA (v105)."""
    b = open(path, 'rb').read()
    magic, ver, off, aflags, nfold, nfile, tfold, tfile, fflags = struct.unpack_from('<4sIIIIIIII', b, 0)
    assert magic == b'BSA\0' and ver == 105, (magic, ver)
    compressed_default, embed_names = bool(aflags & 0x4), bool(aflags & 0x100)
    counts, p = [], off
    for _ in range(nfold):
        counts.append(struct.unpack_from('<QIIQ', b, p)[1]); p += 24
    entries = []
    for cnt in counts:
        ln = b[p]; folder = b[p + 1:p + ln].rstrip(b'\0').decode('latin1'); p += 1 + ln
        for _ in range(cnt):
            h, size, foff = struct.unpack_from('<QII', b, p); p += 16
            entries.append([folder, None, size, foff])
    for e in entries:
        end = b.index(b'\0', p); e[1] = b[p:end].decode('latin1'); p = end + 1
    found = {}
    for folder, name, size, foff in entries:
        full = (folder + '\\' + name).lower()
        if full not in wanted:
            continue
        comp = compressed_default ^ bool(size & 0x40000000)
        data = b[foff:foff + (size & 0x3FFFFFFF)]
        if embed_names:
            data = data[1 + data[0]:]
        found[full] = lz4_frame(data[4:]) if comp else data
    return found

def rename_bone(nif):
    """The nif with HUMAN renamed to SKELETON in its header's string table, or None if it hasn't it.
    Blocks refer to strings by index, so only the table (and its longest-string field) changes."""
    p = nif.index(b'\n') + 1 + 9
    nblocks = struct.unpack_from('<I', nif, p)[0]; p += 4
    bsver = struct.unpack_from('<I', nif, p)[0]; p += 4
    for _ in range(3 if bsver < 131 else 2):
        p += 1 + nif[p]
    ntypes = struct.unpack_from('<H', nif, p)[0]; p += 2
    for _ in range(ntypes):
        p += 4 + struct.unpack_from('<I', nif, p)[0]
    p += 6 * nblocks
    nstr, longest = struct.unpack_from('<II', nif, p)
    q, table, hit = p + 8, [], False
    for _ in range(nstr):
        n = struct.unpack_from('<I', nif, q)[0]; s = nif[q + 4:q + 4 + n]; q += 4 + n
        if s == HUMAN:
            s, hit = SKELETON, True
        table.append(s)
    if not hit:
        return None
    body = struct.pack('<II', nstr, max(longest, max(len(s) for s in table))) + b''.join(struct.pack('<I', len(s)) + s for s in table)
    return nif[:p] + body + nif[q:]

def blocks(nif):
    """[(type, offset, size)] of a Skyrim SE nif's blocks (0.22.1)."""
    p = nif.index(b'\n') + 1 + 9
    nblocks = struct.unpack_from('<I', nif, p)[0]; p += 4
    bsver = struct.unpack_from('<I', nif, p)[0]; p += 4
    for _ in range(3 if bsver < 131 else 2):
        p += 1 + nif[p]
    ntypes = struct.unpack_from('<H', nif, p)[0]; p += 2
    types = []
    for _ in range(ntypes):
        n = struct.unpack_from('<I', nif, p)[0]; types.append(nif[p + 4:p + 4 + n].decode()); p += 4 + n
    tidx = struct.unpack_from('<%dH' % nblocks, nif, p); p += 2 * nblocks
    sizes = struct.unpack_from('<%dI' % nblocks, nif, p); p += 4 * nblocks
    nstr = struct.unpack_from('<I', nif, p)[0]; p += 8
    for _ in range(nstr):
        p += 4 + struct.unpack_from('<I', nif, p)[0]
    p += 4 + 4 * struct.unpack_from('<I', nif, p)[0]          # groups
    out = []
    for i in range(nblocks):
        out.append((types[tidx[i]], p, sizes[i])); p += sizes[i]
    assert p <= len(nif), (p, len(nif))
    return out

def skin_shapes(nif):
    """[(offset of the shape's flags, flags)] for each BSTriShape drawn with the skin-tint shader (0.22.1).
    BSTriShape (Skyrim SE): name, extra data, controller, flags, translation, rotation, scale, collision,
    bounding sphere, skin, shader property; BSLightingShaderProperty starts with its shader type."""
    bl, out = blocks(nif), []
    for t, off, size in bl:
        if t not in ('BSTriShape', 'BSSubIndexTriShape'):
            continue
        p = off + 4                                             # name
        p += 4 + 4 * struct.unpack_from('<I', nif, p)[0]        # extra data
        p += 4                                                  # controller
        flags_at = p
        p += 4 + 12 + 36 + 4 + 4 + 16 + 4                       # flags .. skin
        shader = struct.unpack_from('<i', nif, p)[0]
        if 0 <= shader < len(bl) and bl[shader][0] == 'BSLightingShaderProperty' \
           and struct.unpack_from('<I', nif, bl[shader][1])[0] == SKIN_TINT:
            out.append((flags_at, struct.unpack_from('<I', nif, flags_at)[0]))
    return out

def hide_skin(nif):
    """(the nif with every skin-tint shape hidden, how many) (0.22.1)."""
    shapes = skin_shapes(nif)
    if not shapes:
        return nif, 0
    b = bytearray(nif)
    for at, flags in shapes:
        struct.pack_into('<I', b, at, flags | HIDDEN)
    return bytes(b), len(shapes)

def armor_models():
    """The male model of each armor piece the skeletons wear (the human armature, as build_plugins picks)."""
    sk = Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'ARMO', 'ARMA', 'RACE'})
    by_id = {r.formid: r for r in sk.records}
    human = sk.by_edid('DefaultRace', 'RACE').formid
    pieces = {a for units in (getattr(bonuses, 'LEGION_UNITS', {}), getattr(bonuses, 'SWARM_UNITS', {}))
              for v in units.values() for a in v[3]}
    models = set()
    for a in sorted(pieces):
        aas = [by_id[struct.unpack('<I', d)[0]] for s, d in sk.by_edid(a, 'ARMO').subs if s == 'MODL' and len(d) == 4]
        aa = next((x for x in aas if struct.unpack('<I', x.get('RNAM'))[0] == human), aas[0])
        models.add(aa.get('MOD2').split(b'\0')[0].decode())
    return sorted(models)

def main():
    models = armor_models()
    wanted = {}
    for m in models:
        for w in ('_0', '_1'):
            if m.lower().endswith(('_0.nif', '_1.nif')):
                wanted[('meshes\\' + m[:-6] + w + '.nif').lower()] = m
        wanted.setdefault(('meshes\\' + m).lower(), m)
    found = {}
    for bsa in ('Skyrim - Meshes0.bsa', 'Skyrim - Meshes1.bsa'):
        found.update(bsa_files(os.path.join(DATA, bsa), set(wanted)))
    changed = {}
    if os.path.isdir(OUT):
        import shutil
        shutil.rmtree(OUT)                                      # 0.22.1: no stale copies left to package
    for full in sorted(wanted):
        if full not in found:
            continue
        renamed = rename_bone(found[full])
        nif, hidden = hide_skin(renamed or found[full])
        if renamed is None and not hidden:
            continue
        rel = full[len('meshes\\'):]
        dst = os.path.join(OUT, *rel.split('\\'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(nif)
        changed[wanted[full]] = 'WhoAreYou\\Skeleton\\' + wanted[full]
        print('fixed', rel, '(foot bone)' if renamed else '', '(%d skin shapes hidden)' % hidden if hidden else '')
    missing = sorted(m for m in models if ('meshes\\' + m).lower() not in found)
    if missing:
        print('not in the archives:', missing)
    json.dump(dict(sorted(changed.items())), open(MAP, 'w'), indent=1)
    print('%d models, %d need the fix, written to %s' % (len(models), len(changed), MAP))

if __name__ == '__main__':
    main()
