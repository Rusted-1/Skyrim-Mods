r"""Who Are You? 1.0: refuse to ship a zip that names the person who built it.

    py -I Tools/privacy_check.py "Outputs/Who Are You 1.0.0.zip"      (package.py runs it on every new zip)

Nothing personal is written here: the Windows user name, PC name and folders are read from this PC each run.
Looks in every file of the zip (text, and the readable text inside binaries) for those, for any email address
and for absolute Windows paths, and checks each .pex header (user must be "Rusted-1", machine empty - see
Tools/scrub_pex.py) and each plugin's author (CNAM). The public handle "Rusted-1" is fine.
"""
import os, re, struct, sys, zipfile

HANDLE = 'Rusted-1'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def terms():
    t = {v for v in (os.environ.get('USERNAME', ''), os.environ.get('COMPUTERNAME', '')) if len(v) >= 3}
    t |= {p for p in (os.environ.get('USERPROFILE', ''), ROOT, os.path.basename(os.path.dirname(os.path.dirname(ROOT)))) if len(p) >= 6}
    return sorted(t - {HANDLE})


EMAIL = re.compile(rb'[A-Za-z0-9._%+-]*[A-Za-z][A-Za-z0-9._%+-]*@[A-Za-z][A-Za-z0-9-]{1,62}(?:\.[A-Za-z0-9-]{2,63})*\.[a-z]{2,12}\b')
WINPATH = re.compile(rb'(?<![A-Za-z])[A-Za-z]:\\[\x20-\x5b\x5d-\x7e]{1,80}\\')     # printable only: mesh bytes aren't paths
PCNAME = re.compile(rb'\b(?:DESKTOP|LAPTOP)-[A-Z0-9]{5,}\b')


def check_zip(path):
    problems = []
    words = [w.encode('utf-8').lower() for w in terms()]
    z = zipfile.ZipFile(path)
    for name in z.namelist():
        if name.endswith('/'):
            continue
        b = z.read(name)
        low = b.lower()
        u16 = b.replace(b'\x00', b'').lower() if b'\x00' in b else b''   # UTF-16 text in binaries
        for w in words:
            if w in low or (u16 and w in u16) or w in name.lower().encode():
                problems.append('%s: contains a name or folder from this PC (%d chars)' % (name, len(w)))
        for rx, what in ((EMAIL, 'an email address'), (WINPATH, 'a Windows path'), (PCNAME, 'a PC name')):
            for m in rx.finditer(b):
                if rx is EMAIL and not name.lower().endswith(('.txt', '.md', '.xml', '.json', '.psc', '.html', '.ini', '.dll', '.pex')):
                    continue     # mesh/texture floats can look like an email
                problems.append('%s: %s: %r' % (name, what, m.group(0)[:60]))
        if b[:4] == b'\xfa\x57\xc0\xde':
            pos, hdr = 16, []
            for _ in range(3):
                n = struct.unpack_from('>H', b, pos)[0]; hdr.append(b[pos + 2:pos + 2 + n]); pos += 2 + n
            if hdr[1] != HANDLE.encode() or hdr[2]:
                problems.append('%s: compiler user/PC name still in the header (run Tools/scrub_pex.py)' % name)
        if b[:4] == b'TES4' and b'CNAM' in b[:400]:
            i = b.index(b'CNAM'); n = struct.unpack_from('<H', b, i + 4)[0]
            if b[i + 6:i + 6 + n].rstrip(b'\0') != HANDLE.encode():
                problems.append('%s: plugin author is not %s' % (name, HANDLE))
    return sorted(set(problems))


if __name__ == '__main__':
    p = check_zip(sys.argv[1])
    print('\n'.join(['PRIVACY PROBLEMS:'] + [' - ' + x for x in p]) if p else 'privacy check: no names, emails, paths or PC names')
    sys.exit(1 if p else 0)
