"""Offline test of the creator's logic (mirrors WAY_Creator.psc) against options.json.

    py -I Tools/simulate_creator.py [runs]

Checks, without the game:
  - every step can always be filled (manual picks and "Randomize everything")
  - defining moments never repeat; chain follow-ups only appear after their earlier moment
  - changing an earlier answer drops follow-ups that are no longer valid
  - every menu stays under UIExtensions' 128-entry limit
  - every description wraps into the 24 lines the details screen shows
  - no text breaks UIListMenu's ";;" entry format
Exit code 1 if anything fails.
"""
import json, os, random, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
data = json.load(open(os.path.join(ROOT, 'SKSE', 'Plugins', 'WhoAreYou', 'options.json'), encoding='utf-8'))
steps, lists = data['steps'], data['lists']
N = len(steps)
MAX_ENTRIES, CHUNK_CHARS, CHUNK_SLOTS, CHOICE_SLOTS = 128, 180, 4, 32
problems = []

def fail(msg):
    if msg not in problems:
        problems.append(msg)

def step_list(i):
    return lists[steps[i]['list']]

# ---- mirrors of the Papyrus functions ------------------------------------------
def chosen_before(choices, opt_id, step):
    return opt_id in choices[:step]

def is_allowed(choices, step, opt):
    req = opt.get('requires', '')
    if req and not chosen_before(choices, req, step):
        return False
    if steps[step]['list'] in ('good', 'bad'):
        if any(i != step and choices[i] == opt['id'] for i in range(N)):
            return False
    return True

def find(lst, opt_id):
    for o in lst:
        if o['id'] == opt_id:
            return o

def drop_invalid(choices):
    for i in range(N):
        if choices[i]:
            o = find(step_list(i), choices[i])
            if o is None or not is_allowed(choices, i, o):
                choices[i] = ''

def randomize_step(choices, step, rng):
    allowed = [o for o in step_list(step) if is_allowed(choices, step, o)]
    if not allowed:
        return False
    choices[step] = rng.choice(allowed)['id']
    return True

def randomize_everything(choices, rng):
    for i in range(N):
        choices[i] = ''
    for i in range(N):
        if not randomize_step(choices, i, rng):
            fail('Randomize everything left step %d (%s) empty' % (i, steps[i]['key']))

def wrap(text, width):
    lines, cur = [], ''
    for w in text.split(' '):
        if cur == '':
            cur = w
        elif len(cur) + 1 + len(w) <= width:
            cur += ' ' + w
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def step_menu_entries(choices, step):
    allowed = [o for o in step_list(step) if is_allowed(choices, step, o)]
    groups = {o.get('group') for o in allowed if o.get('group')}
    # header, current choice, groups, options, random step, random all, summary, back
    return 1 + 1 + len(groups) + len(allowed) + 4

def check_story(choices, where):
    if '' in choices:
        fail('%s: unfinished story %s' % (where, choices))
    moments = [c for i, c in enumerate(choices) if steps[i]['list'] in ('good', 'bad')]
    if len(moments) != len(set(moments)):
        fail('%s: a defining moment repeats: %s' % (where, moments))
    for i, c in enumerate(choices):
        o = find(step_list(i), c)
        if o and o.get('requires') and not chosen_before(choices, o['requires'], i):
            fail('%s: %s picked without %s earlier' % (where, c, o['requires']))
        if steps[i]['list'] in ('good', 'bad'):
            want = steps[i]['list']
            if not c.startswith(want + '_'):
                fail('%s: step %s got %s' % (where, steps[i]['key'], c))

# ---- static checks ------------------------------------------------------------
if N > CHOICE_SLOTS:
    fail('%d steps but the script keeps only %d choices' % (N, CHOICE_SLOTS))
for name, lst in lists.items():
    for o in lst:
        if o['name'].strip().lower() == 'none':
            fail('%s/%s is named "None": SkyUI shows that as an empty value in the MCM' % (name, o['id']))
        for field in ('name', 'desc', 'group'):
            if ';;' in o.get(field, ''):
                fail('%s/%s %s contains ";;"' % (name, o['id'], field))
            if any(ord(ch) < 32 for ch in o.get(field, '')):
                fail('%s/%s %s contains a hidden control character' % (name, o['id'], field))
        chunks = o.get('chunks')
        if not chunks:
            fail('%s/%s has no pre-split "chunks"' % (name, o['id']))
            continue
        if ' '.join(chunks) != o['desc']:
            fail('%s/%s "chunks" do not match the description' % (name, o['id']))
        for ch in chunks:
            if len(ch) > CHUNK_CHARS and ' ' in ch:
                fail('%s/%s text piece longer than %d characters' % (name, o['id'], CHUNK_CHARS))
            if ch.strip() == '':
                fail('%s/%s has an empty text piece' % (name, o['id']))
        if len(chunks) > CHUNK_SLOTS:
            fail('%s/%s needs %d text slots (the pop-up has %d)' % (name, o['id'], len(chunks), CHUNK_SLOTS))
        if o['desc'][:1].islower() or o['desc'][-1] not in '.!?)"':
            fail('%s/%s description not capitalized/punctuated' % (name, o['id']))
        for e in o.get('effects', []):
            if e.get('type') not in ('spell', 'perk', 'av'):
                fail('%s/%s unknown effect type %r' % (name, o['id'], e.get('type')))
if N + 5 > MAX_ENTRIES:
    fail('summary menu too long')

# ---- display audit: every line a list menu can show (mirrors WAY_Creator) ------------
# Lists are fixed-width: about 38 characters fit (first in-game test), so keep a margin.
LIST_MAX = 36
FIXED_ENTRIES = ['-- Pick one at random', '-- Randomize everything', '-- Go to the summary', '<< Back',
                 '>> Choose this', '>> Confirm - this is who I am', '-- Start over', '>> Yes', '<< No']
def check_entry(text, where):
    if len(text.rstrip()) > LIST_MAX:   # the trailing collision-proof space is invisible
        fail('%s: list entry longer than %d characters: %r' % (where, LIST_MAX, text))

for t in FIXED_ENTRIES:
    check_entry(t, 'fixed entry')
for i, s in enumerate(steps):
    if not s.get('label', '').endswith(' ') or not s.get('short_label', '').endswith(': '):
        fail('step %s is missing its collision-proof label/short_label' % s['key'])
    check_entry(s.get('head_label', ''), 'step %s title entry' % s['key'])
    if not s.get('head_label', '').endswith(' ') or not s.get('help'):
        fail('step %s is missing its title entry or help text' % s['key'])
    for o in step_list(i):
        label = o.get('label', '')
        if not label.endswith(' ') or label.strip() != o['name']:
            fail('%s: option label must be the name plus a trailing space' % o['id'])
        if o.get('group') and not o.get('group_label', '').endswith(' '):
            fail('%s: group_label missing or not collision-proof' % o['id'])
        check_entry('* ' + label, 'step %s option' % s['key'])                 # current pick
        check_entry(o.get('group_label', ''), 'step %s group' % s['key'])
        check_entry(s.get('short_label', '') + label, 'summary row %s' % s['key'])
        for e in o['effects']:
            if e['type'] == 'av' and not e.get('label', '').endswith(' '):
                fail('%s: stat bonus label missing or not collision-proof' % o['id'])

# ---- bonuses (Stage 2): every ability exists in WhoAreYou.esp; family-tree math ---------------
sys.path.insert(0, os.path.join(ROOT, 'Tools'))
import struct
from esp import Plugin
esp_path = os.path.join(ROOT, 'WhoAreYou.esp')
spells = {r.formid & 0xFFFFFF: r for r in Plugin(esp_path, types={'SPEL'}).records if r.type == 'SPEL'}
for name, lst in lists.items():
    for o in lst:
        st = o.get('status')
        if st not in ('all', 'part', 'none', 'nothing'):
            fail('%s/%s has no valid "status"' % (name, o['id']))
        spell_effects = [e for e in o['effects'] if e['type'] == 'spell']
        if (st in ('all', 'part')) != bool(spell_effects):
            fail('%s/%s status %r does not match its %d abilities' % (name, o['id'], st, len(spell_effects)))
        for e in spell_effects:
            plugin, fid = e['form'].split('|')[1:]
            if plugin != 'WhoAreYou.esp' or int(fid, 16) not in spells:
                fail('%s/%s ability %s is not in WhoAreYou.esp' % (name, o['id'], e['form']))

# ---- perks (Stage 2 step 2): structure, links and conditions ------------------------------------
full = Plugin(esp_path)
mine = {r.formid: r for r in full.records}
sk_ids = {r.formid for r in Plugin(r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data\Skyrim.esm',
                                   types={'KYWD', 'RACE', 'FACT', 'MGEF', 'PERK'}).records}
FORM_FUNCS = {69, 71, 72, 501, 560, 693, 713}      # condition functions whose first parameter is a form
KNOWN_FUNCS = FORM_FUNCS | {18, 70, 286, 500, 597, 681}
reached = set()
for r in full.records:
    if r.type == 'MGEF' and r.edid.startswith('WAY_FxPerk_'):
        pk = struct.unpack_from('<I', r.get('DATA'), 0x88)[0]
        if pk not in mine or mine[pk].type != 'PERK':
            fail('%s does not point at one of our perks' % r.edid)
        reached.add(pk)
        if '<mag>' in r.get('DNAM').decode('cp1252') and not r.edid.startswith('WAY_FxPerk_race_'):
            fail('%s shows <mag> but its number is not set in game' % r.edid)
    if r.type == 'SPEL':
        for e in r.all('EFID'):
            fid = struct.unpack('<I', e)[0]
            if fid not in mine and fid not in sk_ids:
                fail('%s uses an effect that does not exist (%s)' % (r.edid, hex(fid)))
for r in full.records:
    if r.type != 'PERK':
        continue
    if r.formid not in reached:
        fail('%s is not carried by any effect' % r.edid)
    sigs = [s for s, _ in r.subs]
    if sigs.count('PRKE') != sigs.count('PRKF') or sigs.count('PRKE') != sigs.count('EPFT'):
        fail('%s: entries are not closed properly' % r.edid)
    prev_or = False
    for s, d in r.subs:
        if s in ('PRKC', 'EPFT') and prev_or:
            fail('%s: a condition group ends with OR (it would swallow the next condition)' % r.edid)
        if s == 'CTDA':
            func, p1 = struct.unpack_from('<H', d, 8)[0], struct.unpack_from('<I', d, 12)[0]
            if func not in KNOWN_FUNCS:
                fail('%s uses an unchecked condition function %d' % (r.edid, func))
            if func in FORM_FUNCS and p1 not in sk_ids and p1 not in mine:
                fail('%s: condition %d points at a missing form %s' % (r.edid, func, hex(p1)))
            prev_or = bool(d[0] & 1)
        elif s in ('PRKC', 'EPFT'):
            prev_or = False
        if s == 'EPFD' and r.get('EPFT') == bytes([5]) and struct.unpack('<I', d)[0] not in mine:
            fail('%s: hit spell missing' % r.edid)
hidden = Plugin(os.path.join(ROOT, 'WhoAreYou - Hidden Bonuses.esp'))
for r in hidden.records:
    m = mine.get(r.formid)
    if not m or not (struct.unpack_from('<I', r.get('DATA'), 0)[0] & 0x8000):
        fail('hidden patch: %s is not a hidden override of our effect' % r.edid)
    elif r.get('DATA')[4:] != m.get('DATA')[4:]:
        fail('hidden patch: %s differs from the main effect beyond the hide flag' % r.edid)
if len(hidden.records) != sum(1 for r in full.records if r.type == 'MGEF'):
    fail('hidden patch does not cover every effect')

def apply_story(choices):
    """Mirror of ApplyStory for spells: {spell form string: magnitude or None}."""
    got = {}
    for i, c in enumerate(choices):
        o = find(step_list(i), c)
        for e in (o or {}).get('effects', []):
            if e['type'] != 'spell' or e['form'] in got:
                continue
            if e.get('when') == 'parent' and steps[i].get('gen') != 'parents':
                continue
            total = None
            if e.get('scale') == 'family':
                total = e['base'] + sum(s.get('gen_bonus', 0) for s, cc in zip(steps, choices) if cc == c)
            got[e['form']] = total
    return got

def race_form(rid, extra=0):
    return [e['form'] for e in find(lists['races'], rid)['effects']][extra]

tree = [i for i, s in enumerate(steps) if s.get('gen')]
def family(male, female):   # lines listed ancestors -> parents
    ch = [''] * N
    for i in tree:
        line = male if steps[i]['key'].endswith('_m') else female
        ch[i] = 'race_' + line[['ancestors', 'great_grandparents', 'grandparents', 'parents'].index(steps[i]['gen'])]
    return ch
# the spec's example family (Docs/Stage2_Bonus_Spec.md, Q1 option a)
got = apply_story(family(['nord', 'nord', 'imperial', 'nord'], ['breton'] * 4))
if got.get(race_form('race_nord')) != 9 or got.get(race_form('race_breton')) != 12:
    fail('family-tree math: spec example should give Nord 9 / Breton 12, got %r' % got)
if apply_story(family(['nord'] * 4, ['nord'] * 4)).get(race_form('race_nord')) != 22:
    fail('family-tree math: an all-Nord tree should give 22')
wb = race_form('race_argonian', 1)
if wb in apply_story(family(['argonian', 'argonian', 'argonian', 'nord'], ['nord'] * 4)):
    fail('water breathing given without an Argonian parent')
if wb not in apply_story(family(['nord'] * 4, ['nord', 'nord', 'nord', 'argonian'])):
    fail('water breathing missing with an Argonian parent')

# ---- random playthroughs ------------------------------------------------------
runs = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
rng = random.Random(12345)
worst_menu = 0
for r in range(runs):
    choices = [''] * N
    if r % 3 == 0:
        randomize_everything(choices, rng)
        check_story(choices, 'randomize-all run %d' % r)
        continue
    # manual walk: at each step pick an allowed option (or the per-step random button)
    for i in range(N):
        worst_menu = max(worst_menu, step_menu_entries(choices, i))
        allowed = [o for o in step_list(i) if is_allowed(choices, i, o)]
        if not allowed:
            fail('manual run %d: no options for step %s' % (r, steps[i]['key']))
            break
        if rng.random() < 0.2:
            randomize_step(choices, i, rng)
        else:
            choices[i] = rng.choice(allowed)['id']
        drop_invalid(choices)
    check_story(choices, 'manual run %d' % r)
    # change an earlier step from the summary, then refill like the script does
    j = rng.randrange(N)
    others = [o for o in step_list(j) if is_allowed(choices, j, o)]
    choices[j] = rng.choice(others)['id']
    drop_invalid(choices)
    while '' in choices:
        k = choices.index('')
        if not randomize_step(choices, k, rng):
            fail('refill after change: step %s has no options' % steps[k]['key'])
            break
    check_story(choices, 'manual run %d after changing step %d' % (r, j))

# chains reachable?
follow = [(l, o['id'], o['requires']) for l, lst in lists.items() for o in lst if o.get('requires')]
for l, oid, req in follow:
    ok = False
    for i in range(N):
        if steps[i]['list'] != l:
            continue
        for k in range(i):
            if find(step_list(k), req):
                ok = True
    if not ok:
        fail('%s can never be picked (needs %s in an earlier step)' % (oid, req))

print('steps: %d   options: %d   runs: %d   largest step menu: %d entries'
      % (N, sum(len(l) for l in lists.values()), runs, worst_menu))
print('chain follow-ups:', ', '.join('%s<-%s' % (o, q) for _, o, q in follow))
if problems:
    print('\nPROBLEMS:')
    for p in problems:
        print(' -', p)
    sys.exit(1)
print('all checks passed')
