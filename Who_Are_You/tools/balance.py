"""Who Are You? - the balance numbers: every percentage and every "how many" goal the player sees.

They live in ONE place, Tools/balance.json, which Rusted-1 edits with Docs/Balance_Editor.html (built by
Tools/build_balance_page.py). Everything else reads them from here:

    N('creature_dragon.fire_spells')          the number, for the effect, perk, script or goal
    T('Fire spells are {creature_dragon.fire_spells}% stronger.')
                                              player text with the number filled in
    {key*2}                                   in a text: the number times 2 (a single race doubles the
                                              people's numbers); the editor shows it worked out
    {=100-(100-a.b)*(100-c.d)/100}            in a text: a number worked out from others (+ - * / and
                                              brackets); the editor works it out the same way
    fill(table)                               fills the placeholders left in a finished table's texts
                                              (bonuses.py writes the Good chains' texts with placeholders
                                              where they are set, and fills them all at its end)

A key is "<owner>.<what>": the owner is the creator option it belongs to (its option id), or a shared table
('family_tree', 'attraction', 'prejudice'). balance.json has two maps: "percents" (any number shown with %)
and "counts" (whole numbers: kills and other goals).

Checks (Tools/simulate_creator.py): every key is used by the game AND shown to the player; a probe build
(WAY_BALANCE_PROBE=1: every number gets an odd fraction, every count 9000 and up) finds any percentage or
goal still typed straight into a text.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'balance.json')
_DATA = json.load(open(PATH, encoding='utf-8'))
PERCENTS = _DATA['percents']
COUNTS = _DATA['counts']
assert not set(PERCENTS) & set(COUNTS), set(PERCENTS) & set(COUNTS)
VALUES = dict(PERCENTS, **COUNTS)
assert all(type(v) is int for v in VALUES.values()), \
    'balance.json: whole numbers only: %r' % [k for k, v in VALUES.items() if type(v) is not int]
PROBE = os.environ.get('WAY_BALANCE_PROBE') == '1'
SHIFT = os.environ.get('WAY_BALANCE_PROBE') == 'shift'
if SHIFT:   # every number one higher (still whole): the checker's tests must follow the balance file
    VALUES = {k: v + 1 for k, v in VALUES.items()}
if PROBE:   # odd hundredths never add up to a whole number when doubled, so a whole one in a text is typed in
    VALUES = {k: (round(v + 0.01 * (2 * (i % 49) + 1), 2) if k in PERCENTS else 9000 + i)
              for i, (k, v) in enumerate(sorted(VALUES.items()))}

USED = set()    # keys the game uses (N)
SHOWN = set()   # keys a player text shows (T)
TEMPLATES = []  # every text T filled: the editor shows them with the numbers to edit

def N(key):
    USED.add(key)
    return VALUES[key]

def fmt(v):
    v = round(float(v), 2)
    return '%d' % v if v == int(v) else ('%.2f' % v).rstrip('0').rstrip('.')

_PH = re.compile(r'\{([a-z0-9_]+\.[a-z0-9_]+)(?:\*(\d+(?:\.\d+)?))?\}')
_EXPR = re.compile(r'\{=([a-z0-9_.+\-*/() ]+)\}')
_KEY = re.compile(r'[a-z_][a-z0-9_]*\.[a-z0-9_]+')

def work_out(expr):
    """A {=...} placeholder's number: its keys' values put in, then + - * / and brackets."""
    for k in _KEY.findall(expr):
        SHOWN.add(k)
    code = _KEY.sub(lambda m: repr(float(VALUES[m.group(0)])), expr)
    assert re.fullmatch(r'[0-9.+\-*/() e]+', code), expr
    return eval(code, {'__builtins__': {}})

def T(text):
    def sub(m):
        SHOWN.add(m.group(1))
        return fmt(VALUES[m.group(1)] * (float(m.group(2)) if m.group(2) else 1))
    if _PH.search(text) or _EXPR.search(text):
        TEMPLATES.append(text)
    out = _EXPR.sub(lambda m: fmt(work_out(m.group(1))), _PH.sub(sub, text))
    assert '{' not in out, 'unknown balance placeholder in: ' + text
    return out

def keys_in(text):
    return [m.group(1) for m in _PH.finditer(text)] + [k for m in _EXPR.finditer(text) for k in _KEY.findall(m.group(1))]

def fill(obj):
    """obj with every text that holds a placeholder filled (T); lists and dicts are filled in place."""
    if isinstance(obj, str):
        return T(obj) if '{' in obj and (_PH.search(obj) or _EXPR.search(obj)) else obj
    if isinstance(obj, list):
        obj[:] = [fill(x) for x in obj]
        return obj
    if isinstance(obj, tuple):
        new = tuple(fill(x) for x in obj)
        return obj if all(a is b for a, b in zip(new, obj)) else new
    if isinstance(obj, dict):
        for k in list(obj):
            obj[k] = fill(obj[k])
        return obj
    return obj
