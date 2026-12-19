# Usage: py -I ll_targets.py "<Data>" "<plugins.txt>"  -- edit TARGET_PLUGINS; prints every winning LVLI that holds their armor, with entry levels.
"""Find every LVLI (all versions) that holds a target armor, show the winner's entries."""
import os,sys,struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp import Plugin
DATA,PTXT=sys.argv[1:3]
present={f.lower():f for f in os.listdir(DATA)}
BASE=['Skyrim.esm','Update.esm','Dawnguard.esm','HearthFires.esm','Dragonborn.esm']
ccc=os.path.join(os.path.dirname(DATA),'Skyrim.ccc')
cc=[l.strip() for l in open(ccc) if l.strip()]
active=[l[1:].strip() for l in open(PTXT,encoding='utf-8',errors='replace') if l.startswith('*')]
order=[];seen=set()
for p in BASE+cc+active:
    if p.lower() in present and p.lower() not in seen: seen.add(p.lower()); order.append(present[p.lower()])
def isesm(p):
    fl=struct.unpack('<I',open(os.path.join(DATA,p),'rb').read(12)[8:12])[0]
    return fl&1 or p.lower().endswith(('.esm','.esl'))
order=[p for p in order if isesm(p)]+[p for p in order if not isesm(p)]
TARGET_PLUGINS={'legendary alpha shields.esp','deadly wenches.esp'}
armo={}      # key -> (edid, AR)
vers={}      # key -> [(plugin, record, masters)]
for p in order:
    pl=Plugin(os.path.join(DATA,p),types={'LVLI','ARMO'})
    ms=[m.lower() for m in pl.masters]; own=p.lower()
    g=lambda f,ms=ms,own=own:((ms[f>>24] if (f>>24)<len(ms) else own), f&0xFFFFFF)
    for r in pl.records:
        k=g(r.formid)
        if r.type=='ARMO' and k[0] in TARGET_PLUGINS and k[0]==own:
            dn=r.get('DNAM'); armo[k]=(r.edid, struct.unpack('<i',dn)[0]/100 if dn else 0)
        elif r.type=='LVLI':
            vers.setdefault(k,[]).append((p,r,g))
print('target armors:', len(armo))
for k,(e,ar) in sorted(armo.items(), key=lambda kv:-kv[1][1])[:40]: print('  ',k[0][:20],hex(k[1]),e,ar)
print()
for k,vs in vers.items():
    p,r,g=vs[-1]
    hits=[]
    for d in r.all('LVLO'):
        lvl=struct.unpack_from('<H',d,0)[0]; it=g(struct.unpack_from('<I',d,4)[0])
        if it in armo: hits.append((lvl,armo[it][0],armo[it][1]))
    if hits:
        print(f"{r.edid} ({k[0]}:{k[1]:06X}) winner={p} versions={[v[0] for v in vs]} COED={bool(r.get('COED'))} entries={len(r.all('LVLO'))}")
        for h in hits: print('     lvl',h[0],h[1],'AR',h[2])
