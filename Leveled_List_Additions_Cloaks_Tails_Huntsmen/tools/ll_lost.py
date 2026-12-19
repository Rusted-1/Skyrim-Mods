# Usage: py -I ll_lost.py "<Data>" "<plugins.txt>" plugins.csv   (CSV with a "plugin" column: the plugins to check)
# For each plugin: how many leveled-list entries it adds to other mods' lists, and how many of those a later plugin
# overwrites (no Bashed/Synthesis patch merges them). Prints the winners that drop them.
import os, struct, sys, zlib, csv
from collections import defaultdict
DATA, PTXT, LLCSV = sys.argv[1:4]
present = {f.lower(): f for f in os.listdir(DATA)}
BASE = ['Skyrim.esm','Update.esm','Dawnguard.esm','HearthFires.esm','Dragonborn.esm']
ccc = os.path.join(os.path.dirname(DATA),'Skyrim.ccc')
cc = [l.strip() for l in open(ccc) if l.strip() and l.strip().lower() in present] if os.path.exists(ccc) else []
active = [l[1:].strip() for l in open(PTXT,encoding='utf-8',errors='replace') if l.startswith('*')]
order=[];seen=set()
for p in BASE+cc+active:
    if p.lower() in present and p.lower() not in seen: seen.add(p.lower()); order.append(present[p.lower()])
def header(path):
    with open(path,'rb') as fh:
        h=fh.read(24); size,flags=struct.unpack('<II',h[4:12]); body=fh.read(size)
    ms=[];i=0
    while i<len(body):
        t=body[i:i+4]; s=struct.unpack('<H',body[i+4:i+6])[0]
        if t==b'MAST': ms.append(body[i+6:i+6+s].rstrip(b'\0').decode('cp1252'))
        i+=6+s
    return ms,flags,24+size
infos=[(p,)+header(os.path.join(DATA,p)) for p in order]
infos.sort(key=lambda x:0 if (x[2]&1 or x[0].lower().endswith('.esm')) else 1)
targets={r['plugin'].lower() for r in csv.DictReader(open(LLCSV,encoding='utf-8'))}
versions=defaultdict(list)  # key -> [(plugin, set(entries), edid)]
for p,ms,fl,off in infos:
    own=p.lower(); ml=[m.lower() for m in ms]
    g=lambda fid:((ml[fid>>24] if (fid>>24)<len(ml) else own), fid&0xFFFFFF)
    path=os.path.join(DATA,p); end=os.path.getsize(path)
    with open(path,'rb') as fh:
        pos=off
        while pos+24<=end:
            fh.seek(pos); h=fh.read(24)
            if h[:4]!=b'GRUP': break
            gs=struct.unpack('<I',h[4:8])[0]
            if h[8:12]==b'LVLI':
                blob=fh.read(gs-24); i=0
                while i+24<=len(blob):
                    t=blob[i:i+4]; sz,rfl,fid=struct.unpack('<III',blob[i+4:i+16])
                    if t==b'GRUP': i+=24; continue
                    d=blob[i+24:i+24+sz]; i+=24+sz
                    if rfl&0x40000:
                        try: d=zlib.decompress(d[4:])
                        except Exception: continue
                    ents=set(); edid=''; j=0
                    while j+6<=len(d):
                        st=d[j:j+4]; s=struct.unpack('<H',d[j+4:j+6])[0]; sd=d[j+6:j+6+s]; j+=6+s
                        if st==b'EDID': edid=sd.rstrip(b'\0').decode('cp1252','replace')
                        elif st==b'LVLO' and len(sd)>=8: ents.add(g(struct.unpack('<I',sd[4:8])[0]))
                    versions[g(fid)].append((p,ents,edid))
                break
            pos+=gs
lost=defaultdict(lambda:[0,0,set(),set()])  # plugin -> [injected lists, lost lists, winners, example]
for key,vs in versions.items():
    if len(vs)<2: continue
    win_p,win_e,edid=vs[-1]; base_e=vs[0][1]
    for p,e,_ in vs[:-1]:
        if p.lower() not in targets or key[0]==p.lower(): continue
        added=e-base_e
        if not added: continue
        lost[p][0]+=1
        if added-win_e:
            lost[p][1]+=1; lost[p][2].add(win_p); 
            if len(lost[p][3])<3: lost[p][3].add(edid)
for p,(n,l,w,ex) in sorted(lost.items(),key=lambda kv:-kv[1][1]):
    if l: print(f"{p}: injects into {n} lists, {l} of those edits LOST; winning plugins: {', '.join(sorted(w))[:200]}; e.g. {', '.join(ex)}")
print('plugins with injections:',len(lost),' with losses:',sum(1 for v in lost.values() if v[1]))
