r"""Package Who Are You? as a FOMOD zip in Outputs\ (installed through Vortex by hand, like a user would).

Usage:  py -I Tools/package.py 0.5.0

Copies the built plugins, options.json, compiled and source scripts, and the SKSE plugin DLL into
Outputs/Who Are You FOMOD/, sets the version in fomod/info.xml, zips it to
Outputs/Who Are You <version>.zip, then checks every file in the zip matches the project's copy.
Run after build_plugins.py, build_options.py, Build-Scripts.ps1, Plugin/Build-Plugin.ps1 and
simulate_creator.py. Never touches the game, Vortex or Documents\My Games.
"""
import os, sys, glob, shutil, re, zipfile, hashlib

V = sys.argv[1]
assert re.fullmatch(r'\d+\.\d+\.\d+', V), 'version like 0.5.0'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
F = os.path.join(ROOT, 'Outputs', 'Who Are You FOMOD')
OUT = os.path.join(ROOT, 'Outputs', 'Who Are You %s.zip' % V)
assert not os.path.exists(OUT), OUT + ' already exists: pick a new version'

copies = {'WhoAreYou.esp': 'Core/WhoAreYou.esp',
          'SKSE/Plugins/WhoAreYou/options.json': 'Core/SKSE/Plugins/WhoAreYou/options.json',
          'SKSE/Plugins/WhoAreYou/chain_later.json': 'Core/SKSE/Plugins/WhoAreYou/chain_later.json',
          'SKSE/Plugins/WhoAreYou/chain_abilities.json': 'Core/SKSE/Plugins/WhoAreYou/chain_abilities.json',
          'SKSE/Plugins/WhoAreYou/sheogorath_houses.json': 'Core/SKSE/Plugins/WhoAreYou/sheogorath_houses.json',
          'SKSE/Plugins/WhoAreYou/Compat/WhoAreYou_Base.json': 'Core/SKSE/Plugins/WhoAreYou/Compat/WhoAreYou_Base.json',
          'SKSE/Plugins/WhoAreYou/Compat/README.txt': 'Core/SKSE/Plugins/WhoAreYou/Compat/README.txt',   # 0.37.0
          'Plugin/build/Release/WhoAreYou.dll': 'Core/SKSE/Plugins/WhoAreYou.dll',
          'Plugin/LICENSE.txt': 'Core/SKSE/Plugins/WhoAreYou/WhoAreYou.dll - LICENSE.txt',
          'WhoAreYou - Alternate Perspective.esp': 'AlternatePerspective/WhoAreYou - Alternate Perspective.esp',
          'WhoAreYou - Alternate Perspective Reborn.esp': 'Reborn/WhoAreYou - Alternate Perspective Reborn.esp',
          'WhoAreYou - Hidden Bonuses.esp': 'HiddenBonuses/WhoAreYou - Hidden Bonuses.esp'}
for d in ('Core/Scripts', 'Core/Source/Scripts'):
    for f in glob.glob(os.path.join(F, d, '*')):
        os.remove(f)
# 0.21.2: the skeleton-fitted armor meshes (Tools/skeleton_meshes.py)
shutil.rmtree(os.path.join(F, 'Core', 'Meshes'), ignore_errors=True)
for f in glob.glob('Meshes/WhoAreYou/**/*.nif', recursive=True):
    copies[f.replace(os.sep, '/')] = 'Core/' + f.replace(os.sep, '/')
for f in glob.glob('Scripts/WAY_*.pex'):
    copies[f.replace(os.sep, '/')] = 'Core/Scripts/' + os.path.basename(f)
for f in glob.glob('Source/Scripts/WAY_*.psc'):
    copies[f.replace(os.sep, '/')] = 'Core/Source/Scripts/' + os.path.basename(f)
for src, dst in copies.items():
    os.makedirs(os.path.dirname(os.path.join(F, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(F, dst))

NOTE = 'Core/SKSE/Plugins/WhoAreYou/WhoAreYou.dll - SOURCE.txt'
with open(os.path.join(F, NOTE), 'w', encoding='utf-8') as f:
    f.write("WhoAreYou.dll is the SKSE plugin of Who Are You? It does what plugins and scripts can't: casting, swing\n"
            "and summoning speeds, longer potions and poisons, smithing and alchemy refunds, extra arrows, harvesting,\n"
            "the loot and soul-trap rules of the fears, the Breach of Oblivion's gate, and recognizing DLC and other\n"
            "mods' creatures and races (SKSE\\Plugins\\WhoAreYou\\Compat).\n"
            "It is free software under the GNU General Public License v3 or later (see the LICENSE file next to this one),\n"
            "because it is built with CommonLibSSE-NG. Its source code is in the Plugin folder of\n"
            "https://github.com/Rusted-1/Skyrim-Mods/tree/main/Who_Are_You/Plugin\n"
            "The rest of Who Are You? (plugins, scripts, data) is not covered by this license.\n")

# The "Testing tools" install option (0.7.3): this file's presence shows the MCM testing tools.
TESTING = 'TestingTools/SKSE/Plugins/WhoAreYou/testing.json'
os.makedirs(os.path.dirname(os.path.join(F, TESTING)), exist_ok=True)
with open(os.path.join(F, TESTING), 'w', encoding='utf-8') as f:
    f.write('{"testingTools": true, "note": "Installed by the Testing tools option: Who Are You? shows its '
            'testing tools in the MCM while this file exists."}\n')

# The Breach of Oblivion gate-look install options (0.23.2): one small file per look, read by WAY_ChainAuras.InstallLook.
sys.path.insert(0, os.path.join(ROOT, 'Tools'))
import bonuses
BREACH_FILES = []
for look, name in bonuses.BREACH_LOOK_FILES.items():
    dst = 'BreachLook%s/SKSE/Plugins/WhoAreYou/%s' % (look, name)
    os.makedirs(os.path.dirname(os.path.join(F, dst)), exist_ok=True)
    with open(os.path.join(F, dst), 'w', encoding='utf-8') as f:
        f.write('{"breachLook": "%s", "note": "Installed by the Breach of Oblivion gate option: the gate this install '
                'picked, until you pick one in the MCM."}\n' % look)
    BREACH_FILES.append(dst)

info = os.path.join(F, 'fomod', 'info.xml')
s = open(info, encoding='utf-8').read()
s = re.sub(r'<Version MachineVersion="[^"]*">[^<]*</Version>', '<Version MachineVersion="%s">%s</Version>' % (V, V), s)
open(info, 'w', encoding='utf-8').write(s)

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for dp, _, fs in os.walk(F):
        for f in fs:
            p = os.path.join(dp, f)
            z.write(p, os.path.relpath(p, F).replace(os.sep, '/'))

z = zipfile.ZipFile(OUT)
names = set(z.namelist())
bad = [d for d in list(copies.values()) + [NOTE, TESTING] + BREACH_FILES if d not in names]
bad += ['differs: ' + d for s_, d in copies.items()
        if d in names and hashlib.md5(open(s_, 'rb').read()).digest() != hashlib.md5(z.read(d)).digest()]
print('%s  %d bytes, %d files' % (OUT, os.path.getsize(OUT), len(names)))
if bad:
    print('PROBLEMS:', *bad, sep='\n - ')
    sys.exit(1)
print('package matches the project files')

# 1.0: nothing that names the builder may ship (Tools/privacy_check.py); a zip that fails is removed
sys.path.insert(0, os.path.join(ROOT, 'Tools'))
from privacy_check import check_zip
problems = check_zip(OUT)
if problems:
    print('PRIVACY PROBLEMS (zip removed):', *problems[:40], sep='\n - ')
    os.remove(OUT)
    sys.exit(1)
print('privacy check: no names, emails, paths or PC names')
