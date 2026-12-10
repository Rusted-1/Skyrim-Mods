"""Who Are You? - writes Docs/Balance_Editor.html, the page Rusted-1 edits the balance numbers with.

Usage:  py -I Tools/build_balance_page.py          (from the project root; a few seconds)

The page lists every percentage and goal from Tools/balance.json inside the sentences the player reads, grouped like
the creator (each option, then its perks and Mastery parts). Only the numbers are boxes; the words can't be changed.
Changes stay in the browser (they survive a reload) until "Copy my changes", which gives the changed numbers as
JSON for Claude to put into Tools/balance.json and build. Nothing here changes the project except the page.
"""
import contextlib, html, io, json, os, re, runpy, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
OUT = os.path.join(ROOT, 'Docs', 'Balance_Editor.html')
sys.path.insert(0, HERE)
os.chdir(ROOT)
os.environ.pop('WAY_BALANCE_PROBE', None)

import balance, bonuses
FROM_GAME = len(balance.TEMPLATES)          # the texts bonuses.py filled: perks, spells, the menu's texts
os.environ['WAY_OPTIONS_OUT'] = os.path.join(tempfile.mkdtemp(prefix='way_page_'), 'options.json')
sys.argv = ['build_options.py', 'Who_Are_you_VersionIV(3).drawio']
with contextlib.redirect_stdout(io.StringIO()):
    runpy.run_path(os.path.join(HERE, 'build_options.py'), run_name='__main__')   # the creator's descriptions
options = json.load(open(os.environ['WAY_OPTIONS_OUT'], encoding='utf-8'))

LIST_TITLES = {'bloodline': 'Bloodlines', 'races': 'Races', 'birth': 'Birth', 'homeland': 'Homeland', 'youth': 'Youth',
               'good': 'Good moments', 'bad': 'Bad moments', 'attraction': 'Attraction', 'prejudice': 'Prejudice'}
PARTS = [('base', ''), ('fear', 'The fear: how many to overcome and conquer it'), ('conq', 'Conquered'),
         ('a', 'First perk'), ('am', "First perk's Mastery"), ('b', 'Second perk'), ('bm', "Second perk's Mastery")]
PART_ORDER = [p for p, _ in PARTS]

def part_of(key):
    what = key.split('.', 1)[1]
    if what in ('overcome', 'conquer'):
        return 'fear'
    for p in ('am', 'a', 'bm', 'b', 'conq'):
        if what.startswith(p + '_'):
            return p
    return 'base'

# ---- the owners (creator options, then the shared tables), in the creator's order
owners = []
SHARED = {'attraction': 'Every attraction (a whole group; a single race gets double)',
          'prejudice': 'Every prejudice (a whole group; a single race gets double)'}
for lst, opts in options['lists'].items():
    if lst in SHARED:
        owners.append((lst, SHARED[lst], LIST_TITLES[lst]))
    for o in opts:
        owners.append((o['id'], o['name'], LIST_TITLES.get(lst, lst)))
    if lst == 'races':
        owners.append(('family_tree', 'The family tree', 'Races'))
known = {o for o, _, _ in owners}
for k in balance.VALUES:
    assert k.split('.')[0] in known, 'balance key with no creator option: ' + k

# ---- the rows: each distinct text, under every option whose number it shows
CHOICES = {x for pair in bonuses.CHAIN_CHOICES.values() for x in pair}
texts = {}
for i, t in enumerate(list(balance.TEMPLATES)):
    texts.setdefault(t, 'choice' if balance.T(t) in CHOICES else 'game' if i < FROM_GAME else 'creator')
# the option a creator description belongs to (a race's line shows the family tree's number: say which race)
def squeeze(s):
    return re.sub(r'\s+', '', s)
filled = {}
for lst in options['lists'].values():
    for o in lst:
        filled.setdefault(squeeze(o['desc']), o['name'])
def option_of(text):
    done = squeeze(balance.T(text))
    return next((name for desc, name in filled.items() if done and done in desc), None)
rows = {}                      # (owner, part) -> [row]
seen = set()
paras = {p.strip() for t in texts for p in t.split('\n\n')}
for t, src in texts.items():
    for para in t.split('\n\n'):                     # a long text, one paragraph a row
        para = para.strip()
        if not balance.keys_in(para) or (para.replace('female', 'male') != para and para.replace('female', 'male') in paras):
            continue                                  # (the female line's text is the male line's: once is enough)
        keys = balance.keys_in(para)
        for owner in dict.fromkeys(k.split('.')[0] for k in keys):
            if (owner, para) in seen:
                continue
            seen.add((owner, para))
            mine = [k for k in keys if k.startswith(owner + '.')]
            part = max((part_of(k) for k in mine), key=PART_ORDER.index)
            where = option_of(para) if src == 'creator' else None
            label = where if where and where != dict((o, n) for o, n, _ in owners).get(owner) else None
            rows.setdefault((owner, part), []).append({'text': para, 'src': src, 'of': label})
# a text a later part of the build only added to (the same words, shorter) is never shown: drop it; and a text with
# only worked-out numbers (a single race's double) when another row has the boxes for them
BOX = re.compile(r'\{([a-z0-9_]+\.[a-z0-9_]+)\}')
for lst in rows.values():
    lst[:] = [r for r in lst if not any(o is not r and r['text'] != o['text'] and o['text'].startswith(r['text'])
                                        for o in lst)]
    boxed = {k for r in lst for k in BOX.findall(r['text'])}
    lst[:] = [r for r in lst if BOX.search(r['text']) or not set(balance.keys_in(r['text'])) <= boxed]
    lst.sort(key=lambda r: ['creator', 'game', 'choice'].index(r['src']))

# the Good chains' goals: the menu shows them as "<counter> 12 / 100"
COUNTER = {c[0]: c[1].strip() for c in bonuses.COUNTERS}
for ch in bonuses.GOOD_CHAINS:
    oid = ch[0]
    goals = [('goal', ch[1], 'base', 'The perk choice opens at')]
    if len(ch) > 3:
        goals += [('a_goal', ch[3], 'a', 'Its Mastery comes at'), ('b_goal', ch[5], 'b', 'Its Mastery comes at')]
    for what, counter, part, words in goals:
        key = oid + '.' + what
        assert key in balance.VALUES, key
        rows.setdefault((oid, part), []).insert(0, {'text': '%s {%s} (the menu counts: %s).' % (words, key, COUNTER[counter]),
                                                    'src': 'goal'})

# every number has a row
shown = {k for lst in rows.values() for r in lst for k in balance.keys_in(r['text'])}
assert not set(balance.VALUES) - shown, sorted(set(balance.VALUES) - shown)

# the largest a number may be: a chance or a "less" can't pass 100 (the page lets the rest go to 1000)
def limit(key):
    if key in balance.COUNTS:
        return 100000
    found = [(t, m) for t in texts for m in re.finditer(r'\{%s(?:\*([\d.]+))?\}' % re.escape(key), t)]
    times = max([float(m.group(1) or 1) for t, m in found] or [1])     # a single race doubles: half the room
    if any(re.match(r'%\s+(less|slower|weaker|cheaper|fewer|lower)\b', t[m.end():m.end() + 14]) for t, m in found):
        return int(90 / times)
    if any(re.match(r'%\s+chance', t[m.end():m.end() + 10]) or t[max(0, m.start() - 2):m.start()] == 'a ' for t, m in found):
        return int(100 / times)
    return 1000

groups = []
for owner, name, cat in owners:
    parts = [(p, title, rows[(owner, p)]) for p, title in PARTS if (owner, p) in rows]
    if parts:
        groups.append({'id': owner, 'name': name, 'cat': cat,
                       'parts': [{'part': p, 'title': title, 'rows': r} for p, title, r in parts]})

data = {'values': balance.VALUES, 'counts': sorted(balance.COUNTS), 'limits': {k: limit(k) for k in balance.VALUES},
        'groups': groups, 'version': bonuses.__dict__.get('VERSION', '')}
page = open(os.path.join(HERE, 'balance_page_template.html'), encoding='utf-8').read()
page = page.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write(page)
print('wrote %s: %d options, %d numbers (%d goals), %d sentences' % (
    os.path.relpath(OUT, ROOT), len(groups), len(balance.VALUES), len(balance.COUNTS),
    sum(len(p['rows']) for g in groups for p in g['parts'])))
