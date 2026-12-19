"""Copies the three SPID files and adds a minimum level to every rule that targets ordinary enemies.
Dremora and Redoran Guard rules are left as the authors wrote them."""
import os, sys
SRC, OUT = sys.argv[1], sys.argv[2]
RULES = {  # file -> minimum actor level
    'NorthernGodArmorSpid_DISTR.ini': 30,
    'Nites4thDaedricLord_DISTR.ini': 45,
    'NitesDremoraMarkynaz_DISTR.ini': 45,
}
KEEP = ('dremora', 'redoran guard')
report = []
for name, lvl in RULES.items():
    text = open(os.path.join(SRC, name), encoding='utf-8-sig').read().lstrip('\ufeff')
    out, changed, kept = [], 0, 0
    for line in text.splitlines():
        s = line.strip()
        if s and not s.startswith(';') and s.split('=')[0].strip().lower() in ('outfit', 'item'):
            key, rest = line.split('=', 1)
            f = rest.split('|')
            assert len(f) == 7, (name, line)
            if f[1].strip().lower().startswith(KEEP):
                kept += 1
            else:
                assert f[3].strip().upper() == 'NONE', (name, line)   # never overwrite an existing level filter
                f[3] = str(lvl); changed += 1
            line = key + '=' + '|'.join(f)
        out.append(line)
    hdr = f'; High Tier Gear Level Limits: every non-Dremora rule below now needs actor level {lvl}+ (4th field).\n'
    open(os.path.join(OUT, name), 'w', encoding='utf-8-sig', newline='\r\n').write(hdr + '\n'.join(out) + '\n')
    report.append((name, lvl, changed, kept))
for r in report: print('%-34s min level %d: %d rules limited, %d Dremora/Redoran rules unchanged' % r)
