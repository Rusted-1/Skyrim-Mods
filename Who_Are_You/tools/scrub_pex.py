r"""Who Are You? 1.0: take the builder's Windows user name and PC name out of compiled scripts.

    py -I Tools/scrub_pex.py [folder]      (default: Scripts)

The Papyrus compiler writes the source file's name, the Windows user name and the computer name into every .pex
header. The game never uses the last two, so they become "Rusted-1" and "". The rest of the file is untouched
(a .pex has no absolute offsets, so shortening a header string is safe). Run by Tools/Build-Scripts.ps1.
"""
import os, struct, sys

USER, MACHINE = b'Rusted-1', b''

def scrub(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'\xfa\x57\xc0\xde', path + ': not a Skyrim .pex'
    pos = 4 + 2 + 2 + 8                      # magic, version, game id, compile time
    out = [b[:pos]]
    for i, new in enumerate((None, USER, MACHINE)):   # source file name, user name, machine name
        n = struct.unpack_from('>H', b, pos)[0]
        old = b[pos + 2:pos + 2 + n]
        val = old if new is None else new
        out.append(struct.pack('>H', len(val)) + val)
        pos += 2 + n
    out.append(b[pos:])
    nb = b''.join(out)
    if nb != b:
        open(path, 'wb').write(nb)
        return True
    return False

if __name__ == '__main__':
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Scripts')
    files = [f for f in os.listdir(folder) if f.lower().endswith('.pex')]
    changed = sum(scrub(os.path.join(folder, f)) for f in files)
    print('scrub_pex: %d of %d scripts had a user or PC name; now "Rusted-1"' % (changed, len(files)))
