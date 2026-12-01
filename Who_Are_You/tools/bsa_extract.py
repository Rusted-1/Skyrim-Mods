"""Minimal Skyrim SE BSA (v105) extractor. Usage: bsa_extract.py archive.bsa outdir [substring-filter ...]"""
import sys, os, struct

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

def main():
    path, outdir = sys.argv[1], sys.argv[2]
    filters = [f.lower() for f in sys.argv[3:]]
    b = open(path, 'rb').read()
    magic, ver, off, aflags, nfold, nfile, tfold, tfile, fflags = struct.unpack_from('<4sIIIIIIII', b, 0)
    assert magic == b'BSA\0' and ver == 105, (magic, ver)
    compressed_default = bool(aflags & 0x4)
    embed_names = bool(aflags & 0x100)
    folders = []
    p = off
    for _ in range(nfold):
        h, cnt, pad, foff = struct.unpack_from('<QIIQ', b, p)
        folders.append(cnt)
        p += 24
    entries = []
    for cnt in folders:
        ln = b[p]; fname = b[p+1:p+ln].rstrip(b'\0').decode('latin1'); p += 1 + ln
        for _ in range(cnt):
            h, size, foff = struct.unpack_from('<QII', b, p); p += 16
            entries.append([fname, None, size, foff])
    # file name block
    for e in entries:
        end = b.index(b'\0', p)
        e[1] = b[p:end].decode('latin1'); p = end + 1
    n = 0
    for folder, name, size, foff in entries:
        full = folder + '\\' + name
        if filters and not any(f in full.lower() for f in filters):
            continue
        comp = compressed_default ^ bool(size & 0x40000000)
        size &= 0x3FFFFFFF
        data = b[foff:foff+size]
        if embed_names:
            l = data[0]; data = data[1+l:]
        if comp:
            data = lz4_frame(data[4:])
        dst = os.path.join(outdir, *full.split('\\'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(data)
        n += 1
    print('extracted', n)

main()
