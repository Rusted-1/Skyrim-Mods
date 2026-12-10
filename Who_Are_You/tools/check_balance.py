"""Who Are You? - the balance probe: is every percentage and goal the player reads taken from Tools/balance.json?

Usage:  py -I Tools/check_balance.py          (from the project root or Tools; about 15 seconds)

It builds the plugins and options.json into a temporary folder with WAY_BALANCE_PROBE=1 (Tools/balance.py): every
balance percentage gets an odd fraction (5 -> 5.07) and every goal becomes 9000 or more. Then it reads every text
the player can see (the plugins' names, descriptions and script strings, options.json and the other json files)
and lists any whole-number percentage, or a goal under 9000, that is left: those are typed straight into a text
instead of coming from the balance file. Nothing in the project is changed.
"""
import json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from esp import Plugin

PCT = re.compile(r'(?<![\w.])(\d+(?:\.\d+)?)\s?%')
# goals: "Kill 15 Thalmor", "clear 10 caves", "250 kills" ... (any number in these is a goal)
GOAL = re.compile(r'\b(?:kill|clear|summon|rais|cast|brew|mak|pick|gather|harvest|heal(?!th)|learn|reach|unlock\w* by)\w*'
                  r'(?: \w+){0,2}? (\d+)(?!\.?\d)(?!\s?%)(?![x]\b)'
                  r'(?! (?:second|minute|hour|day|meter|foot|feet|point|time|more|health|magicka|stamina|hit))', re.I)
LEFT = re.compile(r'\{=[^}]*\}|\{[a-z0-9_]+\.[a-z0-9_]+(?:\*[\d.]+)?\}')
# kept as they are: not percentages the balance covers (the testing page's own notes, chance-free odds)
ALLOWED = [re.compile(p) for p in (
    r'^Testing', r'Select to send', r'When you close the menu',
)]
# numbers in the diagram's descriptions that the mod doesn't build as such (build_options.DESC_NUMBERS '-'):
# only these phrases are skipped, the rest of the text is still checked
NOT_BUILT = [re.compile(p) for p in (
    r'Weapons are drawn 15% faster',                # Watching the fighters: no draw speed
    r'drain 10% more\s+stamina',                   # One with the snow: the drain is part of the 20% strength
)]

def texts_of_plugin(path):
    out = []
    for r in Plugin(path).records:
        for sig, data in r.subs:
            for run in re.findall(rb'[\x20-\x7e\x92]{12,}', data):
                out.append(('%s %s %s' % (os.path.basename(path), r.edid or hex(r.formid), sig), run.decode('cp1252')))
    return out

def texts_of_json(path):
    out = []
    def walk(o, where):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, where + '.' + str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, where + '[%d]' % i)
        elif isinstance(o, str):
            out.append((os.path.basename(path) + where, o))
    walk(json.load(open(path, encoding='utf-8')), '')
    return out

def quest_props(probe_build):
    """The quest scripts' property values of a build (build_plugins.py, WAY_PROPS_DUMP), into a temporary folder."""
    tmp = tempfile.mkdtemp(prefix='way_props_')
    os.makedirs(os.path.join(tmp, 'SKSE', 'Plugins', 'WhoAreYou'))
    env = dict(os.environ, WAY_PROPS_DUMP=os.path.join(tmp, 'props.json'))
    env.pop('WAY_BALANCE_PROBE', None)
    if probe_build:
        env['WAY_BALANCE_PROBE'] = 'shift'   # every number one higher (whole: the fractions would round back)
    r = subprocess.run([sys.executable, '-I', 'build_plugins.py', '--out', tmp], cwd=HERE, env=env, capture_output=True, text=True)
    if r.returncode:
        sys.exit('build failed:\n' + r.stdout[-2000:] + r.stderr[-3000:])
    out = json.load(open(env['WAY_PROPS_DUMP'], encoding='utf-8'))
    shutil.rmtree(tmp, ignore_errors=True)
    return out

def unrefreshed():
    """0.38.0: a save keeps its scripts' property values, so every quest-script property the balance changes must be
    given again on load (build_plugins.LIVE_PROPS, each script's LoadBalance). Returns those that aren't."""
    import ast
    live = next(ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(HERE, 'build_plugins.py'), encoding='utf-8').read()).body
                if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'LIVE_PROPS')
    a, b = quest_props(False), quest_props(True)
    return sorted('%s.%s' % (s, pn) for s in a for pn in a[s]
                  if a[s][pn] != b[s].get(pn) and pn not in live.get(s, []))

def probe():
    tmp = tempfile.mkdtemp(prefix='way_probe_')
    os.makedirs(os.path.join(tmp, 'SKSE', 'Plugins', 'WhoAreYou'))
    env = dict(os.environ, WAY_BALANCE_PROBE='1', WAY_OPTIONS_OUT=os.path.join(tmp, 'options.json'))
    for cmd, cwd in (([sys.executable, '-I', 'build_plugins.py', '--out', tmp], HERE),
                     ([sys.executable, '-I', os.path.join('Tools', 'build_options.py'),
                       'Who_Are_you_VersionIV(3).drawio'], ROOT)):
        r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
        if r.returncode:
            sys.exit('probe build failed:\n' + r.stdout[-2000:] + r.stderr[-3000:])
    found = []
    for dp, _, fs in os.walk(tmp):
        for f in fs:
            p = os.path.join(dp, f)
            found += texts_of_plugin(p) if f.endswith('.esp') else texts_of_json(p) if f.endswith('.json') else []
    shutil.rmtree(tmp, ignore_errors=True)
    return found

def strays(found):
    out = []
    for where, s in found:
        if any(a.search(s) for a in ALLOWED):
            continue
        for nb in NOT_BUILT:
            s = nb.sub('', s)
        bad = [m.group(0) for m in PCT.finditer(s) if '.' not in m.group(1)]
        bad += [m.group(0) for m in GOAL.finditer(s) if int(m.group(1)) < 9000]
        bad += LEFT.findall(s)          # a placeholder nothing filled
        if bad:
            out.append((where, bad, s))
    return out

if __name__ == '__main__':
    st = strays(probe())
    seen = set()
    for where, bad, s in st:
        if s in seen:
            continue
        seen.add(s)
        print('%s: %s\n    %s' % (where, ', '.join(bad), s[:300]))
    print('\n%d texts with numbers not from Tools/balance.json' % len(seen) if seen else 'balance probe: every '
          'percentage and goal comes from Tools/balance.json')
    stale = unrefreshed()
    for s in stale:
        print('%s: changes with the balance file but is not given again on load (build_plugins.LIVE_PROPS)' % s)
    if not stale:
        print('every script property the balance changes is given again on load (old saves get it)')
    sys.exit(1 if seen or stale else 0)
