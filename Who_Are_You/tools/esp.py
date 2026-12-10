"""Tiny Skyrim SE plugin (.esp/.esm/.esl) reader + writer used by Who Are You?'s build tools.

Reader:  Plugin(path) -> .masters, .records (list of Record), .find(formid), .by_edid(edid)
Writer:  build_plugin(...) -> bytes  (see build_plugins.py)
Only what the build needs is implemented; it is not a general editor.
"""
import os, struct, zlib

# ------------------------------------------------------------------ reading
class Record:
    __slots__ = ('type', 'flags', 'formid', 'subs', 'path', 'raw_header')
    def __init__(self, type_, flags, formid, subs, path, raw_header):
        self.type, self.flags, self.formid, self.subs, self.path, self.raw_header = type_, flags, formid, subs, path, raw_header
    def get(self, sig, default=None):
        for s, d in self.subs:
            if s == sig:
                return d
        return default
    def all(self, sig):
        return [d for s, d in self.subs if s == sig]
    @property
    def edid(self):
        d = self.get('EDID')
        return d.rstrip(b'\0').decode('cp1252') if d else ''

def parse_subrecords(data):
    subs, p, big = [], 0, None
    while p < len(data):
        sig = data[p:p+4].decode('latin1')
        size = struct.unpack_from('<H', data, p+4)[0]
        p += 6
        if sig == 'XXXX':
            big = struct.unpack_from('<I', data, p)[0]; p += size; continue
        if big is not None:
            size, big = big, None
        subs.append((sig, data[p:p+size])); p += size
    return subs

class Plugin:
    def __init__(self, path, types=None):
        """types: optional set of top-level group labels to read (e.g. {'SPEL','BOOK'}) - fast for big masters."""
        self.path = path
        self.types = set(types) if types else None
        b = open(path, 'rb').read()
        hsize = struct.unpack_from('<I', b, 4)[0]
        self.header_flags = struct.unpack_from('<I', b, 8)[0]
        hdr = parse_subrecords(b[24:24+hsize])
        self.masters = [d.rstrip(b'\0').decode('cp1252') for s, d in hdr if s == 'MAST']
        self.header_subs = hdr
        self.records = []
        self.groups = []  # (path, label bytes, type)
        self._walk(b, 24 + hsize, len(b), ())
    def _walk(self, b, off, end, path):
        while off < end:
            sig = b[off:off+4].decode('latin1')
            size = struct.unpack_from('<I', b, off+4)[0]
            if sig == 'GRUP':
                label = b[off+8:off+12]; gtype = struct.unpack_from('<i', b, off+12)[0]
                if gtype == 0 and self.types is not None and label.decode('latin1') not in self.types:
                    off += size
                    continue
                gpath = path + ((gtype, label),)
                self.groups.append(gpath)
                self._walk(b, off+24, off+size, gpath)
                off += size
                continue
            flags, formid = struct.unpack_from('<II', b, off+8)
            data = b[off+24:off+24+size]
            if flags & 0x40000:
                data = zlib.decompress(data[4:])
            self.records.append(Record(sig, flags, formid, parse_subrecords(data), path, b[off:off+24]))
            off += 24 + size
    def find(self, formid):
        for r in self.records:
            if r.formid == formid:
                return r
    def by_edid(self, edid, type_=None):
        for r in self.records:
            if r.edid == edid and (type_ is None or r.type == type_):
                return r

# ------------------------------------------------------------------ writing
def zstr(s):
    return s.encode('cp1252') + b'\0'

def sub(sig, data):
    assert len(sig) == 4
    if len(data) > 0xFFFF:
        return b'XXXX' + struct.pack('<HI', 4, len(data)) + sig.encode() + struct.pack('<H', 0) + data
    return sig.encode() + struct.pack('<H', len(data)) + data

def record(sig, formid, subs, flags=0, version=44):
    body = b''.join(sub(s, d) for s, d in subs)
    return sig.encode() + struct.pack('<IIIHHHH', len(body), flags, formid, 0, 0, version, 0) + body

def group(label, gtype, contents):
    if isinstance(label, str):
        label = label.encode()
    elif isinstance(label, int):
        label = struct.pack('<I', label)
    return b'GRUP' + struct.pack('<I', 24 + len(contents)) + label + struct.pack('<iHHHH', gtype, 0, 0, 0, 0) + contents

def header(masters, num_records, next_id, esl=True, author='Rusted-1', desc='', version=1.70):
    # 1.70 by default so the plugin also loads on Skyrim SE 1.5.97; our own IDs stay in 0x800-0xFFF.
    # Use 1.71 when the plugin REFERENCES a master's object IDs below 0x800: under 1.70 those are
    # redirected to Skyrim.esm (Reborn's lighting template 0xC4 / imagespace 0xC5 hit this).
    subs = [('HEDR', struct.pack('<fII', version, num_records, next_id)), ('CNAM', zstr(author))]
    if desc:
        subs.append(('SNAM', zstr(desc)))
    for m in masters:
        subs += [('MAST', zstr(m)), ('DATA', struct.pack('<Q', 0))]
    return record('TES4', 0, subs, flags=(0x200 if esl else 0), version=44)

# ---- VMAD (attached scripts) -------------------------------------------------
def wstr(s):
    e = s.encode('cp1252')
    return struct.pack('<H', len(e)) + e

class Prop(bytes):
    """A property's bytes, which also remember its name, type and value (0.38.0: build_plugins writes the balance
    properties into Source/Scripts/WAY_Balance.psc from these)."""
    def __new__(cls, data, name, kind, value):
        p = super().__new__(cls, data)
        p.name, p.kind, p.value = name, kind, value
        return p

def prop_object(name, formid, alias=-1):
    """Object property, VMAD object format 2: unused u16, alias s16, formid u32."""
    return Prop(wstr(name) + struct.pack('<BB', 1, 1) + struct.pack('<HhI', 0, alias, formid), name, 'object', formid)

def _int(v):
    """A whole number for an int property. Balance numbers are whole (Tools/balance.py); only the balance probe
    (WAY_BALANCE_PROBE=1, which gives them fractions to find typed-in text) rounds them."""
    if isinstance(v, float):
        assert v.is_integer() or os.environ.get('WAY_BALANCE_PROBE') == '1', 'int property got %r' % v
        return int(round(v))
    return v

def prop_int(name, value):
    """Int property (type 3)."""
    return Prop(wstr(name) + struct.pack('<BBi', 3, 1, _int(value)), name, 'int', _int(value))

def prop_float(name, value):
    """Float property (type 4)."""
    return Prop(wstr(name) + struct.pack('<BBf', 4, 1, value), name, 'float', value)

def prop_object_array(name, formids):
    """Object array property (type 11): count u32, then each object (unused u16, alias s16, formid u32).
    A formid of 0 is an empty (None) slot."""
    return Prop(wstr(name) + struct.pack('<BBI', 11, 1, len(formids)) +
                b''.join(struct.pack('<HhI', 0, -1, f) for f in formids), name, 'object[]', list(formids))

def prop_string_array(name, values):
    """String array property (type 12)."""
    return Prop(wstr(name) + struct.pack('<BBI', 12, 1, len(values)) + b''.join(wstr(v) for v in values),
                name, 'string[]', list(values))

def prop_int_array(name, values):
    """Int array property (type 13)."""
    return Prop(wstr(name) + struct.pack('<BBI', 13, 1, len(values)) + b''.join(struct.pack('<i', _int(v)) for v in values),
                name, 'int[]', [_int(v) for v in values])

def script(name, props=()):
    return wstr(name) + struct.pack('<BH', 0, len(props)) + b''.join(props)

def vmad(scripts, quest_aliases=None):
    """scripts: list of script() blobs. quest_aliases: for QUST only -> list of (quest_formid, alias_id, [script blobs])."""
    out = struct.pack('<hhH', 5, 2, len(scripts)) + b''.join(scripts)
    if quest_aliases is not None:
        # fragments: version 2, count 0, then an EMPTY file name (u16 length 0). The CK always writes
        # the file name, even with no fragments; leaving it out made SSEEdit (and the game) read the
        # alias count as the name length -> 'Unused data' on WAY_MCMQuest (0.1.15).
        out += struct.pack('<bHH', 2, 0, 0)
        out += struct.pack('<H', len(quest_aliases))
        for qid, aid, scr in quest_aliases:
            out += struct.pack('<HhI', 0, aid, qid) + struct.pack('<hhH', 5, 2, len(scr)) + b''.join(scr)
    return out
