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
            if e.get('type') not in ('spell', 'perk', 'av', 'script'):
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
            if plugin == 'Skyrim.esm' and o['id'].startswith('good_'):
                continue   # a vanilla spell a Good moment gives (checked in the 0.10.0 section)
            if plugin != 'WhoAreYou.esp' or int(fid, 16) not in spells:
                fail('%s/%s ability %s is not in WhoAreYou.esp' % (name, o['id'], e['form']))

# ---- perks (Stage 2 step 2): structure, links and conditions ------------------------------------
import bonuses
import balance as _balance     # 0.38.0: the tests compare against Tools/balance.json, not today's numbers
def bv(key):
    return _balance.VALUES[key]
def bt(text):
    """A text with {key} placeholders filled from the balance file (what the player reads)."""
    return _balance.T(text)
import skeleton_meshes          # 0.22.1: its nif reader (skin shapes)
full = Plugin(esp_path)
mine = {r.formid: r for r in full.records}
sk_kind = {r.formid: r.type for r in Plugin(r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data\Skyrim.esm',
                                            types={'KYWD', 'RACE', 'FACT', 'MGEF', 'PERK', 'SPEL'}).records}
sk_ids = set(sk_kind)
# form types each condition function accepts (as SSEEdit checks them)
COND_TYPES = {69: {'RACE'}, 71: {'FACT'}, 72: {'SPEL', 'WEAP', 'ARMO', 'ALCH', 'SCRL', 'NPC_', 'MISC', 'BOOK'},
              501: {'KYWD'}, 560: {'KYWD'}, 693: {'KYWD'}, 713: {'PERK'}, 74: {'GLOB'},   # 74 GetGlobalValue (0.14.0)
              214: {'MGEF'}}   # 214 HasMagicEffect (0.24.0: Bending Mastery's Magelight mark)
FORM_FUNCS = {69, 71, 72, 74, 214, 501, 560, 693, 713}      # condition functions whose first parameter is a form
KNOWN_FUNCS = FORM_FUNCS | {46, 127,   # 46 GetDead, 127 HasBeenEaten (Namira, as vanilla DA11Cannibalism; 0.31.0)
                             1, 18, 70, 77, 286, 430, 500, 596, 597, 627, 673, 681, 719}   # 596 SpellHasKeyword (hand, keyword), 627 IsDualCasting (0.16.0)   # 719 IsHostileToActor (the player; 0.14.0)   # 430 GetHealthPercentage (0.12.0)   # 77 GetRandomPercent (as vanilla Bullseye)   # 1 = GetDistance (to the player only), 673 IsPowerAttacking
reached = set()
for r in full.records:
    if r.type == 'MGEF' and r.edid.startswith('WAY_FxPerk_'):
        pk = struct.unpack_from('<I', r.get('DATA'), 0x88)[0]
        script_only = r.edid[len('WAY_FxPerk_'):] in bonuses.SCRIPT_CARRIERS
        if script_only:
            if pk != 0:
                fail('%s is a script-only carrier but applies a perk' % r.edid)
        elif pk not in mine or mine[pk].type != 'PERK':
            fail('%s does not point at one of our perks' % r.edid)
        reached.add(pk)
        if '<mag>' in r.get('DNAM').decode('cp1252') and not r.edid.startswith('WAY_FxPerk_race_'):
            fail('%s shows <mag> but its number is not set in game' % r.edid)
    if r.type == 'SPEL':
        for e in r.all('EFID'):
            fid = struct.unpack('<I', e)[0]
            if fid not in mine and fid not in sk_ids:
                fail('%s uses an effect that does not exist (%s)' % (r.edid, hex(fid)))
by_edid_early = {r.edid: r for r in full.records}
if 'WAY_FxLegionAura' in by_edid_early:   # 0.21.0: the Legion commander's aura applies its perk to allies
    reached.add(struct.unpack_from('<I', by_edid_early['WAY_FxLegionAura'].get('DATA'), 0x88)[0])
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
            if func == 596:   # the hand's spell has a keyword: p1 = hand (0 left, 1 right), p2 = a keyword
                p2 = struct.unpack_from('<I', d, 16)[0]
                if p1 not in (0, 1) or sk_kind.get(p2) != 'KYWD':
                    fail('%s: SpellHasKeyword needs a hand (0/1) and a keyword, got %s %s' % (r.edid, p1, hex(p2)))
            if func == 1 and p1 != 0x14:
                fail('%s: GetDistance should measure to the player (0x14), not %s' % (r.edid, hex(p1)))
            if func == 72 and p1 == 0x7:
                pass   # GetIsID Player (NPC_ 0x7, which the record reader doesn't load): Namira, as vanilla (0.31.0)
            elif func in FORM_FUNCS and p1 not in sk_ids and p1 not in mine:
                fail('%s: condition %d points at a missing form %s' % (r.edid, func, hex(p1)))
            elif func in FORM_FUNCS:
                kind = mine[p1].type if p1 in mine else sk_kind.get(p1)
                if kind not in COND_TYPES[func]:
                    fail('%s: condition %d points at a %s (it takes %s)' % (r.edid, func, kind,
                                                                          '/'.join(sorted(COND_TYPES[func]))))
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
HELPER_FX = {'WAY_FxWatch', 'WAY_FxWatchCloak', 'WAY_FxKyneCalm', 'WAY_FxKyneCloak',
             'WAY_FxFoxyCalm', 'WAY_FxFoxyCloak',
             'WAY_FxLegionAura', 'WAY_FxCloakLegion',
             'WAY_FxSwarmSpeed', 'WAY_FxSwarmNudge', 'WAY_FxCloakSwarm'}  # 0.22.0: the Swarm commander's aura  # always hidden (0.21.0: the Legion commander's aura)
POWER_FX = {'WAY_FxSpiderCall', 'WAY_FxRaiseBones', 'WAY_FxDrainKnowledge'}             # always shown (0.6.0)
POWER_FX |= {'WAY_Fx' + v[3][4:] for v in bonuses.ALL_POWERS}   # step 4a's spells and powers (0.17.0), 4b's (0.18.0)
MOMENT_FX = {'WAY_FxBurning', 'WAY_FxShocked', 'WAY_FxNudgeTimed'}   # injuries' timed spells (0.9.2), not bonuses
CHAIN_HIT_FX = set(bonuses.CHAIN_HIT_EFFECTS)   # on enemies (0.13.0), not the player's bonuses
CHAIN_HIT_FX |= set(bonuses.AURA_EFFECTS) | {v[0] for v in bonuses.AURAS.values()}   # auras' cloaks (0.14.0)
CHAIN_HIT_FX |= {'WAY_FxBreachBeam', 'WAY_FxBreachRing'}   # 0.23.0: Breach of Oblivion's fire, on enemies
if len(hidden.records) != sum(1 for r in full.records if r.type == 'MGEF' and r.edid not in HELPER_FX | POWER_FX | MOMENT_FX | CHAIN_HIT_FX):
    fail('hidden patch does not cover every effect')

# ---- scripts (Stage 2 step 3) ---------------------------------------------------------------
# every "script" bonus is one WAY_PlayerAlias.AddBonus handles; races resolve; helper cloaks are wired
import re
psc_dir = os.path.join(ROOT, 'Source', 'Scripts')
alias_src = open(os.path.join(psc_dir, 'WAY_PlayerAlias.psc'), encoding='utf-8').read()
handled = set(re.findall(r'what == "(\w+)"', alias_src)) | {'animals_ignore', 'small_animals_calm'}   # calm cloaks
SK = Plugin(r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data\Skyrim.esm',
            types={'KYWD', 'RACE', 'FACT', 'MGEF', 'PERK', 'GLOB', 'SPEL', 'MISC', 'SOUN', 'SNDR', 'ACTI', 'EFSH',
                   'PACK', 'OTFT', 'WEAP', 'LVLI', 'ARMO', 'CLAS', 'SLGM', 'INGR', 'NPC_', 'LCRT', 'EXPL', 'EFSH', 'MSTT',
                   'ARMA', 'CSTY', 'AMMO'})
sk_type = {r.formid: r.type for r in SK.records}
sk_id_all = {r.edid: r.formid for r in SK.records}   # editor id -> form id (0.16.0)
for name, lst in lists.items():
    for o in lst:
        for e in o['effects']:
            if e['type'] != 'script':
                continue
            if e.get('what') not in handled:
                fail('%s/%s script bonus %r is not handled by WAY_PlayerAlias' % (name, o['id'], e.get('what')))
            if not isinstance(e.get('value'), float):
                fail('%s/%s script bonus value must be a float' % (name, o['id']))
            for rf in e.get('races', []):
                plugin, fid = rf.split('|')[1:]
                if plugin != 'Skyrim.esm' or sk_type.get(int(fid, 16)) != 'RACE':
                    fail('%s/%s race %s is not a Skyrim.esm race' % (name, o['id'], rf))
            needs = e['what'] in bonuses.WATCHER_NEEDED
            if needs and not any(x.get('hidden') for x in o['effects']):
                fail('%s/%s needs the watcher ability' % (name, o['id']))
by_edid = {r.edid: r for r in full.records}
for cloak, spell, applied in (('WAY_FxWatchCloak', 'WAY_SpWatch', 'WAY_FxWatch'),
                              ('WAY_FxKyneCloak', 'WAY_SpKyneCalm', 'WAY_FxKyneCalm')):
    c, sp, fx = by_edid.get(cloak), by_edid.get(spell), by_edid.get(applied)
    if not (c and sp and fx):
        fail('helper records missing: %s / %s / %s' % (cloak, spell, applied))
        continue
    d = c.get('DATA')
    if struct.unpack_from('<I', d, 0x40)[0] != 35 or struct.unpack_from('<I', d, 8)[0] != sp.formid:
        fail('%s is not a cloak applying %s' % (cloak, spell))
    if struct.unpack('<I', sp.get('EFID'))[0] != fx.formid:
        fail('%s does not apply %s' % (spell, applied))
    for r in (c, fx):
        if not struct.unpack_from('<I', r.get('DATA'), 0)[0] & 0x8000:
            fail('%s should be hidden' % r.edid)
    # the applied effect's casting type and delivery must match the spell's (concentration, aimed)
    if struct.unpack_from('<II', fx.get('DATA'), 0x50) != struct.unpack_from('<II', sp.get('SPIT'), 16):
        fail('%s casting type/delivery differs from %s' % (applied, spell))

# every attached script exists and declares each property the plugin fills, with a fitting form type
PROP_TYPES = {'Actor': {'REFR', 'ACHR', 'PLAYER'}, 'Faction': {'FACT'}, 'Keyword': {'KYWD'},
              'GlobalVariable': {'GLOB'}, 'MiscObject': {'MISC'}, 'SoundDescriptor': {'SNDR'}, 'Sound': {'SOUN'},
              'Spell': {'SPEL'}, 'Message': {'MESG'}, 'Book': {'BOOK'}, 'ActorBase': {'NPC_'},
              'Activator': {'ACTI'}, 'EffectShader': {'EFSH'}, 'int': {'int'}, 'float': {'float'},
              'Race': {'RACE'}, 'SoulGem': {'SLGM'}}
VANILLA_PSC = r'C:\My very own mods\Skyrim_Mods\Tools\Papyrus\vanilla-source\Source\Scripts'
def rd_wstr(b, o):
    n = struct.unpack_from('<H', b, o)[0]
    return b[o + 2:o + 2 + n].decode('cp1252'), o + 2 + n
def parse_vmad(b, is_quest):
    scripts = []
    def scripts_at(o):
        n = struct.unpack_from('<H', b, o)[0]; o += 2
        for _ in range(n):
            name, o = rd_wstr(b, o)
            o += 1                                   # status
            pc = struct.unpack_from('<H', b, o)[0]; o += 2
            props = []
            for _ in range(pc):
                pn, o = rd_wstr(b, o)
                ptype = b[o]; o += 2                 # type, status
                if ptype == 1:                       # object
                    _, alias, fid = struct.unpack_from('<HhI', b, o); o += 8
                    props.append((pn, alias, fid))
                elif ptype in (3, 4):                # int, float
                    val = struct.unpack_from('<i' if ptype == 3 else '<f', b, o)[0]; o += 4
                    props.append((pn, -2, ('int' if ptype == 3 else 'float', val)))
                elif ptype in (11, 12, 13):          # object / string / int arrays
                    cnt = struct.unpack_from('<I', b, o)[0]; o += 4
                    vals = []
                    for _ in range(cnt):
                        if ptype == 11:
                            vals.append(struct.unpack_from('<HhI', b, o)[2]); o += 8
                        elif ptype == 12:
                            v, o = rd_wstr(b, o); vals.append(v)
                        else:
                            vals.append(struct.unpack_from('<i', b, o)[0]); o += 4
                    props.append((pn, -3, ({11: 'object[]', 12: 'string[]', 13: 'int[]'}[ptype], vals)))
                else:
                    raise AssertionError('property type %d is not used' % ptype)
            scripts.append((name, props))
        return o
    o = scripts_at(4)
    if is_quest:
        o += 1 + 2                                   # fragment version, count
        _, o = rd_wstr(b, o)                         # (empty) fragment file name
        na = struct.unpack_from('<H', b, o)[0]; o += 2
        for _ in range(na):
            o += 8 + 4                               # alias object, version + object format
            o = scripts_at(o)
    return scripts
for r in full.records:
    v = r.get('VMAD')
    if not v:
        continue
    for sname, props in parse_vmad(v, r.type == 'QUST'):
        path = os.path.join(psc_dir, sname + '.psc')
        if not os.path.exists(path):
            if not sname.startswith('SKI_') and not os.path.exists(os.path.join(VANILLA_PSC, sname + '.psc')):
                fail('%s: script %s has no source' % (r.edid, sname))
            continue                                 # SkyUI's / vanilla's own script
        src = open(path, encoding='utf-8').read()
        if not os.path.exists(os.path.join(ROOT, 'Scripts', sname + '.pex')):
            fail('%s: script %s is not compiled' % (r.edid, sname))
        for pn, alias, fid in props:
            m = re.search(r'^\s*(\w+(?:\[\])?)\s+Property\s+%s\b' % re.escape(pn), src, re.M | re.I)
            if not m:
                fail('%s: %s has no property %s' % (r.edid, sname, pn))
                continue
            ptype = m.group(1)
            if alias == -3:                          # array
                kind_, vals = fid
                if not ptype.endswith('[]') or (kind_ != 'object[]' and ptype.lower() != kind_):
                    fail('%s: %s.%s is %s but the plugin fills a %s' % (r.edid, sname, pn, ptype, kind_))
                    continue
                el = ptype[:-2]
                if kind_ == 'object[]' and el in PROP_TYPES:
                    for f in vals:
                        if f == 0:
                            continue                 # None slot
                        k_ = sk_type.get(f) if f >> 24 == 0 else (mine[f].type if f in mine else None)
                        if k_ not in PROP_TYPES[el]:
                            fail('%s: %s.%s (%s) has a %s (%s)' % (r.edid, sname, pn, ptype, k_, hex(f)))
                continue
            if alias == -2:                          # int / float value
                if ptype.lower() != fid[0]:
                    fail('%s: %s.%s is %s but the plugin fills a %s' % (r.edid, sname, pn, ptype, fid[0]))
                continue
            if alias >= 0 or ptype not in PROP_TYPES:
                continue                             # aliases / own script types: checked by name only
            if fid == 0x14:
                kind = 'PLAYER'
            elif fid >> 24 == 0:
                kind = sk_type.get(fid)
            else:
                kind = mine[fid].type if fid in mine else None
            if kind not in PROP_TYPES[ptype]:
                fail('%s: %s.%s (%s) points at a %s' % (r.edid, sname, pn, ptype, kind))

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
_G = {g: bv('family_tree.gen_' + g) for g in ('ancestors', 'great_grandparents', 'grandparents', 'parents')}
_base = bv('family_tree.race_base')
_nord = _base + _G['ancestors'] + _G['great_grandparents'] + _G['parents']   # 9 with the first numbers
_breton = _base + sum(_G.values())                                            # 12
if got.get(race_form('race_nord')) != _nord or got.get(race_form('race_breton')) != _breton:
    fail('family-tree math: spec example should give Nord %d / Breton %d, got %r' % (_nord, _breton, got))
if apply_story(family(['nord'] * 4, ['nord'] * 4)).get(race_form('race_nord')) != _base + 2 * sum(_G.values()):
    fail('family-tree math: an all-Nord tree should give %d' % (_base + 2 * sum(_G.values())))
def script_bonus(choices, oid, what):
    """Mirror of ApplyEffect for one script bonus: its total (family-scaled like the races)."""
    e = next(x for x in find(lists['races'] if oid.startswith('race_') else
                             [o for l in lists.values() for o in l], oid)['effects']
             if x['type'] == 'script' and x['what'] == what)
    if e.get('scale') == 'family':
        return e['base'] + sum(s.get('gen_bonus', 0) for s, cc in zip(steps, choices) if cc == oid)
    return e['value']
if script_bonus(family(['nord', 'nord', 'imperial', 'nord'], ['breton'] * 4), 'race_imperial', 'gold') != _base + _G['grandparents']:
    fail('Imperial gold: the spec example family should give %d%%' % (_base + _G['grandparents']))
wb = race_form('race_argonian', 1)
if wb in apply_story(family(['argonian', 'argonian', 'argonian', 'nord'], ['nord'] * 4)):
    fail('water breathing given without an Argonian parent')
if wb not in apply_story(family(['nord'] * 4, ['nord', 'nord', 'nord', 'argonian'])):
    fail('water breathing missing with an Argonian parent')

# casting speed (0.5.0): Hagraven 5% + Inspired by a Wizard 2%, sent to the SKSE plugin
everything = [o for l in lists.values() for o in l]
if script_bonus([], 'creature_hagraven', 'cast_speed') != bv('creature_hagraven.cast_speed') or \
   script_bonus([], 'youth_inspired_by_a_wizard', 'cast_speed') != bv('youth_inspired_by_a_wizard.cast_speed'):
    fail('casting speed: Hagraven should give 5% and Inspired by a Wizard 2%')
speedy = sorted(o['id'] for o in everything
                if any(e['type'] == 'script' and e['what'] == 'cast_speed' for e in o['effects']))
if speedy != ['creature_hagraven', 'good_the_shooting_star', 'youth_inspired_by_a_wizard'] or \
   script_bonus([], 'good_the_shooting_star', 'cast_speed') != bv('good_the_shooting_star.cast'):
    fail('casting speed: unexpected options %r' % speedy)
# WAY_Native's native functions are exactly the ones the plugin registers
native_src = open(os.path.join(psc_dir, 'WAY_Native.psc'), encoding='utf-8').read()
natives = set(re.findall(r'(?im)^\s*(?:\w+(?:\[\])?\s+)?Function\s+(\w+)\([^)]*\)\s+global\s+native', native_src))
cpp_src = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
compat_src = open(os.path.join(ROOT, 'Plugin', 'src', 'compat.cpp'), encoding='utf-8').read()   # 0.37.0
cpp_src += compat_src
registered = set(re.findall(r'RegisterFunction\("(\w+)"sv,\s*"WAY_Native"sv', cpp_src))
if not natives or natives != registered:
    fail('WAY_Native natives %r differ from the plugin\'s %r' % (sorted(natives), sorted(registered)))
if 'SendCastSpeed()' not in alias_src.split('Function Setup()')[1].split('EndFunction')[0]:
    fail('WAY_PlayerAlias.Setup must send the casting speed on every load')
if not os.path.exists(os.path.join(ROOT, 'Plugin', 'build', 'Release', 'WhoAreYou.dll')):
    fail('Plugin/build/Release/WhoAreYou.dll is missing: run Plugin/Build-Plugin.ps1')

# ---- summons, powers and Drain Knowledge (0.6.0, Docs/Stage2_Powers_Spec.md) ---------------------
def props_of(rec, sname):
    for n, props in parse_vmad(rec.get('VMAD') or b'', rec.type == 'QUST'):
        if n == sname:
            return {pn: (fid[1] if alias in (-2, -3) else fid) for pn, alias, fid in props}
    return None
SPELL_KIND = {'spell': 0, 'greater': 2, 'lesser': 3}
for oid, (kind, pname, edid, desc) in bonuses.POWERS.items():
    o = find(everything, oid)
    sp = by_edid.get(edid)
    if not o or not sp or o['status'] != 'all':
        fail('power %s: option or spell missing, or the option is not "all"' % oid)
        continue
    if not any(e['type'] == 'spell' and not e.get('hidden') and int(e['form'].split('|')[2], 16) == sp.formid & 0xFFFFFF
               for e in o['effects']):
        fail('power %s: the option does not give %s' % (oid, edid))
    spit = struct.unpack('<IIIfIIffI', sp.get('SPIT'))
    if spit[2] != SPELL_KIND[kind]:
        fail('%s: spell type %d, should be %s' % (edid, spit[2], kind))
    fx = mine.get(struct.unpack('<I', sp.get('EFID'))[0])
    if not fx or fx.get('FULL') != (pname + '\0').encode() or struct.unpack_from('<I', fx.get('DATA'), 0)[0] & 0x8000:
        fail('%s: its effect is missing, misnamed or hidden' % edid)
    elif struct.unpack_from('<II', fx.get('DATA'), 0x50) != struct.unpack_from('<II', sp.get('SPIT'), 16):
        fail('%s: effect casting type/delivery differ from the spell' % edid)
# the two powers: WAY_PowerEffect with the number UsePower expects
for edid, power in (('WAY_FxSpiderCall', 1), ('WAY_FxRaiseBones', 2)):
    pr = props_of(by_edid[edid], 'WAY_PowerEffect')
    if not pr or pr.get('Power') != power or pr.get('Story') is None:
        fail('%s: WAY_PowerEffect should have Power %d and Story' % (edid, power))
if 'If power == 1' not in alias_src or 'ElseIf power == 2' not in alias_src or \
   alias_src.count('Summon(SummonSpider') != 2:
    fail('WAY_PlayerAlias.UsePower: 1 = two spiders, 2 = one skeleton')
# both powers are lesser (Rusted-1, 2026-12-05), so each is limited to one lot of summons at a time
if bonuses.POWERS['creature_spider_daedra'][0] != 'lesser' or bonuses.POWERS['creature_lich'][0] != 'lesser' or \
   'If !StillOut(spiderA) && !StillOut(spiderB)' not in alias_src or 'If !StillOut(lichSkeleton)' not in alias_src:
    fail('Spider Call and Raise Bones: lesser powers, one lot of summons at a time')
# Drain Knowledge: Alteration Apprentice, concentration aimed, 5 Magicka manual cost, 2 Health damage
D = bonuses.DRAIN_KNOWLEDGE
dk, dfx = by_edid['WAY_SpellDrainKnowledge'], by_edid['WAY_FxDrainKnowledge']
spit = struct.unpack('<IIIfIIffI', dk.get('SPIT'))
efit = struct.unpack('<fII', dk.get('EFIT'))
dd = dfx.get('DATA')
if (spit[0], spit[1] & 1, spit[4], spit[5]) != (D['cost'], 1, 2, 2) or efit[0] != D['damage']:
    fail('Drain Knowledge spell: cost %d (manual %d), cast %d, delivery %d, damage %s' % (spit[0], spit[1] & 1, spit[4], spit[5], efit[0]))
if (struct.unpack_from('<i', dd, 0xC)[0], struct.unpack_from('<I', dd, 0x28)[0], struct.unpack_from('<I', dd, 0x40)[0],
        struct.unpack_from('<i', dd, 0x44)[0]) != (18, 25, 0, 24) or not struct.unpack_from('<I', dd, 0)[0] & 0x4:
    fail('Drain Knowledge effect: should damage Health (detrimental value modifier), Alteration, Apprentice')
if dfx.all('CTDA'):
    fail('Drain Knowledge effect: no conditions (the living-only rule is for the XP, in the script)')
pr = props_of(dfx, 'WAY_DrainKnowledgeEffect')
if not pr or pr.get('Every') != D['every'] or pr.get('XpPercent') != D['xp_pct']:
    fail('Drain Knowledge: script numbers %r differ from bonuses.DRAIN_KNOWLEDGE' % pr)
tick = alias_src.split('Function DrainKnowledgeTick')[1].split('EndFunction')[0]
skills = ''.join(re.findall(r'"([^"]*)"', tick.split('StringUtil')[0])).split(',')
if len(skills) != 18 or len(set(skills)) != 18:
    fail('Drain Knowledge: the random skill list should have the 18 skills, has %r' % skills)
# Talos: 10% per shout (actor action 4), registered on every load
if script_bonus([], 'divine_talos', 'talos_ghost') != bv('divine_talos.ghost_chance'):
    fail('Talos ghost: should be a 10% chance')
if 'UpdateInjuryWatch()' not in alias_src.split('Function Setup()')[1].split('EndFunction')[0] or    'UpdateShoutWatch()' not in alias_src.split('Function UpdateInjuryWatch()')[1].split('EndFunction')[0] or \
   'actionType == 4' not in alias_src:
    fail('Talos ghost: Setup must register for shouts (actor action 4)')
# summoned actors: our faction (allied to the player), no respawn, WAY_SummonedActor for 30 s, own AI
fac = by_edid['WAY_SummonFaction']
if not any(struct.unpack('<IiI', x)[0] == 0xDB1 and struct.unpack('<IiI', x)[2] == 2 for x in fac.all('XNAM')):
    fail('WAY_SummonFaction is not allied to PlayerFaction')
for edid, ghost in (('WAY_SummonSpider', False), ('WAY_SummonSkeleton', False), ('WAY_TalosGhost', True)):
    n = by_edid.get(edid)
    if not n or n.type != 'NPC_':
        fail('%s missing' % edid)
        continue
    flags, tpl = struct.unpack_from('<I', n.get('ACBS'), 0)[0], struct.unpack_from('<H', n.get('ACBS'), 18)[0]
    if flags & 0x8 or tpl & (0x4 | 0x10 | 0x20 | 0x200):
        fail('%s: respawns, or takes factions/AI/packages/script from its template' % edid)
    if [struct.unpack_from('<I', x)[0] for x in n.all('SNAM')] != [fac.formid]:
        fail('%s: should be only in WAY_SummonFaction' % edid)
    pr = props_of(n, 'WAY_SummonedActor')
    if not pr or pr.get('Lifetime') != bonuses.SUMMON_SECONDS or ('GhostShader' in pr) != ghost:
        fail('%s: WAY_SummonedActor not set up (%r)' % (edid, pr))
    for sig in ('PKID', 'DOFT', 'TPLT', 'CNTO', 'CNAM', 'RNAM'):
        for x in n.all(sig):
            f = struct.unpack_from('<I', x)[0]
            if f not in mine and f not in sk_type and sig not in ('TPLT', 'RNAM'):
                fail('%s: %s points at a missing form %s' % (edid, sig, hex(f)))
g = by_edid['WAY_TalosGhost']
if not struct.unpack_from('<I', g.get('ACBS'), 0)[0] & 0x80 or \
   struct.unpack('<I', g.get('DOFT'))[0] != by_edid['WAY_TalosGhostOutfit'].formid:
    fail("Talos' ghost: level should follow the player's, in his own outfit")
outfit = by_edid['WAY_TalosGhostOutfit'].get('INAM')
sk_edid = {r.formid: r.edid for r in SK.records}
if sorted(sk_edid.get(f) for f in struct.unpack('<%dI' % (len(outfit) // 4), outfit)) != \
   ['ArmorDraugrBoots', 'ArmorDraugrCuirass', 'ArmorDraugrGauntlets', 'ArmorDraugrHelmet', 'ArmorIronBandedShield']:
    fail("Talos' ghost outfit: should be the Ancient Nord set + the Banded Iron Shield")
if [sk_edid.get(struct.unpack_from('<I', d)[0]) for d in g.all('CNTO')] != ['DraugrSword']:
    fail("Talos' ghost: should carry only an Ancient Nord sword")
if bonuses.DRAIN_KNOWLEDGE['damage'] != 7:
    fail('Drain Knowledge: 7 damage per second (Rusted-1, 2026-12-06)')
alias_props = props_of(by_edid['WAY_CreatorQuest'], 'WAY_PlayerAlias')
for pn, edid in (('SummonSpider', 'WAY_SummonSpider'), ('SummonSkeleton', 'WAY_SummonSkeleton'),
                 ('TalosGhost', 'WAY_TalosGhost')):
    if not alias_props or alias_props.get(pn) != by_edid[edid].formid:
        fail('WAY_PlayerAlias.%s should be %s' % (pn, edid))

# ---- fears (Stage 3 step 1, Docs/Stage3_Fears_Spec.md) ----------------------------------------------
F = bonuses.FEARS
ap = alias_props or {}
if ap.get('FearKeys') != [f[0] for f in F] or ap.get('FearOvercomeAt') != [f[3] for f in F] or \
   ap.get('FearConquerAt') != [f[4] for f in F]:
    fail('WAY_PlayerAlias fear arrays differ from bonuses.FEARS')
if any(not n.endswith('.') for n in ap.get('FearNames', [])) or any(not n.endswith(' ') for n in ap.get('FearRows', [])) \
   or len(ap.get('FearRows', [])) != len(F):
    fail('Fear names must end in "." and MCM rows in a space (Papyrus string pooling)')
decisions = {k: (bv(F[bonuses.FEAR_INDEX[k]][1] + '.overcome'), bv(F[bonuses.FEAR_INDEX[k]][1] + '.conquer'))
             for k in ('werewolves', 'caves', 'undead')}   # 8/24, 10/30 and 40/120 at first
for k, (ov, cq) in decisions.items():
    f = F[bonuses.FEAR_INDEX[k]]
    if (f[3], f[4]) != (ov, cq):
        fail('fear %s: overcome %d / conquer %d expected' % (k, ov, cq))
for i, (key, oid, name, ov, cq, fight) in enumerate(F):
    o = find(everything, oid)
    ab = by_edid.get(bonuses.ability_edid(oid))
    if not o or not ab or ab.type != 'SPEL':
        fail('fear %s: option or ability missing' % key)
        continue
    if ap.get('FearAbilities', [None] * len(F))[i] != ab.formid:
        fail('fear %s: FearAbilities should be %s' % (key, ab.edid))
    if not any(e['type'] == 'spell' and not e.get('hidden') and int(e['form'].split('|')[2], 16) == ab.formid & 0xFFFFFF
               for e in o['effects']):
        fail('fear %s: the option does not give its ability' % key)
    sc = [e for e in o['effects'] if e['type'] == 'script' and e.get('what') == 'fear']
    if len(sc) != 1 or sc[0]['value'] != float(i) or sc[0].get('who') != key:
        fail('fear %s: needs one "fear" script bonus with value %d and who %r' % (key, i, key))
    want_status = bonuses.CONQUERED[key][5] if key in bonuses.CONQUERED else 'part'
    if o['status'] != want_status:
        fail('fear %s: status should be %r (its Conquered perk\'s "later" parts decide it)' % (key, want_status))
    entry = bonuses.PERKS.get(oid) or bonuses.SCRIPT_CARRIERS.get(oid)
    text = entry[1] if entry else ''
    if ' %d ' % ov not in text:
        fail('fear %s: its text does not say %d' % (key, ov))
    glob = by_edid.get(bonuses.fight_global(key))
    fg = ap.get('FightGlobals', [0] * len(F))[i]
    if fight != bool(fg) or (fight and (not glob or glob.formid != fg)):
        fail('fear %s: FightGlobals wrong' % key)
    # every condition on the ability that reads a global reads this fear's (or the underground one)
    for cd in ab.all('CTDA'):
        if struct.unpack_from('<H', cd, 8)[0] == 74:
            g = struct.unpack_from('<I', cd, 12)[0]
            ok = {by_edid[bonuses.UNDERGROUND_GLOBAL].formid} | ({glob.formid} if glob else set())
            if g not in ok:
                fail('fear %s: its ability reads another fear\'s global %s' % (key, hex(g)))
    want_global = fight and any(len(x) > 2 and x[2] == 'fight_' + key for x in bonuses.B[oid][1]) if oid in bonuses.B else False
    if want_global and not any(struct.unpack_from('<HxxI', cd, 8) == (74, glob.formid) for cd in ab.all('CTDA')):
        fail('fear %s: "while fighting them" effects are not conditioned on %s' % (key, glob.edid))
# ---- Conquered perks (Stage 3 step 2, 0.8.0) ---------------------------------------------------------
opt_forms = {int(e['form'].split('|')[2], 16) for o in everything for e in o['effects'] if e['type'] == 'spell'}
for i, (key, oid, name, ov, cq, fight) in enumerate(F):
    got = ap.get('ConquerAbilities', [None] * len(F))[i]
    if key in bonuses.CONQUER_LATER_ONLY:
        if got != 0:
            fail('fear %s: no Conquered ability yet (its perk is all "later")' % key)
        continue
    cab = by_edid.get(bonuses.ability_edid(bonuses.conquer_key(key)))
    if not cab or cab.type != 'SPEL' or got != cab.formid:
        fail('fear %s: ConquerAbilities should be its Conquered ability' % key)
        continue
    if cab.formid & 0xFFFFFF in opt_forms:
        fail('fear %s: the Conquered ability must not be given by the creator (options.json)' % key)
    carrier = by_edid.get('WAY_FxPerk_' + bonuses.conquer_key(key))
    if not carrier or struct.pack('<I', carrier.formid) not in cab.all('EFID'):
        fail('fear %s: the Conquered ability lacks its carrier (Active Effects text)' % key)
    text = (bonuses.PERKS.get(bonuses.conquer_key(key)) or bonuses.SCRIPT_CARRIERS.get(bonuses.conquer_key(key)))[1]
    if 'dungons' in text or '  ' in text:
        fail('fear %s: Conquered text typo' % key)
    glob = by_edid.get(bonuses.fight_global(key))
    for cd in cab.all('CTDA'):
        if struct.unpack_from('<H', cd, 8)[0] == 74:
            g = struct.unpack_from('<I', cd, 12)[0]
            _beside = {'wolves': 'WAY_WolvesBesideGlobal', 'bears': 'WAY_BearsBesideGlobal',
                       'werewolves': 'WAY_WerewolvesBesideGlobal'}.get(key)   # 0.28.0: "beside you" (Stage 5c)
            if g not in {by_edid[bonuses.UNDERGROUND_GLOBAL].formid} | ({glob.formid} if glob else set())                     | ({by_edid[_beside].formid} if _beside else set()):
                fail('fear %s: its Conquered ability reads another fear\'s global' % key)
    if any(len(x) > 2 and x[2] == 'fight_' + key for x in bonuses.CONQUERED[key][1]) and not fight:
        fail('fear %s: "while fighting them" needs the fear\'s fight global' % key)
if ap.get('SummonBoostFear') != list(bonuses.SUMMON_BOOST) or \
   ap.get('SummonBoost') != [by_edid[bonuses.ability_edid(bonuses.summon_key(k))].formid for k in bonuses.SUMMON_BOOST]:
    fail('WAY_PlayerAlias SummonBoostFear/SummonBoost differ from bonuses.SUMMON_BOOST')
if sk_edid.get(ap.get('SummonUndeadKeyword')) != 'MagicSummonUndead' or \
   ap.get('ConquerBanditBonus') != bonuses.CONQUER_BANDIT_BONUS or ap.get('ConquerUndeadCast') != bonuses.CONQUER_UNDEAD_CAST:
    fail('WAY_PlayerAlias Conquered numbers/keyword wrong')
# extra summons: like Twin Souls (entry point 68), added after it (priority 1)
for k in ('daedra', 'undead'):
    pk = by_edid.get('WAY_Perk_' + bonuses.conquer_key(k))
    subs = pk.subs if pk else []
    if not any(sg == 'DATA' and len(d) == 3 and d[0] == 68 and d[1] == 2 and subs[n - 1][1][2] == 1
               for n, (sg, d) in enumerate(subs) if n > 0 and subs[n - 1][0] == 'PRKE'):
        fail('Conquered %s: needs an "add 1" summon entry (point 68, priority 1)' % k)
def _body(src, fn):
    return src.split('Function ' + fn)[1].split('EndFunction')[0] if 'Function ' + fn in src else ''
if 'Conquer(i)' not in _body(alias_src, 'AddFearProgress(int i, int n)'):
    fail('WAY_PlayerAlias.AddFearProgress must conquer at FearConquerAt')
cq = _body(alias_src, 'Conquer(int i)')
for need in ('fearStage[i] = 3', 'Spell ability = ConquerSpellOf(i)', 'PlayerRef.AddSpell(ability, false)', '"Fear conquered: " + FearNames[i]', 'SendFearsToPlugin()',
             'UpdateSummonBoost()', 'UpdateFoes()'):
    if need not in cq:
        fail('WAY_PlayerAlias.Conquer: missing %r' % need)
if 'PlayerRef.RemoveSpell(ConquerSpellOf(i))' not in _body(alias_src, 'ClearBonuses()'):
    fail('WAY_PlayerAlias.ClearBonuses must remove the Conquered abilities')
for need in ('SetBanditLootBonus(bonus)', 'SetSummonCastSpeed(summonCast, SummonUndeadKeyword)'):
    if need not in _body(alias_src, 'SendFearsToPlugin()'):
        fail('WAY_PlayerAlias.SendFearsToPlugin: missing %s' % need)
if 'FightCounts(' not in _body(alias_src, 'NoteFoe(Actor a)') or 'FightCounts(' not in _body(alias_src, 'UpdateFoes()'):
    fail('the fight globals must also run for conquered fears (FightCounts)')
_watch = open(os.path.join(psc_dir, 'WAY_WatchEffect.psc'), encoding='utf-8').read()
if 'Story.NoteSummon(target)' not in _body(_watch.replace('Event OnEffectStart', 'Function OnEffectStart').replace(
        'EndEvent', 'EndFunction'), 'OnEffectStart'):
    fail('WAY_WatchEffect.OnEffectStart must call Story.NoteSummon')
_native = open(os.path.join(psc_dir, 'WAY_Native.psc'), encoding='utf-8').read()
_cpp = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
for fn in ('SetBanditLootBonus', 'SetSummonCastSpeed', 'IsPlayerSummon'):
    if fn + '(' not in _native or '"%s"sv' % fn not in _cpp:
        fail('WAY_Native.%s: declared in WAY_Native.psc and registered in main.cpp' % fn)
for need in ('BoostContainer(ref, bonus)', 'g_lootBonus.store(0.0f', 'g_summonPercent.store(0.0f',
             'HasEffectKeyword(spell, g_summonKeyword'):
    if need not in _cpp:
        fail('WhoAreYou.dll Conquered parts: missing %r' % need)
_mcm = open(os.path.join(psc_dir, 'WAY_MCM.psc'), encoding='utf-8').read()
if 'value = "Conquered "' not in _mcm or 'TestJump(' not in _mcm:
    fail('WAY_MCM: the "Conquered " row and the jump testing tool')

# ---- Injuries and Losses (Stage 3 step 3, Docs/Stage3_Injuries_Spec.md) ----------------------------
if bonuses.SNEAK_FAR != 105 or '1.5 meters' not in bonuses.PERKS[bonuses.conquer_key('falmer')][1]:
    fail('Falmer conquered: 1.5 m (Rusted-1, 2026-12-06)')
_built = [o for o in bonuses.INJURIES if o in bonuses.B]
sk_id = {r.edid: r.formid for r in Plugin(r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data\Skyrim.esm', types={'GLOB'}).records}
for oid in bonuses.INJURIES:
    o = find(everything, oid)
    if not o:
        fail('injury %s: no such option in options.json' % oid)
        continue
    if o['status'] != bonuses.status(oid):
        fail('injury %s: status %r, bonuses.py says %r' % (oid, o['status'], bonuses.status(oid)))
    if oid not in bonuses.B:
        if o['status'] != 'none':
            fail('injury %s: nothing built, so "none"' % oid)
        continue
    ab = by_edid.get(bonuses.ability_edid(oid))
    if not ab or not any(e['type'] == 'spell' and int(e['form'].split('|')[2], 16) == ab.formid & 0xFFFFFF for e in o['effects']):
        fail('injury %s: the option does not give its ability' % oid)
    carrier = by_edid.get('WAY_FxPerk_' + oid)
    if not carrier or struct.pack('<I', carrier.formid) not in ab.all('EFID'):
        fail('injury %s: no Active Effects text (carrier)' % oid)
    for cd in ab.all('CTDA'):
        if struct.unpack_from('<H', cd, 8)[0] == 74:
            g = struct.unpack_from('<I', cd, 12)[0]
            if g not in {by_edid[bonuses.DWEMER_GLOBAL].formid, sk_id.get('GameHour'), sk_id.get('PlayerFollowerCount'),
                         sk_id.get('PlayerAnimalCount')}:
                fail('injury %s: reads an unexpected global %s' % (oid, hex(g)))
if ap.get('InjuryAbility') != [by_edid[bonuses.ability_edid(o)].formid for o in _built] or    ap.get('InjuryTitle') != [bonuses.B[o][0] + ' ' for o in _built] or len(ap.get('InjuryScript', [])) != len(_built)    or len(ap.get('InjuryScriptValue', [])) != len(_built):
    fail('WAY_PlayerAlias Injury* arrays differ from the built injuries')
_hb = find(everything, 'bad_headbutting_rocks')
if not _hb or not any(e['type'] == 'script' and e.get('what') == 'persuade' and e['value'] == -bv('bad_headbutting_rocks.persuade') for e in _hb['effects']):
    fail('Headbutting rocks: persuasion 25% harder (script)')
# 0.16.0: Stiff Fingers is the DLL's attack speed (-15% for every attack), no WeaponSpeedMult effect is left
_cf = find(everything, 'bad_the_snapped_bowstring')
if not _cf or not any(e['type'] == 'script' and e.get('what') == 'attack_speed' and e['value'] == -bv('bad_the_snapped_bowstring.attack_speed') and not e.get('who')
                      for e in _cf['effects']):
    fail('Cut Fingers: attack_speed -15 for every attack (script)')
_ci = _built.index('bad_the_snapped_bowstring') if 'bad_the_snapped_bowstring' in _built else -1
if _ci < 0 or ap.get('InjuryScript', [''] * 99)[_ci] != 'attack_speed' or ap.get('InjuryScriptValue', [0] * 99)[_ci] != -bv('bad_the_snapped_bowstring.attack_speed'):
    fail('Cut Fingers: the Testing page must add attack_speed -15 too (InjuryScript)')
for _r in full.records:
    if _r.type == 'MGEF' and _r.edid.startswith('WAY_') and struct.unpack_from('<i', _r.get('DATA'), 0x44)[0] == 85 \
       and struct.unpack_from('<I', _r.get('DATA'), 0x40)[0] == 0:
        fail('%s still changes WeaponSpeedMult (speed is the DLL\'s now)' % _r.edid)
if ap.get('DwemerGlobal') != by_edid[bonuses.DWEMER_GLOBAL].formid or sk_edid.get(ap.get('DwemerRuin')) != bonuses.DWEMER_RUIN    or 'DwemerGlobal.SetValue(' not in _body(alias_src, 'UpdateUnderground()'):
    fail('the Dwemer trap: WAY_InDwemerRuin must be set on location change')
_clr2 = _body(alias_src, 'ClearBonuses()')
if 'RemoveSpell(InjuryAbility[i])' not in _clr2:
    fail('WAY_PlayerAlias.ClearBonuses must remove test-added injuries')
if 'Creator.Story().TestAddAllInjuries()' not in _mcm or 'Creator.Story().TestAddInjury(' not in _mcm:
    fail('WAY_MCM: the Testing page Injuries section')

# 0.9.1: speed changes need the carry-weight nudge, conditioned or not (the injuries' speed didn't apply)
_speed = {by_edid[bonuses.EFFECTS[k][0]].formid for k in bonuses.SPEED_KEYS if bonuses.EFFECTS[k][0] in by_edid}
_nudge = struct.pack('<I', by_edid[bonuses.EFFECTS['carry_nudge'][0]].formid)
for r in by_edid.values():
    if r.type == 'SPEL' and any(struct.unpack('<I', e)[0] in _speed for e in r.all('EFID')) and _nudge not in r.all('EFID'):
        fail('%s changes speed but has no carry-weight nudge, so the speed never applies' % r.edid)
# ---- 0.9.2: the injuries' moment parts ---------------------------------------------------------------
if any(bonuses.status(o) != 'all' for o in bonuses.INJURIES):
    fail('every injury and loss is fully built in 0.9.2')
_M = bonuses.INJURY_MOMENTS
_shop = ap.get('AlchShopSpells') or []
_frenzy = sk_edid_id = None
for _f in _shop:
    _r = by_id_full = {r.formid: r for r in full.records}.get(_f)
    if not _r or _r.type != 'SPEL':
        fail('AlchShopSpells: %s is not one of our spells' % hex(_f))
        break
    _efs = [struct.unpack('<I', e)[0] for e in _r.all('EFID')]
    if 0x00073F29 in _efs:   # AlchInfluenceAggUp = Frenzy
        fail("Ate the alchemist's shop must leave out Frenzy (Rusted-1)")
    if any(struct.unpack('<fII', it)[2] not in (0, _M['alch_shop_seconds']) for it in _r.all('EFIT')):
        fail("Ate the alchemist's shop: %s must last %d seconds (or be instant)" % (_r.edid, _M['alch_shop_seconds']))
if len(_shop) != 54:
    fail("Ate the alchemist's shop: 54 ingredient effects (55 minus Frenzy), found %d" % len(_shop))
if 0x00073F30 not in [struct.unpack('<I', e)[0] for f in _shop for r in full.records if r.formid == f for e in r.all('EFID')]:
    fail("Ate the alchemist's shop keeps Paralysis (Rusted-1)")
if len(ap.get('RawFoods') or []) != len(_M['raw_foods']) or ap.get('InjuryKey') != bonuses.INJURIES:
    fail('WAY_PlayerAlias: RawFoods / InjuryKey')
_sun = by_edid.get('WAY_FxSunBurn')
_sd = _sun.get('DATA') if _sun else b''
if not _sun or struct.unpack_from('<Ii', _sd, 0x40) != (0, 24) or struct.unpack_from('<i', _sd, 0x10)[0] != 41    or not struct.unpack_from('<I', _sd, 0)[0] & 0x4 or struct.unpack_from('<I', _sd, 0)[0] & 0x2:
    fail('WAY_FxSunBurn: a detrimental Health rate (Value Modifier), resisted by Fire Resistance, no Recover')
_sa = by_edid[bonuses.ability_edid('bad_allergic_to_the_sun')]
if struct.pack('<I', _sun.formid) not in _sa.all('EFID'):
    fail('Sun Allergy: the sun damage effect is missing')
for _nat in ('SetCastSlow(float factor)', 'SetCraftWatch(bool forge, bool alchemy)', 'SetHarvestLoss(float pct)'):
    if 'Function %s global native' % _nat not in open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_Native.psc'),
                                                       encoding='utf-8').read():
        fail('WAY_Native.%s must be declared' % _nat)
_cpp2 = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
for _need in ('"SetCastSlow"sv', '"SetCraftWatch"sv', '"SetHarvestLoss"sv', 'AddEventSink(&g_craftSink)',
              'AddEventSink(&g_harvestSink)', 'speed /= slow', '"WAY_Crafted"', '"WAY_HarvestLost"',
              '0x00088105', '0x000F46CE'):
    if _need not in _cpp2:
        fail('WhoAreYou.dll (injuries 0.9.2): missing %r' % _need)
_iw = _body(alias_src, 'UpdateInjuryWatch()')
for _need in ('WAY_Native.SetCastSlow(', 'WAY_Native.SetCraftWatch(', 'WAY_Native.SetHarvestLoss(',
              'RegisterForActorAction(2)', 'UpdateJumpWatch()', 'ShopTick()'):
    if _need not in _iw:
        fail('WAY_PlayerAlias.UpdateInjuryWatch: missing %s' % _need)
for _need in ('RegisterForModEvent("WAY_Crafted", "OnCrafted")', 'RegisterForModEvent("WAY_HarvestLost", "OnHarvestLost")',
              'RegisterForMenu("Crafting Menu")'):
    if _need not in _body(alias_src, 'Setup()'):
        fail('WAY_PlayerAlias.Setup: missing %s' % _need)
if 'UpdateInjuryWatch()' not in _body(alias_src, 'ClearBonuses()') or 'UpdateInjuryWatch()' not in _body(alias_src, 'TestAddInjury(int i)'):
    fail('WAY_PlayerAlias: Reset and the Testing page must refresh the injury watch')
_creator = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_Creator.psc'), encoding='utf-8').read()
if not _creator.split('Confirmed = true', 1)[-1].lstrip().startswith('Story().UpdateInjuryWatch()'):
    fail('WAY_Creator: writing the story must start the injury watch')
for _need in ('story.TestSetAlways(', 'story.TestAlchShop()', 'story.TestFusMishap()', 'story.TestRawMeat()',
              'story.TestMagicFire()'):
    if _need not in _mcm:
        fail('WAY_MCM Testing page: missing %s' % _need)

# ---- 0.10.0: the Good moments' starting bonuses (Stage 4 step 1) ----------------------------------
_good = [o for o in everything if o['id'].startswith('good_')]
if len(_good) != 35:
    fail('Stage 4: 35 Good moments expected, found %d' % len(_good))
for o in _good:
    want = 'none' if o['id'] in bonuses.GOOD_NOT_YET else None
    if want and o['status'] != 'none' or not want and o['status'] not in ('all', 'part'):
        fail('%s: status %r' % (o['id'], o['status']))
for oid in ('good_the_runaway_atronach', 'good_lost_in_a_dwemer_factory', 'good_joining_the_vigilants',
            'good_around_the_world'):
    if bonuses.status(oid) != 'all':
        fail('%s has no chain or power left: should be "all"' % oid)
_skspel = {r.edid: r.formid for r in SK.records if r.type == 'SPEL'}
for oid, edids in bonuses.VANILLA_SPELLS.items():
    o = find(everything, oid)
    for e in edids:
        if e not in _skspel or not any(x.get('form') == '__formData|Skyrim.esm|0x%X' % _skspel[e] for x in o['effects']):
            fail('%s: the vanilla spell %s is not given' % (oid, e))
if 'ElseIf !PlayerRef.HasSpell(s)' not in _creator:
    fail('WAY_Creator: a spell the player already knows must not be added (or removed by Reset)')
# Quick Hands (0.16.0): melee weapons swing 10% faster through the DLL; the ability keeps its 20 Stamina
for _oid in ('good_a_werewolf_best_friend', 'good_watching_the_fighters'):
    _o = find(everything, _oid)
    if not _o or not any(e['type'] == 'script' and e.get('what') == 'attack_speed' and e['value'] == bv(_oid + '.swing')
                         and e.get('who') == 'melee' for e in _o['effects']):
        fail('%s: melee weapons swing 10%% faster (attack_speed melee 10)' % _oid)
_ab = by_edid[bonuses.ability_edid('good_a_werewolf_best_friend')]
_mags = sorted(round(struct.unpack('<fII', it)[0], 3) for it in _ab.all('EFIT'))
if 20.0 not in _mags:
    fail('A werewolf best friend: 20 Stamina, got %r' % _mags)
# hit spells: knockdown 4 s (vanilla paralysis), cleansing light 5/s for 10 s, resisted by fire
_kn = by_edid.get('WAY_SpArrowKnockdown'); _cl = by_edid.get('WAY_SpCleansingLight')
if not _kn or struct.unpack('<fII', _kn.get('EFIT'))[2] != 4:
    fail('WAY_SpArrowKnockdown: 4 seconds')
_clfx = by_edid.get('WAY_FxCleansingLight')
if not _cl or struct.unpack('<fII', _cl.get('EFIT')) != (5.0, 0, 10) or not _clfx or \
   struct.unpack_from('<i', _clfx.get('DATA'), 0x10)[0] != 41 or struct.unpack_from('<I', _clfx.get('DATA'), 0x54)[0] != 1:
    fail('Cleansing Light: 5 per second for 10 s, Fire Resistance, contact delivery')
# script parts
for _need in ('"summon_boost"', '"dwemer_friends"', '"vampire_dust"', '"lockpicks"', '"school_cast"', '"harvest_double"'):
    if 'what == %s' % _need not in _body(alias_src, 'AddBonus(string what, float value, string who, int races)'):
        fail('WAY_PlayerAlias.AddBonus: %s' % _need)
_cb = _body(alias_src, 'ClearBonuses()')
for _need in ('summonGood[i] = false', 'SetEnemy(PlayerFaction, true, true)', 'vampireDustExtra = 0',
              'lockpickPct = 0.0', 'harvestDouble = 0.0', 'schoolCast[i] = 0.0'):
    if _need not in _cb:
        fail('WAY_PlayerAlias.ClearBonuses: missing %s' % _need)
if 'BoostFits(a, k)' not in _body(alias_src, 'BoostSummon(Actor a)') or 'VampireDust' not in _body(alias_src, 'OnPlayerKill(Actor victim)') \
   or 'Lockpick' not in _body(alias_src, 'FindBonus(Form item)'):
    fail('WAY_PlayerAlias: summon kinds, vampire dust, lockpicks')
if len(ap.get('SummonBoostKind') or []) != len(ap.get('SummonBoostFear') or []) or \
   list(ap.get('SummonBoostFear') or []) != list(bonuses.SUMMON_BOOST):
    fail('WAY_PlayerAlias: SummonBoostKind must have one slot per summon boost')
for _nat in ('SetSchoolCastSpeed(string school, float percent)', 'SetHarvestDouble(float pct)'):
    if 'Function %s global native' % _nat not in _native:
        fail('WAY_Native.%s must be declared' % _nat)
for _need in ('"SetSchoolCastSpeed"sv', '"SetHarvestDouble"sv', 'SchoolPercent(spell)', 'g_harvestDouble.store(0.0f',
              'AddObjectToContainer(item, nullptr, n, nullptr)'):
    if _need not in _cpp:
        fail('WhoAreYou.dll (0.10.0): missing %r' % _need)

# Testing page "Testing: Good moments" (0.10.0): every built Good moment can be added; Reset forgets them
_gt = list(ap.get('GoodTestId') or [])
if len(_gt) != len(set(_gt)) or set(_gt) != {o['id'] for o in _good if o['status'] != 'none'}:
    fail('WAY_PlayerAlias.GoodTestId: every built Good moment, once')
if 'Creator.TestAddGood(' not in _mcm or 'Pages[3] = GOOD_TEST_PAGE' not in _mcm or    'AddGoodTests(story)' in _body(_mcm, 'AddInjuryTests(WAY_PlayerAlias story)'):
    fail('WAY_MCM: Good moments get their own Testing page (SkyUI: 128 options a page)')
if 'testGoodCount = 0' not in _body(_creator, 'ResetStory()') or 'ApplyEffect(' not in _body(_creator, 'TestAddGood(string oid)'):
    fail('WAY_Creator: TestAddGood applies the options.json effects; Reset forgets the test list')

# ---- 0.11.0: the Good chains' goals and the choice (Stage 4 step 2) -------------------------------
gc = props_of(by_edid['WAY_CreatorQuest'], 'WAY_GoodChains') or {}
G = bonuses.GOOD_CHAINS
if gc.get('ChainKey') != [c[0] for c in G] or gc.get('CounterKey') != [k[0] for k in bonuses.COUNTERS]:
    fail('WAY_GoodChains: chain or counter keys differ from bonuses (or the script is not on the player alias)')
for col, pos in (('ChainCounter', 1), ('ChainCounterA', 3), ('ChainCounterB', 5)):
    if gc.get(col) != [bonuses.COUNTER_INDEX[c[pos]] if len(c) > pos else -1 for c in G]:
        fail('WAY_GoodChains.%s differs from bonuses.GOOD_CHAINS' % col)
for col, pos in (('ChainGoal', 2), ('ChainGoalA', 4), ('ChainGoalB', 6)):
    if gc.get(col) != [c[pos] if len(c) > pos else 0 for c in G]:
        fail('WAY_GoodChains.%s differs from bonuses.GOOD_CHAINS' % col)
_kinds = {'event', 'stat', 'all_stat', 'av', 'days'}
for k in bonuses.COUNTERS:
    if k[2] not in _kinds or (k[2] in ('stat', 'all_stat')) != bool(k[3]) or (k[2] == 'av') != bool(k[5]) \
       or not k[1].endswith(' '):
        fail('counter %s: kind/stat/actor value/row text do not fit' % k[0])
for i, c in enumerate(G):
    o = find(everything, c[0])
    if not o or not any(e['type'] == 'script' and e['what'] == 'good_chain' and int(e['value']) == i for e in o['effects']):
        fail('%s: does not start chain %d' % (c[0], i))
        continue
    if any(k.startswith(('kill_', 'summon_')) for k in c[1::2]) and not any(e.get('hidden') and e['type'] == 'spell' for e in o['effects']):
        fail('%s: kill and summon goals need the watcher' % c[0])
    if len(c) > 3 and (c[4] <= c[2] and c[3] == c[1] or c[6] <= c[2] and c[5] == c[1]):
        fail('%s: a Mastery goal on the same count must be above goal 1' % c[0])
    msg = by_edid.get('WAY_ChainChoice_' + c[0][5:])
    if (len(c) > 3) != (c[0] in bonuses.CHAIN_CHOICES) or (len(c) > 3) != bool(msg):
        fail('%s: choice chains need both perk texts and a pop-up; one-goal chains neither' % c[0])
    elif msg and [x.rstrip(b'\x00').decode() for x in msg.all('ITXT')] != ['First perk', 'Second perk', 'Later']:
        fail('%s: the pop-up needs First perk / Second perk / Later' % c[0])
if any(not t.endswith(' ') for t in gc.get('ChainTitle', [])):
    fail('WAY_GoodChains.ChainTitle: displayed literals end in a space')
_alias = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_PlayerAlias.psc'), encoding='utf-8').read()
if 'Chains().CountKill(victim, source)' not in _body(_alias, 'OnPlayerKill(Actor victim)') \
   or 'Chains().ClearAll()' not in _body(_alias, 'ClearBonuses()') or '"good_chain"' not in _body(_alias, 'AddBonus('):
    fail('WAY_PlayerAlias: kills, Reset and AddBonus("good_chain") must reach WAY_GoodChains')
# 0.11.2: summons are counted by what appears (raised dead and other mods' summons too)
_gcsrc = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_GoodChains.psc'), encoding='utf-8').read()
if 'Chains().NoteSummon(a)' not in _body(_alias, 'NoteSummon(Actor a)')    or 'HasMagicEffectWithKeyword(SummonUndeadKeyword)' not in _body(_gcsrc, 'NoteSummon(Actor a)')    or 'HasKeyword(ActorTypeDaedra)' not in _body(_gcsrc, 'NoteSummon(Actor a)') or not gc.get('ActorTypeDaedra'):
    fail('WAY_GoodChains: summons (undead, raised dead, daedra) must be counted from the watcher')
# 0.11.3: raised corpses were missed by the cloak: after every cast, the DLL's list of commanded actors
if '"GetPlayerSummons"sv' not in _cpp or 'commandedActors' not in _cpp    or 'WAY_Native.GetPlayerSummons()' not in _body(_gcsrc, 'CheckSummonsSoon()')    or 'CheckSummonsSoon()' not in _gcsrc.split('Event OnActorAction')[1].split('EndEvent')[0]:
    fail('WAY_GoodChains: summons and raised dead must be read from the DLL after a cast (0.11.3)')
# ---- 0.12.0: the chains' perks (Stage 4 step 3a) -------------------------------------------------
_parts = bonuses.CHAIN_PARTS
for _gi, _c in enumerate(G):
    _own = ['a'] if len(_c) == 3 else list(_parts)
    for _pi, _part in enumerate(_parts):
        _key = (_c[0], _part)
        _ab = (gc.get('ChainAbility' + _part.upper()) or [0] * len(G))[_gi]
        if _part not in _own:
            if _key in bonuses.CHAIN_PERKS or _key in bonuses.CHAIN_LATER or _ab:
                fail('%s has no part %s (one-goal chain)' % _key)
            continue
        if _key not in bonuses.CHAIN_PERKS and _key not in bonuses.CHAIN_LATER:
            fail('%s part %s: neither built nor listed as still to come' % _key)
        _rec = by_edid.get(bonuses.ability_edid(bonuses.chain_key(*_key)))
        if (_key in bonuses.CHAIN_PERKS) != bool(_rec) or (_rec and (_ab & 0xFFFFFF) != (_rec.formid & 0xFFFFFF)):
            fail('%s part %s: its ability is missing or not given by WAY_GoodChains' % _key)
        if (gc.get('ChainLater' + _part.upper()) or [''] * len(G))[_gi] != bonuses.CHAIN_LATER.get(_key, ''):
            fail('%s part %s: the "still to come" text differs' % _key)
_whats = {'summon_boost', 'harvest_double', 'ingredients', 'cast_speed', 'vampire_dust', 'school_cast',
          'harvest_more'} | bonuses.SPEED_WHATS
for _key, _v in bonuses.CHAIN_PERKS.items():
    for _w, _val, _who in _v[4]:
        if _w not in _whats or _w == 'summon_boost' and _who not in bonuses.SUMMON_BOOST \
           or _w == 'harvest_more' and _who not in ('3', '4', '5') \
           or _w == 'attack_speed' and (_who or '') not in bonuses.ATTACK_KINDS \
           or _w in ('keyword_cast', 'dual_keyword_cast') and _who not in bonuses.CAST_KEYWORDS \
           or _w == 'undead_slow' and not (_who or '').isdigit() or _w == 'weapon_hand_cast' and _who:
            fail('%s part %s: unknown script bonus %s %s' % (_key[0], _key[1], _w, _who))
    if _v[1].endswith(' ') or '  ' in _v[1] or not _v[1].endswith('.'):
        fail('%s part %s: text spacing / full stop' % _key)
if 'GrantForStage(i)' not in _body(_gcsrc, 'Choose(int i, int which)') or 'GrantForStage(i)' not in _body(_gcsrc, 'CheckChain(int i)') \
   or 'PlayerRef.RemoveSpell(ab)' not in _body(_gcsrc, 'ClearAll()') or 'GrantAll()' not in _gcsrc.split('Event OnPlayerLoadGame')[1].split('EndEvent')[0] \
   or 'story.AddBonus(' not in _body(_gcsrc, 'Grant(int i, int part)'):
    fail('WAY_GoodChains: perks must be given on choosing and Mastery, again on load, and removed on Reset')
for _h in ['WAY_SpChainParalyze10'] + ['WAY_SpChainSlow%d' % bv(k) for k in ('good_arrow_through_the_window.bm_slow',
             'good_watching_the_fighters.am_slow', 'good_throwing_hands.bm_slow')]:
    if _h not in by_edid:
        fail('hit spell %s missing' % _h)
# ---- 0.13.0: the chain perks' hits and kills (Stage 4 step 3b build 1) ---------------------------
import struct as _st
def _same(fid, edid):
    return edid in by_edid and (fid or 0) & 0xFFFFFF == by_edid[edid].formid & 0xFFFFFF
for _e, (_prop, _n, _effs) in bonuses.SCRIPT_SPELLS.items():
    _r = by_edid.get(_e)
    if not _r or _st.unpack_from('<I', _r.get('SPIT'), 20)[0] != 3 or not _same(gc.get(_prop), _e):
        fail('%s: missing, not a Target Actor spell, or not WAY_GoodChains.%s' % (_e, _prop))
    for _fx, _m, _d in _effs:
        if _fx in bonuses.CHAIN_HIT_EFFECTS:
            _mg = by_edid.get(_fx)
            if not _mg or _st.unpack_from('<I', _mg.get('DATA'), 0x54)[0] != 3:
                fail('%s: missing or not delivered to a Target Actor' % _fx)
for _e, (_t, _n, _prop) in bonuses.CHAIN_HELPERS.items():
    _r = by_edid.get(_e)
    if not _r or b'WAY_SummonedActor' not in (_r.get('VMAD') or b'') or not _same(gc.get(_prop), _e):
        fail('%s: missing, without WAY_SummonedActor, or not WAY_GoodChains.%s' % (_e, _prop))
for _k, _v in bonuses.CHAIN_HIT.items():
    if gc.get('Hit' + _k) != _v:
        fail('WAY_GoodChains.Hit%s is %r, the design says %r' % (_k, gc.get('Hit' + _k), _v))
if gc.get('ReactName') != list(bonuses.CHAIN_REACTS) \
   or gc.get('ReactChain') != [o for o, _ in bonuses.CHAIN_REACTS.values()] \
   or gc.get('ReactPart') != [bonuses.CHAIN_PARTS.index(_p) for _, _p in bonuses.CHAIN_REACTS.values()]:
    fail('WAY_GoodChains: ReactName / ReactChain / ReactPart differ from bonuses.CHAIN_REACTS')
_ausrc = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_ChainAuras.psc'), encoding='utf-8').read()
for _n, _key in bonuses.CHAIN_REACTS.items():
    _where = _body(_ausrc, 'Refresh()') if _n in bonuses.AURA_REACTS else _body(_gcsrc, 'UpdateReactions()')
    if ('Reacts("%s")' % _n) not in _where:
        fail('%s never reads the reaction %s' % ('WAY_ChainAuras.Refresh' if _n in bonuses.AURA_REACTS
                                                 else 'WAY_GoodChains.UpdateReactions', _n))
    if _key not in bonuses.CHAIN_PERKS:
        fail('%s part %s reacts but has no perk' % _key)
    if _n in bonuses.WATCHED_REACTS and _key[0] not in bonuses.CHAIN_NEEDS_WATCHER:
        fail('%s reacts to hits or kills but its option does not give the watcher' % _key[0])
if not _same(gc.get('WatcherAbility'), 'WAY_AbWatcher') or 'WAY_SpChainDisarm' not in by_edid:
    fail('WAY_GoodChains.WatcherAbility / the disarm hit spell')
_wsrc = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_WatchEffect.psc'), encoding='utf-8').read()
if 'Story.Chains().PlayerHit(target, akSource, abPowerAttack)' not in _wsrc \
   or 'KillReact(victim, source)' not in _body(_gcsrc, 'CountKill(Actor victim, Form source)') \
   or 'UpdateReactions()' not in _body(_gcsrc, 'Grant(int i, int part)') \
   or 'UpdateReactions()' not in _body(_gcsrc, 'ClearAll()') or 'UpdateReactions()' not in _body(_gcsrc, 'GrantAll()'):
    fail('WAY_GoodChains: hits come from the watcher, kills from CountKill, and reactions follow every grant and reset')
_nat = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_Native.psc'), encoding='utf-8').read()
_cp = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
if 'Actor[] Function GetHostilesNear(ObjectReference center, float radius) global native' not in _nat \
   or '"GetHostilesNear"sv' not in _cp:
    fail('WAY_Native.GetHostilesNear: declared and registered in the DLL')
# ---- 0.14.0: auras and reactions (Stage 4 step 3b build 2a) --------------------------------------
_used = {e[0] for v in bonuses.CHAIN_PERKS.values() for e in v[2]}
_used |= {e[0] for v in bonuses.CONQUERED.values() for e in v[1]}   # 0.26.0: Conquered spiders' stomping
for _k, (_cloak, _applied, _effs) in bonuses.AURAS.items():
    _cr, _sr = by_edid.get(_cloak), by_edid.get(_applied)
    if not _cr or not _sr or _st.unpack_from('<I', _cr.get('DATA'), 0x40)[0] != 35 \
       or _st.unpack_from('<I', _cr.get('DATA'), 8)[0] & 0xFFFFFF != _sr.formid & 0xFFFFFF:
        fail('aura %s: its cloak must apply %s' % (_k, _applied))
    if _k not in _used:
        fail('aura %s is in no perk' % _k)
for _e, (_a, _av, _fl, _conds, _scr) in bonuses.AURA_EFFECTS.items():
    _r = by_edid.get(_e)
    _funcs = [_st.unpack_from('<H', c, 8)[0] for c in (_r.all('CTDA') if _r else [])]
    if not _r or 719 not in _funcs:
        fail('aura effect %s: missing, or reaches people who are not hostile to the player' % _e)
    if _scr == 'turn' and b'WAY_AuraTurnEffect' not in (_r.get('VMAD') or b''):
        fail('aura effect %s: WAY_AuraTurnEffect missing' % _e)
au = props_of(by_edid['WAY_CreatorQuest'], 'WAY_ChainAuras') or {}
for _e, (_prop, _n, _d, _effs) in bonuses.AURA_SPELLS.items():
    if _e not in by_edid or _prop and not _same(au.get(_prop), _e):
        fail('%s: missing or not WAY_ChainAuras.%s' % (_e, _prop))
for _k, _v in bonuses.AURA_NUM.items():
    if au.get('Aura' + _k) != _v:
        fail('WAY_ChainAuras.Aura%s is %r, the design says %r' % (_k, au.get('Aura' + _k), _v))
if not _same(au.get('LockpickingGlobal'), 'WAY_LockpickingGlobal'):
    fail('WAY_ChainAuras.LockpickingGlobal')
# 0.14.1: Rage against the dead's all-around damage reduction checks WAY_UndeadNearGlobal
if not _same(au.get('UndeadNearGlobal'), 'WAY_UndeadNearGlobal'):
    fail('WAY_ChainAuras.UndeadNearGlobal')
for _p in ('b', 'bm'):
    _rp = by_edid.get('WAY_Perk_' + bonuses.chain_key('good_rage_against_the_dead', _p))
    _g = by_edid['WAY_UndeadNearGlobal'].formid if 'WAY_UndeadNearGlobal' in by_edid else -1
    if not _rp or sum(1 for c in _rp.all('CTDA') if _st.unpack_from('<H', c, 8)[0] == 74
                      and _st.unpack_from('<I', c, 12)[0] & 0xFFFFFF == _g & 0xFFFFFF) < 2:
        fail('Rage against the dead %s: weapon and spell damage reduction must both check WAY_UndeadNearGlobal' % _p)
_lp = by_edid.get('WAY_Perk_' + bonuses.chain_key('good_the_useful_lockpick', 'a'))
if not _lp or not any(_st.unpack_from('<H', c, 8)[0] == 74 for c in _lp.all('CTDA')):
    fail('The useful lockpick A: its detection entry must check WAY_LockpickingGlobal')
if 'Auras().Refresh()' not in _body(_gcsrc, 'UpdateReactions()') \
   or 'Story.Chains().AllyHit(target, akAggressor as Actor)' not in _wsrc \
   or 'PrankHit(target, source)' not in _body(_gcsrc, 'PlayerHit(Actor target, Form source, bool power)'):
    fail('wiring: UpdateReactions -> WAY_ChainAuras.Refresh, the watcher -> AllyHit, PlayerHit -> PrankHit')
# ---- 0.15.0: your summons, potions and poisons, harvests (Stage 4 step 3b build 2b) ---------------
_pasrc = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_PlayerAlias.psc'), encoding='utf-8').read()
_sb = list(bonuses.SUMMON_BOOST)
for _pn, _i in (('SummonBoostHealthPct', 0), ('SummonBoostStaminaPct', 1)):
    if alias_props.get(_pn) != [bonuses.SUMMON_BOOST_PCT.get(k, (0, 0))[_i] for k in _sb]:
        fail('WAY_PlayerAlias.%s does not match bonuses.SUMMON_BOOST_PCT' % _pn)
for _k in bonuses.SUMMON_BOOST_PCT:
    if _k not in bonuses.SUMMON_BOOST:
        fail('SUMMON_BOOST_PCT: %s is not a summon boost' % _k)
if 'BoostStats(a, k)' not in _body(_pasrc, 'BoostSummon(Actor a)'):
    fail('WAY_PlayerAlias.BoostSummon must add the boosted summon\'s Health / Stamina (BoostStats)')
if not _same(au.get('UndeadAlliesGlobal'), 'WAY_UndeadAlliesGlobal') or not _same(au.get('SummonSkeleton'), 'WAY_SummonSkeleton'):
    fail('WAY_ChainAuras.UndeadAlliesGlobal / SummonSkeleton')
_kb = by_edid.get(bonuses.ability_edid(bonuses.chain_key('good_kinship_with_the_dead', 'b')))
_g = by_edid['WAY_UndeadAlliesGlobal'].formid if 'WAY_UndeadAlliesGlobal' in by_edid else -1
if not _kb or sum(1 for c in _kb.all('CTDA') if _st.unpack_from('<H', c, 8)[0] == 74
                  and _st.unpack_from('<I', c, 12)[0] & 0xFFFFFF == _g & 0xFFFFFF) != bonuses.KINSHIP_COUNTED:
    fail('Kinship with the dead B: one Magicka regeneration effect per undead ally, each checking WAY_UndeadAlliesGlobal')
_hm = {}
for (_o, _pt), _v in bonuses.CHAIN_PERKS.items():
    if _o == 'good_the_ingredient_hunter':
        for _w, _val, _who in _v[4]:
            if _w == 'harvest_more':
                _hm[_who] = _hm.get(_who, 0) + _val
if _hm != {'3': bv('good_the_ingredient_hunter.bm_triple_chance'), '4': bv('good_the_ingredient_hunter.bm_quad_chance'),
           '5': bv('good_the_ingredient_hunter.bm_quint_chance')}:
    fail('The ingredient hunter with its Mastery should give 50%% triple, 30%% x4, 10%% x5 in all (%r)' % _hm)
for _sig, _reg in (('Function SetHarvestMore(int times, float percent) global native', '"SetHarvestMore"sv'),
                   ('Actor[] Function GetAlliesNear(ObjectReference center, float radius) global native', '"GetAlliesNear"sv'),
                   ('Function CastPotion(Potion akPotion, Actor source, Actor target, float effectiveness) global native',
                    '"CastPotion"sv'),
                   ('Potion Function GetPlayerPoisonOn(Actor target, float maxAge) global native', '"GetPlayerPoisonOn"sv')):
    if _sig not in _nat or _reg not in _cp:
        fail('WAY_Native: %s must be declared and registered in the DLL' % _reg)
if 'WAY_Native.SetHarvestMore(5, harvestMore5)' not in _body(_pasrc, 'SendCastSpeed()') \
   or 'harvestMore3 = 0.0' not in _body(_pasrc, 'ClearBonuses()'):
    fail('WAY_PlayerAlias: harvest_more must be sent to the DLL on load and cleared on Reset')
if 'Auras().PoisonHit(target, source, argBM)' not in _body(_gcsrc, 'PlayerHit(Actor target, Form source, bool power)') \
   or 'Auras().PoisonKill(victim, argBM)' not in _body(_gcsrc, 'KillReact(Actor victim, Form source)'):
    fail('wiring: PlayerHit -> PoisonHit, KillReact -> PoisonKill')
if 'WAY_Native.GetPlayerPoisonOn(target' not in _body(_ausrc, 'PoisonHit(Actor target, Form source, bool plague)')    or 'armed[hand]' not in _body(_ausrc, 'PoisonHit(Actor target, Form source, bool plague)'):
    fail('WAY_ChainAuras.PoisonHit: a poisoned weapon hit is seen by the used-up poison or its effect on the target (0.15.2)')
# ---- 0.15.1: the chain perks' reactions only ever touch enemies (they were turning bystanders hostile)
_ph = _body(_gcsrc, 'PlayerHit(Actor target, Form source, bool power)')
_g1 = _ph.find('If alive && !target.IsHostileToActor(PlayerRef)')
if _g1 < 0 or any(0 <= _ph.find(x) < _g1 for x in ('.Cast(', 'PushActorAway', 'Whittle(', 'ShockHit(', 'PoisonHit(')):
    fail('WAY_GoodChains.PlayerHit: every reaction must come after the "target is hostile to the player" check')
if '!attacker.IsHostileToActor(PlayerRef)' not in _body(_ausrc, 'Thorns(Actor attacker)'):
    fail('WAY_ChainAuras.Thorns: only attackers hostile to the player')
_ho = _body(_gcsrc, 'IsOwnSpell(Form f)')
if 'ChainCourage' not in _ho or 'ChainDread' not in _ho:
    fail('WAY_GoodChains.IsOwnSpell: Courage and Dread must not set off more reactions')
# ---- 0.15.2: what our cloaks put on everyone around is never reported as a hit by the player
for _e in ['WAY_FxWatch', 'WAY_FxKyneCalm', 'WAY_FxFoxyCalm'] + list(bonuses.AURA_EFFECTS):
    _r = by_edid.get(_e)
    if not _r or not _st.unpack_from('<I', _r.get('DATA'), 0)[0] & 0x10:
        fail('%s: needs No Hit Event (other mods treat any hit from the player as an attack)' % _e)
for _r in by_edid.values():
    if _r.type == 'MGEF' and _st.unpack_from('<I', _r.get('DATA'), 0x40)[0] == 35:
        _sp = next((x for x in by_edid.values() if x.type == 'SPEL'
                    and x.formid & 0xFFFFFF == _st.unpack_from('<I', _r.get('DATA'), 8)[0] & 0xFFFFFF), None)
        for _ef in (_sp.all('EFID') if _sp else []):
            _m = next((x for x in by_edid.values() if x.type == 'MGEF'
                       and x.formid & 0xFFFFFF == _st.unpack_from('<I', _ef, 0)[0] & 0xFFFFFF), None)
            if _m and not _st.unpack_from('<I', _m.get('DATA'), 0)[0] & 0x10:
                fail('cloak %s applies %s without No Hit Event' % (_r.edid, _m.edid))
for _need in ('Pages[1] = GOOD_PAGE', 'Pages[4] = CHAIN_TEST_PAGE', 'chains.Choose(i, 1)', 'chains.Choose(i, 2)',
              'chains.SetChoicePopup(', 'chains.TestJump(', 'chains.TestAddToCount('):
    if _need not in _mcm:
        fail('WAY_MCM (0.11.0): missing %s' % _need)

# 0.9.1: the Testing page logs each added injury with the player's stats to WhoAreYou.log
_native = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_Native.psc'), encoding='utf-8').read()
_cpp = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
if 'Function Log(string line) global native' not in _native or '"Log"sv' not in _cpp    or 'WAY_Native.Log(' not in _body(alias_src, 'TestAddInjury(int i)'):
    fail('WAY_Native.Log: declared, registered in the DLL, and used by TestAddInjury')
# 0.9.1: descriptions match what is built (build_options.DESC_UPDATES), and every fear says how it is overcome
import ast
_bo = ast.parse(open(os.path.join(ROOT, 'Tools', 'build_options.py'), encoding='utf-8').read())
_desc = next(ast.literal_eval(n.value) for n in _bo.body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'DESC_UPDATES')
for oid, pairs in _desc.items():
    o = find(everything, oid)
    for old, new in pairs:   # (the numbers in it come from the balance file: any number matches)
        if not o or not re.search(re.sub(r'\d+(?:\\\.\d+)?', lambda m: r'[\d.]+', re.escape(new)), o['desc']):
            fail('%s: description update %r not in options.json' % (oid, new[:40]))
for key, fid, name, ov, cq, fight in bonuses.FEARS:
    o = find(everything, fid)
    if not o or ('%d in all to conquer it.' % cq) not in o['desc']:
        fail('%s: the description must say how it is overcome and conquered' % fid)

# soul trap block (0.7.1, Docs/Soul_Trap_Block_Plan.md): the DLL hook + GIST-style swap-back
main_cpp = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
for need in ('PAPYRUS_TRAPSOUL{ 53948, 54772 }', 'ACTOR_TRAPSOUL{ 37863, 38818 }', 'JUMP_OFFSET = 0x6',
             'write_branch<5>(site, TrapSoul::thunk)', '"SetSoulTrapBlocked"sv', 'g_blockSoulTrap.store(false'):
    if need not in main_cpp:
        fail('WhoAreYou.dll soul-trap block: missing %r' % need)
for fn in ('Setup()', 'Overcome(int i)', 'ClearBonuses()'):
    body = alias_src.split('Function ' + fn)[1].split('EndFunction')[0]
    if 'SendFearsToPlugin()' not in body:
        fail('WAY_PlayerAlias.%s must send the fears to the plugin' % fn)
if 'RegisterForModEvent("WAY_SoulTrapBlocked"' not in alias_src or 'SoulGemFilled' in alias_src:
    fail('WAY_PlayerAlias: register WAY_SoulTrapBlocked; the 0.7.0 filled-gem list is gone')
_dll = os.path.join(ROOT, 'Plugin', 'build', 'Release', 'WhoAreYou.dll')
if os.path.exists(_dll) and os.path.getmtime(_dll) < os.path.getmtime(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp')):
    fail('WhoAreYou.dll is older than Plugin/src/main.cpp: run Plugin/Build-Plugin.ps1')
if len(ap.get('MatchForms', [])) != len(ap.get('MatchFears', [])) or len(ap.get('MatchForms', [])) != len(ap.get('MatchWeights', [])):
    fail('fear match arrays differ in length')
if [w for f_, w in zip(ap.get('MatchForms', []), ap.get('MatchWeights', [])) if sk_edid.get(f_) == 'NecromancerFaction'] != [2]:
    fail('necromancers should count twice')
watch_src = open(os.path.join(psc_dir, 'WAY_WatchEffect.psc'), encoding='utf-8').read()
if watch_src.count('Story.NoteFoe(target)') != 2 or 'Event OnCombatStateChanged' not in watch_src:
    fail('WAY_WatchEffect must tell the alias about foes (on start and when combat starts)')
for need in ('CountFearKill(victim)', 'If soulTrapOn && !Afraid("undead")', 'FearItemCheck(akBaseItem',
             'Afraid("daedra") && SummonsDaedra(sp)', 'Function Overcome(int i)', 'PlayerRef.RemoveSpell(FearAbilities[i])'):
    if need not in alias_src:
        fail('WAY_PlayerAlias: missing %r' % need)
setup = alias_src.split('Function Setup()')[1].split('EndFunction')[0]
if 'UpdateUnderground()' not in setup or 'CheckCaves()' not in setup or 'GetFormFromFile(DlcId[d]' not in setup:
    fail('WAY_PlayerAlias.Setup: must look up the DLC forms and check underground / caves on load')
filt = alias_src.split('Function UpdateItemFilter()')[1].split('EndFunction')[0]
for k in ('bears', 'undead'):
    if 'Afraid("%s")' % k not in filt:
        fail('UpdateItemFilter: the %s fear needs all item events' % k)
# bandit loot (0.7.2): cut before you see it - bodies at death (Papyrus), camp containers on opening (DLL)
if 'Story.BanditBodyDied(target)' not in watch_src:
    fail('WAY_WatchEffect.OnDying must call Story.BanditBodyDied')
if 'LootKind(item) && !UI.IsMenuOpen' in alias_src or 'You leave part of it behind' in alias_src:
    fail('WAY_PlayerAlias: the 0.7.0 cut-on-pickup should be gone')
for need in ('AddEventSink<RE::TESActivateEvent>(&g_activateSink)', 'base->GetFormType() != RE::FormType::Container',
             'loc->HasKeyword(g_campKeyword)', 'g_cutContainers.insert(ref->GetFormID()).second', 'SetUniqueID(SAVE_ID)',
             '"SetBanditLootCut"sv', 'g_lootCut.store(0.0f'):
    if need not in main_cpp:
        fail('WhoAreYou.dll bandit-camp cut: missing %r' % need)
send = alias_src.split('Function SendFearsToPlugin()')[1].split('EndFunction')[0]
if 'SetBanditLootCut(cut, BanditCamp, GemKeyword)' not in send or 'SetSoulTrapBlocked(Afraid("undead"))' not in send:
    fail('SendFearsToPlugin must send both the soul-trap block and the bandit loot cut')
# testing tools (0.7.2): one spawn per fear, real Skyrim.esm NPCs (the cave fear goes to a cell instead)
spawn = ap.get('TestSpawns', [])
if len(spawn) != len(F) or len(ap.get('TestLabels', [])) != len(F) or len(ap.get('TestSpawnCounts', [])) != len(F):
    fail('testing tools: TestSpawns/TestLabels/TestSpawnCounts need one slot per fear')
for (key, *_), fid, n, lab in zip(F, spawn, ap.get('TestSpawnCounts', []), ap.get('TestLabels', [])):
    if key == 'caves':
        if fid or ap.get('TestCell') != [bonuses.TEST_CAVE_CELL]:
            fail('testing tools: the cave fear goes to %s' % bonuses.TEST_CAVE_CELL)
    elif sk_type.get(fid) != 'NPC_' or n < 1:
        fail('testing tools: %s spawns %s x%d, not a Skyrim.esm NPC' % (key, hex(fid), n))
    if not lab.endswith(' '):
        fail('testing tools: label %r must end in a space' % lab)
# ... only with the "Testing tools" install option (0.7.3): it installs the file the MCM looks for
mcm_src = open(os.path.join(psc_dir, 'WAY_MCM.psc'), encoding='utf-8').read()
module = open(os.path.join(ROOT, 'Outputs', 'Who Are You FOMOD', 'fomod', 'ModuleConfig.xml'), encoding='utf-8').read()
pack = open(os.path.join(ROOT, 'Tools', 'package.py'), encoding='utf-8').read()
if '"Data/SKSE/Plugins/WhoAreYou/testing.json"' not in mcm_src or 'JContainers.fileExistsAtPath(TESTING_PATH)' not in mcm_src \
   or '<folder source="TestingTools" destination="" />' not in module \
   or "TESTING = 'TestingTools/SKSE/Plugins/WhoAreYou/testing.json'" not in pack:
    fail('testing tools: the FOMOD option, the packaged testing.json and the MCM check must match')
# 0.8.1: the tools have their own MCM page, shown only with the option; any fear can be added there
if 'Pages[2] = TESTING_PAGE' not in mcm_src or 'If a_page == TESTING_PAGE' not in mcm_src    or 'AddTestingPage()' not in mcm_src.split('Event OnPageReset')[1].split('EndEvent')[0]:
    fail('WAY_MCM: the Testing page (added in OnConfigOpen when testing.json exists)')
if 'Creator.Story().TestAddAllFears()' not in mcm_src or 'Creator.Story().TestAddFear(' not in mcm_src:
    fail('WAY_MCM: the "Add all fears" and per-fear add buttons')
_taf = alias_src.split('Function TestAddFear(int i)')[1].split('EndFunction')[0] if 'Function TestAddFear(int i)' in alias_src else ''
for need in ('AddBonus("fear"', 'AddSpell(FearAbilities[i]', 'AddSpell(WatcherAbility', 'testWatcher = true'):
    if need not in _taf:
        fail('WAY_PlayerAlias.TestAddFear: missing %r' % need)
_clr = alias_src.split('Function ClearBonuses()')[1].split('EndFunction')[0]
if 'RemoveSpell(FearAbilities[i])' not in _clr or 'RemoveSpell(WatcherAbility)' not in _clr:
    fail('WAY_PlayerAlias.ClearBonuses must remove test-added fears and the test watcher')
if ap.get('WatcherAbility') != by_edid['WAY_AbWatcher'].formid or    [t[:-1] for t in ap.get('FearTitles', [])] != [bonuses.B[f[1]][0] for f in F] or    any(not t.endswith(' ') for t in ap.get('FearTitles', [])):
    fail('WAY_PlayerAlias FearTitles / WatcherAbility wrong')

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

# ---- 0.16.0: swing, shoot and cast speed (Stage 4 step 3b build 3) ----------------------------------
_add = _body(alias_src, 'AddBonus(string what, float value, string who, int races)')
for _w in sorted(bonuses.SPEED_WHATS):
    if '"%s"' % _w not in _add:
        fail('WAY_PlayerAlias.AddBonus does not handle %s' % _w)
_ss = _body(alias_src, 'SendSpeed()')
for _n in ('SetAttackSpeedOn(!attackHookOff)', 'SetAttackSpeed(AttackKindName(i)', 'SetUndeadAttackSlow(0',
           'SetUndeadAttackSlow(1', 'SetKeywordCastSpeed(CastKeywords[i]', 'SetWeaponHandCastSpeed('):
    if _n not in _ss:
        fail('WAY_PlayerAlias.SendSpeed: missing %s' % _n)
if 'SendSpeed()' not in _body(alias_src, 'SendCastSpeed()'):
    fail('WAY_PlayerAlias.SendCastSpeed must send the speed bonuses (every load)')
_kinds = re.findall(r'return "(\w+)"', _body(alias_src, 'AttackKindName(int i)'))
if sorted(_kinds) != sorted(['all'] + [k for k in bonuses.ATTACK_KINDS if k]) \
   or not all('"%s"' % k in cpp_src for k in _kinds):
    fail('attack kinds: WAY_PlayerAlias, bonuses.ATTACK_KINDS and the DLL must name the same ones: %r' % _kinds)
_cb = _body(alias_src, 'ClearBonuses()')
for _n in ('attackPct[i] = 0.0', 'keywordCast[i] = 0.0', 'dualKeywordCast[i] = 0.0', 'slowPct[i] = 0.0',
           'weaponHandCast = 0.0'):
    if _n not in _cb:
        fail('WAY_PlayerAlias.ClearBonuses: missing %s' % _n)
def _own_or_sk(e):
    return by_edid[e].formid if e.startswith('WAY_') else sk_id_all[e]
if ap.get('CastKeywords') != [_own_or_sk(k) for k in bonuses.CAST_KEYWORDS] or ap.get('CastKeywordNames') != bonuses.CAST_KEYWORDS \
   or len(bonuses.CAST_KEYWORDS) > 8 or 'CastKeyword' in ap or 'CastKeywordName' in ap:
    fail('WAY_PlayerAlias.CastKeywords / CastKeywordNames must list bonuses.CAST_KEYWORDS (8 at most: the DLL\'s slots)')
for _pn, _e in (('TestWeakUndead', bonuses.TEST_WEAK_UNDEAD), ('TestWeakVampire', bonuses.TEST_WEAK_VAMPIRE)):
    if ap.get(_pn) != sk_id_all.get(_e) or sk_type.get(ap.get(_pn)) != 'NPC_':
        fail('WAY_PlayerAlias.%s must be the Skyrim.esm NPC %s' % (_pn, _e))
for _n in ('speedHookId = AddTextOption(', 'GetAttackSpeedInfo()', 'spawnUndeadId = AddTextOption(',
           'spawnVampireId = AddTextOption(', 'story.TestSpawnWeak(which)', 'SetAttackHookOff('):
    if _n not in mcm_src:
        fail('WAY_MCM: the Testing: Good chains speed section is missing %s' % _n)
if 'AddSpeedTests(' not in _body(mcm_src, 'AddGoodPage(bool testing)'):
    fail('WAY_MCM: AddGoodPage(testing) must show the speed section')
if not _same(au.get('VampireNearGlobal'), 'WAY_VampireNearGlobal') or sk_edid.get(au.get('VampireKeyword')) != 'Vampire' \
   or sk_edid.get(au.get('VampireFaction')) != 'VampireFaction':
    fail('WAY_ChainAuras.VampireNearGlobal / VampireKeyword / VampireFaction')
_up = _ausrc.split('Event OnUpdate()')[1].split('EndEvent')[0]
if 'WAY_Native.SetFoeNear("undead", undeadNear)' not in _up or 'WAY_Native.SetFoeNear("vampire", vampireNear)' not in _up \
   or 'VampireNearGlobal.SetValue(' not in _up or 'WatchUndead()' not in _up:
    fail('WAY_ChainAuras: every second, tell the DLL and the globals whether a hostile undead / vampire is near')
for _n in ('rageA', 'rageAM', 'vampAM'):
    if _n not in bonuses.AURA_REACTS or 'chains.Reacts("%s")' % _n not in _body(_ausrc, 'Refresh()'):
        fail('WAY_ChainAuras: %s must start the tick' % _n)
# the conditioned movement: Rage Mastery, Vampire Mastery, Flame A (a fire spell in each hand)
for _key, _func, _p in ((('good_rage_against_the_dead', 'am'), 74, 'WAY_UndeadNearGlobal'),
                        (('good_a_vampire_friend', 'am'), 74, 'WAY_VampireNearGlobal'),
                        (('good_fire_and_flame', 'a'), 596, None)):
    _r = by_edid.get(bonuses.ability_edid(bonuses.chain_key(*_key)))
    _cs = [struct.unpack_from('<HxxII', cd, 8) for cd in (_r.all('CTDA') if _r else [])]
    if _func == 74 and not any(f == 74 and p1 == by_edid[_p].formid for f, p1, _ in _cs) \
       or _func == 596 and sorted({(p1, sk_edid.get(p2)) for f, p1, p2 in _cs if f == 596}) != [(0, 'MagicDamageFire'), (1, 'MagicDamageFire')]:
        fail('%s part %s: its faster movement must check %s' % (_key[0], _key[1], _p or 'a fire spell in each hand'))
for _n in ('_stricmp(ATTACK_KIND_NAMES[k].data(), a_kind.c_str())', 'g_attackOn.load('):
    if _n not in cpp_src:
        fail('WhoAreYou.dll: %s' % _n)

# ---- 0.17.0: the Good moments' summoning spells and once-a-day powers (Stage 4 step 4a) -----------
_sumfac = by_edid['WAY_SummonFaction'].formid
for _oid, (_pw, _kind, _name, _edid, _level, _cost, _look, _desc) in bonuses.GOOD_POWERS.items():
    _o = find(everything, _oid)
    _sp = by_edid.get(_edid)
    _fx = by_edid.get('WAY_Fx' + _edid[4:])
    if not _o or not _sp or not _fx or not any(e['type'] == 'spell' and not e.get('hidden')
                                               and int(e['form'].split('|')[2], 16) == _sp.formid & 0xFFFFFF for e in _o['effects']):
        fail('%s: %s is missing or not given by the option' % (_oid, _edid))
        continue
    _spit = struct.unpack('<IIIfIIffI', _sp.get('SPIT'))
    _d = _fx.get('DATA')
    _pr = props_of(_fx, 'WAY_PowerEffect')
    if not _pr or _pr.get('Power') != _pw or _pr.get('Story') is None:
        fail('%s: its effect must run WAY_PowerEffect with Power %d' % (_edid, _pw))
    if _spit[2] != SPELL_KIND[_kind] or _spit[0] != _cost or _fx.get('FULL') != (_name + '\0').encode()        or struct.unpack_from('<I', _d, 0)[0] & 0x8000 or struct.unpack_from('<I', _d, 0x40)[0] != 1:
        fail('%s: type %s, cost %d, a visible script effect named %s' % (_edid, _kind, _cost, _name))
    if _kind == 'spell':
        _lvl, _perk = bonuses.SCHOOL_LEVEL[_level]
        if (struct.unpack_from('<i', _d, 0xC)[0], struct.unpack_from('<I', _d, 0x28)[0]) != (19, _lvl)            or sk_edid.get(_spit[8]) != _perk or not _spit[1] & 1:
            fail('%s: a %s Conjuration spell (skill 19, level %d, perk %s, manual cost)' % (_edid, _level, _lvl, _perk))
    if ('power == %d' % _pw) not in _body(alias_src, 'UsePower(int power)'):
        fail('WAY_PlayerAlias.UsePower: no branch for power %d (%s)' % (_pw, _name))
_up = _body(alias_src, 'UsePower(int power)')
for _pw in (3, 6, 7):
    _branch = _up.split('power == %d' % _pw)[1].split('ElseIf power ==')[0]
    if 'If DailyReady(power)' not in _branch:
        fail('UsePower %d: once a day (DailyReady)' % _pw)
for _edid, (_tpl, _name, _secs, _ghost) in bonuses.GOOD_SUMMONS.items():
    _r = by_edid.get(_edid)
    _ps = props_of(_r, 'WAY_SummonedActor') if _r else None
    if not _r or not _ps or abs(_ps.get('Lifetime', 0) - _secs) > 0.01 or bool(_ps.get('GhostShader')) != _ghost:
        fail('%s: WAY_SummonedActor with %d seconds%s' % (_edid, _secs, ' and the ghost look' if _ghost else ''))
        continue
    if not any(struct.unpack_from('<I', d, 0)[0] == _sumfac for s2, d in _r.subs if s2 == 'SNAM'):
        fail('%s: must be in WAY_SummonFaction (allied to you)' % _edid)
    _splo = [struct.unpack('<I', d)[0] for s2, d in _r.subs if s2 == 'SPLO']
    _spct = _r.get('SPCT')
    if _edid in bonuses.SUMMON_ABILITY:
        _ab = by_edid.get(bonuses.ability_edid(bonuses.summon_key(bonuses.SUMMON_ABILITY[_edid])))
        if not _ab or _ab.formid not in _splo or not _spct or struct.unpack('<I', _spct)[0] != len(_splo)            or struct.unpack_from('<H', _r.get('ACBS'), 18)[0] & 0x8:
            fail('%s: its ability must be in its own spell list (SPCT counts it, spell-list template flag off)' % _edid)
_fo = by_edid.get('WAY_Perk_' + bonuses.summon_key('summon_friend_onach'))
_fo_ok = False
if _fo:
    _subs = _fo.subs
    _fo_ok = sum(1 for i, (s2, d) in enumerate(_subs) if s2 == 'EPFT' and d == bytes([2])
                 and _subs[i + 1][0] == 'EPFD' and struct.unpack('<ff', _subs[i + 1][1]) == (76.0, 1.0)) == 2
if not _fo_ok:
    fail('Friend-onach: two perk entries (attacks, spells) adding Variable09 (76) x 1')
if 'friendOnachRef.SetActorValue("Variable09"' not in _body(alias_src, 'SummonFriendOnach()')    or 'PlayerRef.DamageActorValue("Stamina", FriendOnachStamina' not in _body(alias_src, 'SummonFriendOnach()'):
    fail('Friend-onach: costs Stamina, sets its Health and Variable09')
if ap.get('DefenderBandLevel') != [x for x, _ in bonuses.DEFENDER_BANDS] or len(ap.get('DefenderActor', [])) != len(bonuses.DEFENDERS)    or ap.get('GoodPowerName') != [v[2] + ' ' for v in bonuses.ALL_POWERS]    or [v[0] for v in bonuses.ALL_POWERS] != list(range(3, 3 + len(bonuses.ALL_POWERS)))    or ap.get('GoodPowerHours') != [bonuses.POWER_HOURS.get(v[0], 24) for v in bonuses.ALL_POWERS]:
    fail('WAY_PlayerAlias: the Mechanical Defenders bands and the power names / waits must match bonuses (powers 3, 4, 5...)')
if 'dailyId = AddTextOption(' not in mcm_src or 'SetTestNoDaily(' not in mcm_src or 'powerUsedAt = None' not in _body(alias_src, 'ClearBonuses()'):
    fail('the once-a-day limit: Testing switch, and Reset starts it fresh')

# ---- 0.17.1: Bone Ship gets the player's Conjuration perks ---------------------------------------
for _spe, _kws in bonuses.GOOD_POWER_KEYWORDS.items():
    _fx = by_edid.get('WAY_Fx' + _spe[4:])
    _kw = _fx.get('KWDA') if _fx else None
    _have = list(struct.unpack('<%dI' % (len(_kw) // 4), _kw)) if _kw else []
    if _have != [sk_id_all[k] for k in _kws] or not _fx.get('KSIZ') or struct.unpack('<I', _fx.get('KSIZ'))[0] != len(_kws):
        fail('%s: its effect must carry exactly the keywords %s (so perk conditions see it)' % (_spe, _kws))
if ap.get('BoneShipSpell') != by_edid['WAY_SpellBoneShip'].formid:
    fail('WAY_PlayerAlias.BoneShipSpell must be the Bone Ship spell')
_bs = _body(alias_src, 'BoneShip()')
for _need in ('WAY_Native.GetPerkSpellDuration(BoneShipSpell', '.SetLifetime(life)',
              'WAY_Native.ApplyPerkReanimateSpell(BoneShipSpell, s)', 'BoostSummon(s)'):
    if _need not in _bs:
        fail('WAY_PlayerAlias.BoneShip: missing %s' % _need)
if 'BoneShip()' not in _up.split('power == 3')[1].split('ElseIf power ==')[0]:
    fail('UsePower 3 must call BoneShip()')
if 'BoostSummon(a)' not in _body(alias_src, 'NoteSummon(Actor a)'):
    fail('NoteSummon must boost through BoostSummon, the same as Bone Ship')
_sa = open(os.path.join(psc_dir, 'WAY_SummonedActor.psc'), encoding='utf-8').read()
if 'Function SetLifetime(float seconds)' not in _sa or 'RegisterForSingleUpdate(seconds)' not in _sa:
    fail('WAY_SummonedActor.SetLifetime: sets Lifetime and re-registers')
for _fn, _ep in (('GetPerkSpellDuration', 'kModSpellDuration, player, a_spell, target'),
                 ('ApplyPerkReanimateSpell', 'kApplyReanimateSpell, player, a_spell')):
    if ('Function %s(' % _fn) not in native_src or ('"%s"sv, "WAY_Native"sv, %s)' % (_fn, _fn)) not in cpp_src or _ep not in cpp_src:
        fail('WAY_Native.%s: declared, registered, and asks the game\'s %s entry point' % (_fn, _ep.split(',')[0]))

# ---- 0.17.2: Summon Foxy and Friend-onach get the player's Conjuration perks too -------------------
for _pn, _spe in (('FoxySpell', 'WAY_SpellSummonFoxy'), ('FriendOnachSpell', 'WAY_SpellFriendOnach')):
    if ap.get(_pn) != by_edid[_spe].formid:
        fail('WAY_PlayerAlias.%s must be %s' % (_pn, _spe))
_ps = _body(alias_src, 'PerkSummon(Actor s, Spell sp)')
for _need in ('WAY_Native.GetPerkSpellDuration(sp, w.Lifetime)', 'w.SetLifetime(life)', 'BoostSummon(s)'):
    if _need not in _ps:
        fail('WAY_PlayerAlias.PerkSummon: missing %s' % _need)
if 'PerkSummon(foxyRef, FoxySpell)' not in _up.split('power == 4')[1].split('ElseIf power ==')[0]:
    fail('UsePower 4: Foxy must get the perks (PerkSummon)')
_fo_body = _body(alias_src, 'SummonFriendOnach()')
if 'PerkSummon(friendOnachRef, FriendOnachSpell)' not in _fo_body \
   or _fo_body.index('PerkSummon(') < _fo_body.index('friendOnachRef.SetActorValue("Health"'):
    fail('SummonFriendOnach: PerkSummon after its Health is set (boosts add a % of it)')

# ---- 0.18.0: the chain perks' powers (Stage 4 step 4 build 4b) ------------------------------------
_up = _body(alias_src, 'UsePower(int power)')
for _rn, (_pw, _kind, _name, _edid, _level, _cost, _look, _desc) in bonuses.CHAIN_POWERS.items():
    _sp = by_edid.get(_edid)
    _fx = by_edid.get('WAY_Fx' + _edid[4:])
    _pr = props_of(_fx, 'WAY_PowerEffect') if _fx else None
    if not _sp or not _pr or _pr.get('Power') != _pw or struct.unpack('<IIIfIIffI', _sp.get('SPIT'))[2] != SPELL_KIND[_kind]:
        fail('%s: a %s power running WAY_PowerEffect with Power %d' % (_edid, _kind, _pw))
    if ('power == %d' % _pw) not in _up or (_kind != 'spell'   # 0.20.0: the gate is a spell, no daily limit
                                            and 'DailyReady(power)' not in _up.split('power == %d' % _pw)[1].split('ElseIf power ==')[0]):
        fail('UsePower %d (%s): a branch through DailyReady' % (_pw, _name))
    if _rn not in bonuses.CHAIN_REACTS:
        fail('%s: its part (%s) must be a reaction' % (_name, _rn))
_cr = _body(open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read(), 'Refresh()')
if 'SetChainPowers(chains.Reacts("ghostA"), chains.Reacts("snowBM"), chains.Reacts("tongueBM"))' not in _cr:
    fail('WAY_ChainAuras.Refresh: gives the chain powers and the dragon priest (SetChainPowers)')
if ap.get('ReturnToRestPower') != by_edid['WAY_PowerReturnToRest'].formid or ap.get('WinterPower') != by_edid['WAY_PowerCallOfWinter'].formid \
   or ap.get('BossRefType') != sk_id_all.get('Boss') or sk_type.get(ap.get('BossRefType')) != 'LCRT' or ap.get('DragonPriestRace') != sk_id_all.get('DragonPriestRace') \
   or ap.get('RestMeters') != bonuses.RETURN_TO_REST_METERS:
    fail('WAY_PlayerAlias: the chain powers, Boss, DragonPriestRace and RestMeters properties')
for _pn, _e in (('WinterAtronach', 'WAY_WinterAtronach'), ('WinterWraith', 'WAY_WinterWraith'), ('DragonPriestActor', 'WAY_SummonDragonPriest')):
    if ap.get(_pn) != by_edid[_e].formid:
        fail('WAY_PlayerAlias.%s must be %s' % (_pn, _e))
_rr = _body(alias_src, 'ReturnToRest()')
for _need in ('Matches(a, ActorTypeUndead)', '!a.IsEssential()', 'IsBoss(a)', 'sun.Cast(PlayerRef, a)', 'a.Kill(PlayerRef)'):
    if _need not in _rr:
        fail('ReturnToRest: missing %s' % _need)
if _body(alias_src, 'CallOfWinter()').count('BoostSummon(Summon(') != 2:
    fail('CallOfWinter: three atronachs and six wraiths, each boosted')
if 'priestOn && !StillOut(dragonPriestRef)' not in alias_src or 'BoostSummon(dragonPriestRef)' not in alias_src \
   or '|| priestOn' not in _body(alias_src, 'UpdateShoutWatch()'):
    fail('the dragon priest: answers a shout while the part is on, one at a time, boosted')
_ca = open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read()
_ch = _body(_ca, 'CheckHeart()')
for _need in ('AuraHeartPct / 100.0', 'now - heartAt < 1.0', 'TestNoDaily()', 'ChainHeartSafe.Cast(PlayerRef, PlayerRef)',
              'ChainHeartBlast.Cast(PlayerRef, near[i])'):
    if _need not in _ch:
        fail('WAY_ChainAuras.CheckHeart: missing %s' % _need)
if _ca.count('CheckHeart()') < 4:   # the function, OnHit, the timer, the test
    fail('Second Heart: checked on every hit and every second')
_safe = by_edid.get('WAY_SpChainHeartSafe')
_safe_fx = [struct.unpack('<I', d)[0] for s2, d in _safe.subs if s2 == 'EFID'] if _safe else []
if not _safe or by_edid['WAY_FxChainHeartSafe'].formid not in _safe_fx \
   or not props_of(by_edid['WAY_FxChainHeartSafe'], 'WAY_SecondHeartEffect') is not None:
    fail('Second Heart: its Self spell carries the ghost effect (WAY_SecondHeartEffect)')
_she = open(os.path.join(psc_dir, 'WAY_SecondHeartEffect.psc'), encoding='utf-8').read()
if 'SetGhost(true)' not in _she or 'SetGhost(false)' not in _she:
    fail('WAY_SecondHeartEffect: ghost on start, solid again on finish')
for _e in ('WAY_FxChainSunlight', 'WAY_FxChainHeartBlast'):
    _d = by_edid[_e].get('DATA')
    if struct.unpack_from('<i', _d, 0x10)[0] != -1 or by_edid[_e].get('KWDA'):
        fail('%s: no keywords and no resistance (not a fire spell)' % _e)
if 'heartTestId = AddTextOption(' not in mcm_src or 'story.TestSecondHeart()' not in mcm_src:
    fail('the Testing page: the Second Heart test')
for _k in (('good_the_lonely_khajiit_ghost', 'a'), ('good_one_with_the_snow', 'bm'), ('good_reading_the_dragon_tongue', 'bm'),
           ('good_the_shooting_star', 'am')):
    if _k in bonuses.CHAIN_LATER:
        fail('%s %s: built in 0.18.0, must leave CHAIN_LATER' % _k)

# ---- 0.19.0: starting-bonus leftovers, Shocking Comeback, Down you go, the Banisher (build 4c) ----
_ca4 = open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read()
_ur = _body(_gcsrc, 'UpdateReactions()')
_rf = _body(_ca4, 'Refresh()')
for _w in bonuses.START_WHATS:
    if ('what == "%s"' % _w) not in alias_src:
        fail('AddBonus: the starting bonus %s must reach AddStartWhat' % _w)
    if ('StartOn("%s")' % _w) not in _ur + _rf:
        fail('%s: WAY_GoodChains.UpdateReactions or WAY_ChainAuras.Refresh must read it (StartOn)' % _w)
    if not any(_w == t[0] for v in bonuses.SCRIPTS.values() for t in v):
        fail('%s: no Good moment gives it (bonuses.SCRIPTS)' % _w)
for _w in ('shock_touch', 'down_you_go', 'fire_touch', 'banisher_blast'):
    if not any(_w == t[0] for o in bonuses.WATCHER_NEEDED for t in bonuses.SCRIPTS.get(o, [])) and _w not in bonuses.WATCHER_NEEDED:
        fail('%s: hits are heard through the watcher (WATCHER_NEEDED)' % _w)
if 'startWhats = None' not in _body(alias_src, 'ClearBonuses()') or 'startWhats.Find(what) >= 0' not in _body(alias_src, 'StartOn(string what)'):
    fail('WAY_PlayerAlias: Reset clears the build 4c starting bonuses; StartOn reads them')
for _f in ('shockTouch', 'fireTouch', 'downOn', 'banisherOn'):
    if _f not in _ur.split('hitOn =')[1].split('killOn =')[0]:
        fail('UpdateReactions: %s must turn the hit watch on' % _f)
if 'banisherOn' not in _ur.split('killOn =')[1].split('\n')[0]:
    fail('UpdateReactions: the Banisher needs the kill watch')
_own = _body(_gcsrc, 'IsOwnSpell(Form f)')
for _pn in ('GoodBurn', 'BanisherFire', 'BanisherFireDaedra', 'ChainStun15'):
    if ('f == %s' % _pn) not in _own:
        fail('IsOwnSpell: missing %s (its hits must not set off reactions)' % _pn)
_ph = _body(_gcsrc, 'PlayerHit(Actor target, Form source, bool power)')
for _need in ('banisherOn && IsBanish(source) && target.HasKeyword(ActorTypeDaedra)', 'Banisher(target)',
              'downOn && power && alive && Unarmed(source) && Jumping()', 'ChainStun15.Cast(PlayerRef, target)',
              'shockTouch && HasEffectKeyword(source, MagicDamageShock)', 'ShockTouch(target)',
              'fireTouch && HasEffectKeyword(source, MagicDamageFire)', 'GoodBurn.Cast(PlayerRef, target)'):
    if _need not in _ph:
        fail('PlayerHit: missing %s' % _need)
if 'Banisher(victim)' not in _body(_gcsrc, 'CountKill(Actor victim, Form source)'):
    fail('CountKill: a daedra the player kills sets off the Banisher')
_bn = _body(_gcsrc, 'Banisher(Actor center)')
for _need in ('HitBanisherEvery', 'PlaceAtMe(BanisherExplosion)', 'BanisherFireDaedra.Cast(PlayerRef, near[i])',
              'BanisherFire.Cast(PlayerRef, near[i])', 'HitBanisherFinish / 100.0', '!a.IsEssential()', 'a.Kill(PlayerRef)'):
    if _need not in _bn:
        fail('WAY_GoodChains.Banisher: missing %s' % _need)
_st = _body(_gcsrc, 'ShockTouch(Actor target)')
if 'HitShockTouchDrain' not in _st or 'Chance(HitShockTouchStun)' not in _st or 'PlayerRef.RestoreActorValue("Magicka"' not in _st:
    fail('ShockTouch: drains Magicka to the player and may paralyze')
if 'RegisterForAnimationEvent(PlayerRef, "JumpUp")' not in _ur or 'UnregisterForAnimationEvent(PlayerRef, "JumpUp")' not in _ur:
    fail('Down you go: the jump is heard only while the bonus is on')
if gc.get('BanishEffect') != [sk_id_all.get(e) for e in bonuses.BANISH_EFFECTS] or None in gc.get('BanishEffect', [None]) \
   or gc.get('BanisherExplosion') != sk_id_all.get(bonuses.BANISHER_EXPLOSION) or not gc.get('BanisherExplosion'):
    fail('WAY_GoodChains: BanishEffect / BanisherExplosion must be the vanilla banish effects and %s' % bonuses.BANISHER_EXPLOSION)
_fx = by_edid.get('WAY_FxGoodBurn')
if not _fx or not _fx.get('KWDA'):
    fail('WAY_FxGoodBurn: keeps fire\'s keywords (fire perks reach the burn)')
for _e in ('WAY_FxBanisherFire', 'WAY_FxComebackShock'):
    _d = by_edid[_e].get('DATA')
    if struct.unpack_from('<i', _d, 0x10)[0] != -1 or by_edid[_e].get('KWDA'):
        fail('%s: no keywords and no resistance' % _e)
if au.get('FoxyRaces') != [sk_id_all.get(r) for r in bonuses.FOXY_ANIMALS] or None in au.get('FoxyRaces', [None]) \
   or (au.get('HelperFaction') or 0) & 0xFFFFFF != by_edid['WAY_SummonFaction'].formid & 0xFFFFFF \
   or (au.get('ProvokedFaction') or 0) & 0xFFFFFF != by_edid['WAY_ProvokedFaction'].formid & 0xFFFFFF \
   or au.get('MagicRestoreHealth') != sk_id_all.get('MagicRestoreHealth'):
    fail('WAY_ChainAuras: FoxyRaces, HelperFaction, ProvokedFaction and MagicRestoreHealth properties')
_fj = _body(_ca4, 'FoxyJoin(Actor a, int k)')
_fr = _body(_ca4, 'FoxyRelease()')
for _need in ('AddToFaction(ProvokedFaction)', 'AddToFaction(HelperFaction)', 'SetPlayerTeammate(true', 'StartCombat('):
    if _need not in _fj:
        fail('FoxyJoin: missing %s' % _need)
for _need in ('RemoveFromFaction(ProvokedFaction)', 'RemoveFromFaction(HelperFaction)', 'SetPlayerTeammate(false', 'foxyOld[3 * k]'):
    if _need not in _fr:
        fail('FoxyRelease: missing %s (helpers go back to normal)' % _need)
if 'WAY_Native.GetActorsNear(' not in _body(_ca4, 'FoxyRoll()') or 'AuraFoxyHelp' not in _body(_ca4, 'FoxyRoll()'):
    fail('FoxyRoll: rolls AuraFoxyHelp % for each small animal nearby')
if 'Actor[] Function GetActorsNear(ObjectReference center, float radius) global native' not in _nat \
   or '"GetActorsNear"sv' not in _cp:
    fail('WAY_Native.GetActorsNear: declared and registered in the DLL')
_cb = _body(_ca4, 'CheckComeback()')
for _need in ('AuraComebackPct / 100.0', 'AuraComebackEvery', 'AuraComebackMeters * 70.0', 'ChainComeback.Cast(PlayerRef, near[i])'):
    if _need not in _cb:
        fail('CheckComeback: missing %s' % _need)
if _ca4.count('CheckComeback()') < 4:   # the function, OnHit, the timer, the test
    fail('Shocking Comeback: checked on every hit and every second')
if 'AuraPulseHeal' not in _body(_ca4, 'HealPulse()') or 'MagicRestoreHealth' not in _body(_ca4, 'IsHealing(Spell s)'):
    fail('HealPulse: heals allies while a healing spell is cast')
_hp = _body(_ca4, 'HealPulse()')
if 'HealShader.Play(allies[i]' not in _hp or 'WAY_Native.Log("Healing pulse:' not in _hp or 'tick %' in _hp \
   or 'IsHealing(akSpell as Spell)' not in _ca4.split('Event OnSpellCast(Form akSpell)')[-1].split('EndEvent')[0] \
   or au.get('HealShader') != sk_id_all.get(bonuses.PULSE_SHADER) or not au.get('HealShader'):
    fail('0.19.1 healing pulse: starts on the cast itself (OnSpellCast), glows, logs, and HealShader = %s' % bonuses.PULSE_SHADER)
if 'AuraFireStartHeal * burningNow' not in _ca4:
    fail('Fire and flame: heal for each burning enemy')
if ap.get('TestWeakDaedra') != sk_id_all.get(bonuses.TEST_WEAK_DAEDRA) or ap.get('TestFox') != sk_id_all.get(bonuses.TEST_FOX) \
   or not ap.get('TestWeakDaedra') or not ap.get('TestFox'):
    fail('WAY_PlayerAlias: TestWeakDaedra / TestFox properties')
for _id in ('comebackTestId = AddTextOption(', 'spawnDaedraId = AddTextOption(', 'spawnFoxId = AddTextOption(', 'story.TestComeback()'):
    if _id not in mcm_src:
        fail('the Testing page: missing %s' % _id)

# ---- 0.20.0: Minor Oblivion Gate (Stage 4 step 4 build 4d; 0.20.1: the gate runs itself) --------
_g = by_edid.get('WAY_SpellMinorOblivionGate')
_gsp = struct.unpack('<IIIfIIffI', _g.get('SPIT')) if _g else None
if not _gsp or _gsp[0] != 120 or _gsp[2] != SPELL_KIND['spell'] or _gsp[8] != sk_id_all.get('ConjurationExpert75'):
    fail('Minor Oblivion Gate: an Expert Conjuration spell costing 120 Magicka')
_gfx = by_edid.get('WAY_FxSpellMinorOblivionGate')
_gkw = struct.unpack('<%dI' % (len(_gfx.get('KWDA')) // 4), _gfx.get('KWDA')) if _gfx and _gfx.get('KWDA') else ()
if not _gfx or sk_id_all.get('MagicSummonFire') not in _gkw or struct.unpack_from('<i', _gfx.get('DATA'), 0xC)[0] != 19 \
   or struct.unpack_from('<I', _gfx.get('DATA'), 0x28)[0] != 75:
    fail('Minor Oblivion Gate: a Conjuration (skill 75) daedra summon effect, so Scamps B makes it cheaper and faster')
_ca5 = open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read()
_mg = open(os.path.join(psc_dir, 'WAY_MinorGate.psc'), encoding='utf-8').read()
if 'power == 10' not in _up or 'OpenGate()' not in _up.split('power == 10')[1].split('EndIf')[0]:
    fail('UsePower 10: opens the gate (WAY_ChainAuras.OpenGate)')
_rf5 = _body(_ca5, 'Refresh()')
if 'story.GivePower(GateSpell, scampsB)' not in _rf5 or 'CloseGate(0)' not in _rf5 or 'CloseGate(1)' not in _rf5:
    fail('WAY_ChainAuras.Refresh: gives the gate spell with Scamps B, closes the gates when the parts go')
_og = _body(_ca5, 'OpenGate()')
for _need in ('If scampsBM', 'CloseGate(k)', 'PlaceAtMe(GateActivator', 'GateHeight as float', 'GetPerkSpellDuration(GateSpell',
              'gate.Open(life as int)'):
    if _need not in _og:
        fail('OpenGate: missing %s' % _need)
if 'g.Close()' not in _body(_ca5, 'CloseGate(int k)'):
    fail('WAY_ChainAuras.CloseGate: closes the gate object')
# the gate runs on its own timer (0.20.1: the shared timer never sent a second daedra)
_ou = _mg.split('Event OnUpdate()')[1].split('EndEvent')[0] if 'Event OnUpdate()' in _mg else ''
for _need in ('left -= 1', 'Close()', 'left % GateEvery == 0', 'Spawn()', 'RegisterForSingleUpdate(1.0)'):
    if _need not in _ou:
        fail('WAY_MinorGate.OnUpdate: missing %s' % _need)
if 'RegisterForSingleUpdate(1.0)' not in _body(_mg, 'Open(int seconds)') or 'Spawn()' not in _body(_mg, 'Open(int seconds)'):
    fail('WAY_MinorGate.Open: the first daedra at once, then its own timer')
_sp5 = _body(_mg, 'Spawn()')
for _need in ('i < GateMax && i < daedra.Length', 'Kind()', 'w.SetLifetime(left as float)', 'Story.BoostSummon(s)',
              'daedra[free] = s', 'WAY_Native.Log('):
    if _need not in _sp5:
        fail('WAY_MinorGate.Spawn: missing %s' % _need)
_cl5 = _body(_mg, 'Close()')
if 'w.Banish()' not in _cl5 or 'UnregisterForUpdate()' not in _cl5 or 'Delete()' not in _cl5:
    fail('WAY_MinorGate.Close: sends the daedra back, stops, and removes the light')
if 'GateOpen()' in _ca5 or 'GateTick()' in _ca5:
    fail('WAY_ChainAuras: the gate no longer rides the shared timer')
_ga = by_edid.get('WAY_MinorGate')
_gp = props_of(_ga, 'WAY_MinorGate') if _ga else None
if not _ga or _ga.type != 'ACTI' or (_ga.get('MODL') or b'').split(b'\0')[0].decode() != bonuses.GATE_MODEL or _ga.get('FULL'):
    fail('WAY_MinorGate: an unnamed activator with %s' % bonuses.GATE_MODEL)
elif _gp is None or _gp.get('SummonFX') != sk_id_all.get('SummonTargetFXActivator') or _gp.get('PlayerRef') != 0x14:
    fail('WAY_MinorGate: SummonFX and PlayerRef properties')
else:
    for _pn, _list, _pre in (('GateDremora', bonuses.GATE_DREMORA, 'WAY_GateDremora'), ('GateAtronach', bonuses.GATE_ATRONACH, 'WAY_GateAtronach')):
        _want = [by_edid['%s%d' % (_pre, i + 1)].formid for i in range(len(_list))]
        _lv = _gp.get(_pn + 'Level') or []
        if _gp.get(_pn) != _want or len(_lv) != len(_list) or _lv != sorted(_lv) or 0 in _lv:
            fail('WAY_MinorGate.%s: the copies, by rising level' % _pn)
        for i in range(len(_list)):
            if props_of(by_edid['%s%d' % (_pre, i + 1)], 'WAY_SummonedActor') is None:
                fail('%s%d: an allied copy with WAY_SummonedActor' % (_pre, i + 1))
    for _k, _v in bonuses.GATE_SPAWN.items():
        if _gp.get('Gate' + _k) != _v:
            fail('WAY_MinorGate.Gate%s must be %s' % (_k, _v))
if bonuses.GATE_SPAWN['Max'] > 5:
    fail('GATE_SPAWN Max: the gate keeps room for 5')
if au.get('GateSpell') != (_g.formid if _g else None) or au.get('GateActivator') != (_ga.formid if _ga else None):
    fail('WAY_ChainAuras: GateSpell and GateActivator properties')
for _k, _v in bonuses.GATE.items():
    if au.get('Gate' + _k) != _v:
        fail('WAY_ChainAuras.Gate%s must be %s' % (_k, _v))
if ('good_scamps_for_chores', 'b') in bonuses.CHAIN_LATER or ('good_scamps_for_chores', 'bm') in bonuses.CHAIN_LATER:
    fail('Scamps for chores: B and B Mastery are whole now (0.23.0: the Breach of Oblivion power)')
for _id in ('gateTestId = AddTextOption(', 'story.TestGate()'):
    if _id not in mcm_src:
        fail('the Testing page: missing %s' % _id)

# ---- 0.21.0 / 0.22.0: Summon the Legion and Summon the Swarm (Stage 4 step 4 builds 4e-1, 4e-2) ----------
_u = lambda r, sig, off=0: struct.unpack_from('<I', r.get(sig), off)[0] if r is not None and r.get(sig) else None
for _pw, _var, _out, _call in ((11, 'legion', 'LegionOut()', 'SummonLegion()'), (13, 'swarm', 'SwarmOut()', 'SummonSwarm()')):
    _br = _up.split('power == %d' % _pw)[1].split('ElseIf power ==')[0].split('EndFunction')[0] if 'power == %d' % _pw in _up else ''
    if '%s.%s' % (_var, _out) not in _br or '%s.Dismiss(' % _var not in _br or '%s.%s' % (_var, _call) not in _br \
       or _br.index('%s.Dismiss(' % _var) > _br.index('DailyReady(power)'):
        fail('UsePower %d: using the power again sends the army back before (without) DailyReady, else %s' % (_pw, _call))
if 'ToggleRally()' not in (_up.split('power == 12')[1].split('ElseIf power ==')[0] if 'power == 12' in _up else ''):
    fail('UsePower 12: Rally the Legion toggles the rally point')
_rl = by_edid.get('WAY_PowerRallyTheLegion')
_rlfx = by_edid.get('WAY_FxPowerRallyTheLegion')
if not _rl or struct.unpack('<IIIfIIffI', _rl.get('SPIT'))[2] != SPELL_KIND['lesser'] \
   or (props_of(_rlfx, 'WAY_PowerEffect') or {}).get('Power') != 12:
    fail('Rally the Legion: a lesser power running UsePower(12)')
_sw = by_edid.get('WAY_PowerSummonTheSwarm')
if not _sw or struct.unpack('<IIIfIIffI', _sw.get('SPIT'))[2] != SPELL_KIND['lesser'] \
   or (props_of(by_edid.get('WAY_FxPowerSummonTheSwarm'), 'WAY_PowerEffect') or {}).get('Power') != 13:
    fail('Summon the Swarm: a lesser power running UsePower(13)')
_ca6 = open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read()
_rf6 = _body(_ca6, 'Refresh()')
for _m, _p, _w in (('kinAM', 'LegionPower', 0), ('kinBM', 'SwarmPower', 1)):
    if 'story.GivePower(%s, %s)' % (_p, _m) not in _rf6 or 'as WAY_Army).DismissArmy(%d,' % _w not in _rf6:
        fail('WAY_ChainAuras.Refresh: gives %s with its Kinship Mastery (%s), sends that army back without it' % (_p, _m))
if au.get('LegionPower') != by_edid['WAY_PowerSummonTheLegion'].formid or au.get('SwarmPower') != (_sw.formid if _sw else None):
    fail('WAY_ChainAuras.LegionPower / SwarmPower must be WAY_PowerSummonTheLegion / WAY_PowerSummonTheSwarm')
if ('good_kinship_with_the_dead', 'am') in bonuses.CHAIN_LATER or ('good_kinship_with_the_dead', 'bm') in bonuses.CHAIN_LATER:
    fail('Kinship with the dead: both Masteries are whole now (the Legion and the Swarm)')
_skel = sk_id_all.get('SkeletonRace')
_skmesh = json.load(open(os.path.join(ROOT, 'Tools', 'skeleton_meshes.json'))) if os.path.exists(os.path.join(ROOT, 'Tools', 'skeleton_meshes.json')) else {}
if not _skmesh:
    fail('Tools/skeleton_meshes.json missing: run Tools/skeleton_meshes.py')
# the army script: on the creator quest (it keeps running through doors), its numbers and soldiers
_am = props_of(by_edid['WAY_CreatorQuest'], 'WAY_Army') or {}
_ar = open(os.path.join(psc_dir, 'WAY_Army.psc'), encoding='utf-8').read()
if not _am:
    fail('WAY_CreatorQuest: WAY_Army script missing')
if _am.get('RallyPower') != (_rl.formid if _rl else None) or _am.get('PlayerRef') != 0x14 \
   or _am.get('SummonFX') != sk_id_all.get('SummonTargetFXActivator') or _am.get('ActorTypeDragon') != sk_id_all.get('ActorTypeDragon'):
    fail('WAY_Army: RallyPower, PlayerRef, SummonFX and ActorTypeDragon properties')
if 'KeepOffsetFromActor(PlayerRef' in _ar:
    fail('WAY_Army: no slots kept around the player any more (0.21.2: they walked into each other)')
_want_n = {'Legion': (17, {'Warrior': 8, 'Archer': 4, 'FireMage': 1, 'FrostMage': 1, 'Guardian': 2, 'Commander': 1}),
           'Swarm': (31, {'Warrior': 16, 'Archer': 8, 'FireMage': 2, 'FrostMage': 2, 'Guardian': 2, 'Commander': 1})}
for _army, _a in bonuses.ARMIES.items():
    _total, _per = _want_n[_army]
    if {k: v[0] for k, v in _a['units'].items()} != _per or any(len(_a['slots'][k]) != v[0] for k, v in _a['units'].items()):
        fail('%s: %s, each with a formation slot (the design)' % (_army, _per))
    _kinds, _waves, _squads = [], [], []
    for k in _a['units']:
        for _sl in _a['slots'][k]:
            _kinds.append(k); _waves.append(_sl[2] if len(_sl) > 2 else _a['wave'][k]); _squads.append(_sl[3] if len(_sl) > 3 else -1)
    _order = sorted(range(len(_kinds)), key=lambda i: _waves[i])
    if _am.get(_army + 'Unit') != [by_edid['WAY_' + _army + _kinds[i]].formid for i in _order] \
       or _am.get(_army + 'Wave') != sorted(_waves) or len(_am.get(_army + 'X') or []) != _total \
       or len(_am.get(_army + 'Y') or []) != _total or (_am.get(_army + 'Role') or []).count(4) != 1 \
       or (_am.get(_army + 'Role') or []).count(3) != 2:
        fail('WAY_Army: the %d %s soldiers in wave order, with roles and formation slots' % (_total, _army))
    if any(_waves.count(w) > 16 for w in set(_waves)) or _total > 32:
        fail('%s: at most 16 soldiers a wave (SpawnWave) and 32 in all (WAY_Army.unit)' % _army)
    if _army == 'Swarm':
        _sq = _am.get('SwarmSquad') or []
        _sizes = [_sq.count(s) for s in range(max(_sq) + 1)] if _sq else []
        if _sq != [_squads[i] for i in _order] or _sizes != [4] * 7 or any(_sq[i] != -1 for i, r in enumerate(_am.get('SwarmRole') or []) if r >= 3):
            fail('WAY_Army.SwarmSquad: 7 squads of 4 (warriors, archers, mages); the commander and guardians in none')
        if max(_waves.count(w) for w in set(_waves)) > 8:
            fail('Swarm: waves of at most 8 (the design: spacing them out spares the game)')
    if _am.get(_army + 'HealthPct') != _a['health'] or len(_a['health']) != 5 \
       or any(_am.get(_army + 'Skill' + _k) != _v for _k, _v in _a['skill'].items()):
        fail('WAY_Army: %sHealthPct (by role) and %sSkillPlus / %sSkillMin' % (_army, _army, _army))
    for _k, _v in _a['nums'].items():
        _got = _am.get(_army + _k)
        if _got is None or abs(_got - _v) > 1e-6:
            fail('WAY_Army.%s%s must be %s' % (_army, _k, _v))
    # the soldiers: skeletons in fitted armor, at your level, with their combat style, gear and spells
    for _k, (_n, _name, _style, _outfit, _items, _spells, _mag) in _a['units'].items():
        _ed = 'WAY_' + _army + _k
        _np = by_edid.get(_ed)
        if _np is None:
            fail('%s missing' % _ed)
            continue
        _acbs = _np.get('ACBS')
        _ok = (_u(_np, 'RNAM') == _skel and _np.get('FULL') == (_name + '\0').encode() and _u(_np, 'ZNAM') == sk_id_all.get(_style)
               and struct.unpack_from('<I', _acbs, 0)[0] & 0x80 and struct.unpack_from('<h', _acbs, 4)[0] == _mag
               and (props_of(_np, 'WAY_SummonedActor') or {}).get('Lifetime') == _a['lifetime'])
        _cnto = {struct.unpack_from('<I', d)[0]: struct.unpack_from('<i', d, 4)[0] for s, d in _np.subs if s == 'CNTO'}
        if not _ok or _cnto != {sk_id_all[i]: c for i, c in _items}:
            fail('%s: a skeleton at your level named %s, %s, Magicka +%d, carrying %s' % (_ed, _name, _style, _mag, _items))
        _splo = [struct.unpack('<I', d)[0] for s, d in _np.subs if s == 'SPLO']
        for _s in _spells:
            _want = by_edid['WAY_Ab%sAura' % _army].formid if _s == 'aura' else sk_id_all.get(_s)
            if _want not in _splo:
                fail('%s: knows %s' % (_ed, _s))
        # 0.21.2: aggressive, and its kind's own follow package (vanilla's wolf one with its own distance)
        _pk = mine.get(_u(_np, 'PKID'))
        _pf = [struct.unpack('<f', d)[0] for s, d in _pk.subs if s == 'CNAM' and len(d) == 4] if _pk is not None else []
        if _np.get('AIDT')[0] != _a['aggression'] or _pk is None or _pk.edid != 'WAY_%sFollow%s' % (_army, _k) \
           or _pf[:2] != [float(x) for x in _a['follow'][_k]]:
            fail('%s: aggressive, following you with WAY_%sFollow%s %s' % (_ed, _army, _k, _a['follow'][_k]))
        _of = mine.get(_u(_np, 'DOFT'))
        _inam = struct.unpack('<%dI' % (len(_of.get('INAM')) // 4), _of.get('INAM')) if _of is not None else ()
        if _of is None or _of.type != 'OTFT' or len(_inam) != len(_outfit):
            fail('%s: its own outfit of %d pieces' % (_ed, len(_outfit)))
            continue
        for _a2, _src in zip(_inam, _outfit):
            if _a2 == sk_id_all.get(_src):
                # 0.21.2: a vanilla piece already made for skeletons, worn as it is
                _vaa = [struct.unpack('<I', d)[0] for s, d in SK.by_edid(_src, 'ARMO').subs if s == 'MODL' and len(d) == 4]
                _vr = [x for x in SK.records if x.formid in _vaa]
                if not any(_skel in [struct.unpack('<I', x.get('RNAM'))[0]] + [struct.unpack('<I', d)[0] for s, d in x.subs if s == 'MODL' and len(d) == 4] for x in _vr):
                    fail('%s: worn as it is, so vanilla must have made it for skeletons' % _src)
                continue
            _ao = mine.get(_a2)
            _aas = [struct.unpack('<I', d)[0] for s, d in _ao.subs if s == 'MODL' and len(d) == 4] if _ao is not None else []
            _aa = mine.get(_aas[0]) if len(_aas) == 1 else None
            if _ao is None or _ao.edid != 'WAY_Sk_' + _src or not _ao.flags & 0x4 or _aa is None or _aa.type != 'ARMA' \
               or _u(_aa, 'RNAM') != _skel or any(s == 'MODL' and len(d) == 4 for s, d in _aa.subs) or _ao.get('FULL'):
                fail('WAY_Sk_%s: a non-playable copy whose one armature is made for SkeletonRace' % _src)
                continue
            _vm = [x for x in SK.records if x.type == 'ARMA' and x.edid == _aa.edid[len('WAY_SkAA_'):]]
            if not _vm or struct.unpack('<I', _vm[0].get('RNAM'))[0] != sk_id_all.get('DefaultRace'):
                fail('%s: copied from the human armature (vanilla lists beast races first for some helmets)' % _aa.edid)
            # 0.21.2: a mesh using the human left-foot bone is our copy with the skeleton rig's bone name
            _m2 = _aa.get('MOD2').split(b'\0')[0].decode()
            _orig = next((k for k, v in _skmesh.items() if v == _m2), None)
            _vpath = _vm[0].get('MOD2').split(b'\0')[0].decode() if _vm else None
            if _vpath in _skmesh and _orig != _vpath:
                fail('%s: should wear %s' % (_aa.edid, _skmesh[_vpath]))
            for _w in ([_m2[:-6] + '_0.nif', _m2[:-6] + '_1.nif'] if _orig and _m2.lower().endswith(('_0.nif', '_1.nif')) else [_m2] if _orig else []):
                _mf = os.path.join(ROOT, 'Meshes', *_w.split('\\'))
                _nb = open(_mf, 'rb').read() if os.path.exists(_mf) else b''
                if not _nb or b'NPC L Foot [Lft ]' in _nb:
                    fail('%s: the skeleton-fitted mesh is missing or still uses the human foot bone' % _w)
                elif any(not _fl & skeleton_meshes.HIDDEN for _at, _fl in skeleton_meshes.skin_shapes(_nb)):
                    fail('%s: a human skin shape is still drawn (0.22.1)' % _w)
            # 0.21.1: copies keep vanilla's form version (the game reads model data by it; 44 crashed)
            _sa = SK.by_edid(_src, 'ARMO')
            if struct.unpack_from('<H', _ao.raw_header, 20)[0] != struct.unpack_from('<H', _sa.raw_header, 20)[0] \
               or struct.unpack_from('<H', _aa.raw_header, 20)[0] != struct.unpack_from('<H', _vm[0].raw_header, 20)[0]:
                fail('WAY_Sk_%s: the armor and armature copies keep the vanilla form version' % _src)
# 0.22.0: every vanilla piece whose human mesh uses the human foot bone has its fixed copy listed
# 0.22.1: the foot bone (boots, cuirasses, robes) or bare human skin (cuirasses, robes, the steel and leather
# gauntlets): 9 for the Legion, 8 more for the Swarm, as Tools/skeleton_meshes.py found them in vanilla
if len(_skmesh) != 17:
    fail('Tools/skeleton_meshes.json: 17 fixed models expected, found %d (run Tools/skeleton_meshes.py)' % len(_skmesh))
for _v in ('Armor' + chr(92) + 'Steel' + chr(92) + 'Gauntlets_1.nif', 'Armor' + chr(92) + 'Studded' + chr(92) + 'Male' + chr(92) + 'gloves_1.nif',
           'Armor' + chr(92) + 'Orcish' + chr(92) + 'cuirassM_1.nif', 'Armor' + chr(92) + 'Steel' + chr(92) + 'CuirassLight_1.nif'):
    if _v not in _skmesh:
        fail('Tools/skeleton_meshes.json: %s (bare human skin) must have its skeleton copy' % _v)
_ou6 = _ar.split('Event OnUpdate()')[1].split('EndEvent')[0] if 'Event OnUpdate()' in _ar else ''
for _need in ('If !uBase', 'Load(army)', 'SpawnWave(wave)', 'RegisterForSingleUpdate(uWaveSeconds)', 'FormUp()',
              'Dismiss("its time is up")', 'Tick()', 'RegisterForSingleUpdate(uTickSeconds)'):
    if _need not in _ou6:
        fail('WAY_Army.OnUpdate: missing %s' % _need)
for _fn, _needs in (('Load(int which)', ('uBase = SwarmUnit', 'uSquad = SwarmSquad', 'uBase = LegionUnit', 'uHealthPct = LegionHealthPct', 'waves = uWave[i] + 1')),
                    ('Summon(int which)', ('Dismiss("the other army was called")', 'Load(which)', 'Story.GivePower(RallyPower, true)', 'hours / 24.0', 'RegisterForSingleUpdate(')),
                    ('SummonLegion()', ('Summon(0)',)), ('SummonSwarm()', ('Summon(1)',)),
                    ('SpawnWave(int w)', ('PlaceAtMe(SummonFX', 'Strengthen(s, uRole[i], 100)', 'Story.BoostSummon(s)', 'uWave[i] == w', 'Haste()')),
                    ('Tick()', ('Refresh()', '!Up(commanderAt)', 'Fall()', 'Rise()', 'Haste()', 'Release()', 'PickTarget()', 'Hunt(SwarmSeekMeters)', 'Hunt(uAlert)', 'Alert()', 'CatchUp()')),
                    ('Refresh()', ('st = WAY_Native.ArmyStatus(unit, uLeash * 70.0)', 'u.GetCombatTarget()', 'u.Is3DLoaded()')),
                    ('Up(int i)', ('st[i] % 4 == 1',)), ('Dead(int i)', ('st[i] % 4 == 2',)),
                    ('HasFoe(int i)', ('(st[i] / 8) % 2 == 1',)), ('InCombat(int i)', ('(st[i] / 4) % 2 == 1',)), ('Behind(int i)', ('st[i] >= 16',)),
                    ('FormUp()', ('KeepOffsetFromActor(cmd', 'ClearKeepOffsetFromActor()', 'uRole[i] == 3 && Up(i)')),
                    ('Strengthen(Actor s, int role, int share)', ('uHealthPct[role]', 'PlayerRef.GetBaseActorValue("Health")', 'share / 10000.0', 'uSkillPlus', 'uSkillMin', '"HeavyArmor"', '"Marksman"', '"Destruction"')),
                    ('Haste()', ('WAY_Native.SetArmyHaste(cmd, SwarmAuraMeters', 'WAY_Native.SetArmyHaste(None')),
                    ('Alert()', ('WAY_Native.PickFoe(uAlert * 70.0, 0,', 'StartCombat(foe)', 'uRole[i] == 3 && guards', '(changed || !HasFoe(i))')),
                    ('Release()', ('ClearKeepOffsetFromActor()', 'uRole[i] == 3 && Up(i)')),
                    ('PickTarget()', ('WAY_Native.PickFoe(meters * 70.0, mode, LegionGroupMeters * 70.0, BossRefType, DragonPriestRace, ActorTypeDragon)', 'StartCombat(best)', 'uRole[i] == 3 && guards', '(changed || !HasFoe(i))', 'LegionSeekMeters', 'LegionDefendMeters', 'LegionFallenMeters', 'mode = 1')),
                    ('Hunt(int meters)', ('WAY_Native.SwarmOrders(unit, uSquad, uRole, squadTarget, meters * 70.0, SwarmDefendMeters * 70.0, SwarmSquadNearMeters * 70.0, BossRefType, DragonPriestRace, ActorTypeDragon)', 'unit[i].StartCombat(orders[i])', 'squadTarget[s] = orders[n + s]')),
                    ('Rise()', ('Dead(i)', 'st[i] = 1', 'uRole[i] != 4', 'risen[i] = true', 'Utility.RandomInt(1, 100) <= SwarmRisePct', 'Strengthen(s, uRole[i], SwarmRiseHealthPct)', 'w.Banish()')),
                    ('Fall()', ('Story.GivePower(RallyPower, false)', 'Haste()', 'Debug.Notification(')),
                    ('CatchUp()', ('Behind(i)', 'MoveTo(PlayerRef')),
                    ('DismissArmy(int which, string why)', ('out && army == which', 'Dismiss(why)')),
                    ('Dismiss(string why)', ('UnregisterForUpdate()', 'Story.GivePower(RallyPower, false)', 'SetArmyHaste(None', 'w.BanishSoon()', 'Log('))):
    _b6 = _body(_ar, _fn)
    for _need in _needs:
        if _need not in _b6:
            fail('WAY_Army.%s: missing %s' % (_fn, _need))
_nat = open(os.path.join(psc_dir, 'WAY_Native.psc'), encoding='utf-8').read()
_cpp = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
if 'Function SetArmyHaste(Actor center, float meters, float percent) global native' not in _nat \
   or 'RegisterFunction("SetArmyHaste"sv' not in _cpp or 'HasteFactor(a_actor, player)' not in _cpp \
   or any('RegisterFunction("%s"sv' % _f not in _cpp or ' Function %s(' % _f not in _nat for _f in ('ArmyStatus', 'PickFoe', 'SwarmOrders')):
    fail('WhoAreYou.dll: SetArmyHaste (the Swarm commander\'s attack speed, in the attack-speed hook), ArmyStatus, PickFoe, SwarmOrders (0.22.1)')
if _am.get('BossRefType') != sk_id_all.get('Boss') or _am.get('DragonPriestRace') != sk_id_all.get('DragonPriestRace'):
    fail('WAY_Army: BossRefType and DragonPriestRace (the DLL\'s boss test, as WAY_PlayerAlias.IsBoss)')
for _gone in ('Function Pick(', 'Function GroupSize(', 'Function Weakest(', 'Function SquadAlive(', 'GetHostilesNear('):
    if _gone in _ar:
        fail('WAY_Army: %s is the DLL\'s now (0.22.1: Papyrus calls on actors made ticks take seconds)' % _gone)
_sp0 = _body(_ar, 'SpawnWave(int w)')
if 'Strengthen(s, uRole[i], 100)' not in _sp0 or 'PlaceAtMe(SummonFX' not in _sp0:
    fail('WAY_Army.SpawnWave: the arrival stays as it was (0.22.1 changed only the orders)')
# 0.22.2 (Rusted-1: the armies "go away super slow and one at a time"): the army leaves together. Dismiss asks
# for everyone's status in one call and has each soldier leave on its own timer, never waiting on each one.
_dm = _body(_ar, 'Dismiss(string why)')
if 'Refresh()' not in _dm or 'w.BanishSoon()' not in _dm or 'w.Banish()' in _dm or 'Alive(u)' in _dm:
    fail('WAY_Army.Dismiss: one Refresh, then BanishSoon for each soldier (0.22.2: they leave together)')
_sa = open(os.path.join(psc_dir, 'WAY_SummonedActor.psc'), encoding='utf-8').read()
_bs = _body(_sa, 'BanishSoon()')
if 'RegisterForSingleUpdate(0.1)' not in _bs or 'Is3DLoaded()' not in _bs or 'If gone' not in _bs:
    fail('WAY_SummonedActor.BanishSoon: leave on its own timer if loaded, at once if not')

# ---- build 4f (0.23.0): Breach of Oblivion ----
_BR = bonuses.BREACH
_brfid = lambda e: by_edid[e].formid if e in by_edid else None
if bonuses.CHAIN_POWERS.get('scampsBM', (None,) * 4)[:4] != (14, 'lesser', 'Breach of Oblivion', 'WAY_PowerBreachOfOblivion'):
    fail('Breach of Oblivion: power 14, a lesser power, from Scamps for chores B Mastery')
if _BR['Hours'] != 5 or _BR['Every'] != 4 or _BR['Max'] != 30 or bonuses.BREACH_MAX_CHOICES[0] != 30:
    fail('Breach of Oblivion: the design says 5 in-game hours, one every 4 s, up to 30 (the MCM default)')
if au.get('BreachPower') is None or au.get('BreachPower') != _brfid('WAY_PowerBreachOfOblivion'):
    fail('WAY_ChainAuras.BreachPower must be WAY_PowerBreachOfOblivion')
# 0.23.1: one gate per look, in the order Automatic tries them, the ball (always there) last
_looks = list(bonuses.BREACH_LOOKS)
# 0.23.3: the gates come from the plugin by ID, not an array property (saves keep a property's old values)
_ca_src = open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read()
_bg = _body(_ca_src, 'BreachGate(int i)')
if 'BreachGates' in _ca_src or 'BreachGates' in au or 'Game.GetFormFromFile(id, "WhoAreYou.esp") as Activator' not in _bg    or 'int Property BREACH_LOOKS = %d AutoReadOnly' % len(_looks) not in _ca_src:
    fail('WAY_ChainAuras: the gates by ID from WhoAreYou.esp (BreachGate), BREACH_LOOKS = %d, no BreachGates property' % len(_looks))
for _i, _k in enumerate(_looks):
    _line = [l for l in _bg.split(chr(10)) if 'WAY_BreachGate' + _k + chr(10) in l + chr(10)]
    if not _line or ('id = 0x%X ' % (_brfid('WAY_BreachGate' + _k) & 0xFFF)) not in _line[0] + ' '        or _bg.split(chr(10))[_bg.split(chr(10)).index(_line[0]) - 1].strip() not in ('If i == %d' % _i, 'ElseIf i == %d' % _i):
        fail('WAY_ChainAuras.BreachGate(%d) must be WAY_BreachGate%s' % (_i, _k))
if _looks[:2] != ['CauseSeeThrough', 'Cause'] or _looks[-1] != 'Vanilla' or bonuses.BREACH_LOOKS['Vanilla'][0] != () \
   or any(not bonuses.BREACH_LOOKS[k][0] for k in _looks[:-1]) \
   or bonuses.BREACH_LOOKS['CauseSeeThrough'][0] != (bonuses.BREACH_CAUSE_PLUGIN, bonuses.BREACH_STP_PLUGIN):
    fail('Breach looks: The Cause first (Rusted-1; see-through before plain when See Through Portals is there, which '
         'needs The Cause too), the ball last and the only one without a plugin')
if not bonuses.BREACH_LOOKS['CauseSeeThrough'][2].endswith('obliviongate_inside.nif'):
    fail('The Cause, see-through: See Through Portals\' "inside" gate, the one whose portal shows the Deadlands (0.23.3)')
if set(bonuses.BREACH_LOOK_FILES) != set(_looks) or len(set(bonuses.BREACH_LOOK_FILES.values())) != len(_looks):
    fail('bonuses.BREACH_LOOK_FILES: one installer file per look')
def _case(body, i):
    """What a Papyrus 'If i == 0 ... ElseIf i == 1 ...' function returns for i (its last return otherwise)."""
    for line_no, line in enumerate(body.split('\n')):
        if line.strip() in ('If i == %d' % i, 'ElseIf i == %d' % i):
            nxt = body.split('\n')[line_no + 1].strip().split(' ;')[0]
            return nxt[len('return '):].strip('"') if nxt.startswith('return "') else None
    last = [l.strip() for l in body.split('\n') if l.strip().startswith('return "')]
    return last[-1][len('return '):].strip('"') if last else None
if au.get('BreachMeters') != _BR['Meters'] or au.get('BreachMax') != _BR['Max'] or au.get('BreachMaxChoices') != bonuses.BREACH_MAX_CHOICES:
    fail('WAY_ChainAuras: BreachMeters, BreachMax and BreachMaxChoices')
_bx = {r.edid: r for r in full.records if r.edid.startswith('WAY_FxBreach') or r.edid.startswith('WAY_SpBreach')}
_bm = _bx.get('WAY_FxBreachBeam')
if _bm is None or struct.unpack_from('<I', _bm.get('DATA'), 0x48)[0] != bonuses.BREACH_BEAM_PROJECTILE \
   or struct.unpack_from('<II', _bm.get('DATA'), 0x50) != (2, 2):
    fail('WAY_FxBreachBeam: a concentration, aimed fire effect along the dragon fire stream')
_rg = _bx.get('WAY_FxBreachRing')
if _rg is None or struct.unpack_from('<II', _rg.get('DATA'), 0x50) != (1, 3):
    fail('WAY_FxBreachRing: fire and forget, Target Actor (Spell.Cast reaches the enemy)')
for _e, _mag, _dur in (('WAY_SpBreachBeam', bonuses.BREACH_BEAM_PER_SECOND, 0), ('WAY_SpBreachRing', bonuses.BREACH_RING_PER_SECOND, 1)):
    _r = _bx.get(_e)
    if _r is None or struct.unpack('<fII', _r.get('EFIT')) != (float(_mag), 0, _dur):
        fail('%s: %s fire damage per second' % (_e, _mag))
for _li, (_look, (_plug, _name, _model, _scale, _lift, _bh, _rh, _rs, _solid, _ph, _ps)) in enumerate(bonuses.BREACH_LOOKS.items()):
    _g = by_edid.get('WAY_BreachGate' + _look)
    _gp = props_of(_g, 'WAY_Breach') if _g is not None else None
    if _g is None or _gp is None or _g.get('MODL').split(b'\0')[0].decode() != _model:
        fail('WAY_BreachGate%s: an activator with WAY_Breach and its model' % _look); continue
    _want = {'LookIndex': _li, 'IsCause': int(_look in ('Cause', 'CauseSeeThrough')), 'Solid': _solid, 'ScalePct': _scale, 'Lift': _lift,
             'BeamHeight': _bh, 'RingHeight': _rh, 'RingScalePct': _rs, 'PortalHeight': _ph, 'PortalScalePct': _ps,
             'Portal': _brfid('WAY_BreachPortal'), 'BeamSpell': _brfid('WAY_SpBreachBeam'), 'RingSpell': _brfid('WAY_SpBreachRing'),
             'BeamSource': _brfid('WAY_BreachBeamSource'), 'FireRing': _brfid('WAY_BreachFireRing'),
             'BreachLord': _brfid('WAY_BreachDremoraLord')}
    _want.update({'Breach' + k: v for k, v in _BR.items() if k not in ('Max', 'Meters')})
    for _k, _v in _want.items():
        if _gp.get(_k) != _v:
            fail('WAY_BreachGate%s.%s must be %s (is %s)' % (_look, _k, _v, _gp.get(_k)))
    # the plugin and the MCM name, as WAY_ChainAuras has them
    _ca0 = open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read()
    _want_plugs = tuple(_plug) + ('', '')
    for _fnp, _k in (('LookPlugin(int i)', 0), ('LookPlugin2(int i)', 1)):
        if _case(_body(_ca0, _fnp), _li) != _want_plugs[_k]:
            fail('WAY_ChainAuras.%s for look %d (%s) must be "%s"' % (_fnp, _li, _look, _want_plugs[_k]))
    if _case(_body(_ca0, 'BreachLookName(int i)'), _li) != _name:
        fail('WAY_ChainAuras.BreachLookName(%d) must be "%s"' % (_li, _name))
    if _case(_body(_ca0, 'LookFile(int i)'), _li) != bonuses.BREACH_LOOK_FILES[_look]:
        fail('WAY_ChainAuras.LookFile(%d) must be "%s"' % (_li, bonuses.BREACH_LOOK_FILES[_look]))
    # the installer's option for this look: its own folder, usable only with its plugins active
    _opt = module.split('<plugin name="%s">' % _name.replace("'", '&apos;'))[1].split('</plugin>')[0] if '<plugin name="%s">' % _name in module else ''
    if '<folder source="BreachLook%s" destination="" />' % _look not in _opt \
       or any('<fileDependency file="%s" state="Active" />' % _pp not in _opt for _pp in _plug) \
       or (_plug and '<defaultType name="NotUsable" />' not in _opt) or "'BreachLook%s/SKSE/Plugins/WhoAreYou/%s'" % ('%s', '%s') not in pack:
        fail('FOMOD: the "%s" gate option (its folder, and only usable with %s active)' % (_name, ', '.join(_plug) or 'nothing'))
    if _solid != int(_look != 'Vanilla') or (_ps > 0) != (_look in ('S6o6t', 'Remade')):
        fail('Breach look %s: the gate models are solid; only the frames get the portal ball' % _look)
_pt = by_edid.get('WAY_BreachPortal')
if _pt is None or _pt.type != 'ACTI' or _pt.get('MODL').split(b'\0')[0].decode() != bonuses.GATE_MODEL or _pt.get('VMAD') is not None:
    fail('WAY_BreachPortal: the Minor Gate\'s ball, no script')
if by_edid.get('WAY_BreachFireRing') is None or by_edid['WAY_BreachFireRing'].type != 'MSTT' \
   or by_edid['WAY_BreachFireRing'].get('MODL').split(b'\0')[0].decode() != bonuses.BREACH_RING_MODEL:
    fail('WAY_BreachFireRing: vanilla Flame Cloak\'s fire on its own')
# The Cause's gate is used, never shipped (Rusted-1: nothing from another mod in ours)
for _dp, _dn, _fn in os.walk(ROOT):
    if any(x in _dp for x in ('.git', 'Plugin' + os.sep + 'build', 'Plugin' + os.sep + 'extern')):
        continue
    for _f in _fn:
        _pl = os.path.join(_dp, _f).lower()
        if 'creationclub' in _pl or _f.lower().startswith('obliviongate') or 'son6of6tredis' in _pl \
           or 'pabulum' in _pl or _f.lower().startswith('obgate'):
            fail('Other mods\' gate files must not be in the project: %s' % os.path.join(_dp, _f))
_br = open(os.path.join(psc_dir, 'WAY_Breach.psc'), encoding='utf-8').read()
for _fn, _needs in (('Open(int maxOut)', ('SetScale(ScalePct / 100.0)', 'NoCollision()', 'PlayAnimation("Open")',
                                          'BreachHours / 24.0', 'PlaceAtMe(FireRing, 1, false, true)', 'PlaceAtMe(BeamSource, 1, false, true)',
                                          'PlaceAtMe(Portal, 1, false, true)', 'SetScale(PortalScalePct / 100.0)',
                                          'Enable(PortalScalePct > 0)', 'SendAnimationEvent(ball,',
                                          'RegisterForMenu("Journal Menu")', 'RegisterForMenu("Sleep/Wait Menu")')),
                    ('NoCollision()', ('WAY_Native.SetNoCollision(self)', 'If Solid')),
                    ('StopBeam()', ('beamFrom.InterruptCast()', 'beamAt = None')),
                    ('SetTest(bool noBeam, bool noRing)', ('StopBeam()', 'ring.Disable()')),
                    ('Burn()', ('|| paused', 'If !ringOff', 'If beamOff', 'WAY_Native.GetHostilesNear(self, BreachRingMeters * 70.0)', 'RingSpell.Cast(self, near[i])',
                                'WAY_Native.NearestHostile(self, BreachBeamMeters * 70.0)', 'BeamSpell.Cast(beamFrom, foe)', 'beamFrom.InterruptCast()')),
                    ('Spawn()', ('WAY_Native.ArmyStatus(daedra', 'out >= most', 'SetActorValue("Confidence", 4.0)', 'Story.BoostSummon(s)', 'SetLifetime(')),
                    ('Kind()', ('roll <= BreachLordPct && BreachLord', 'roll <= BreachLordPct + BreachDremoraPct', 'BreachLevelPct')),
                    ('Close(string why)', ('w.BanishSoon()', 'InterruptCast()', 'PlayAnimation("ForceClosed")', 'Delete()',
                                           'ball.Disable()', 'Disable(true)', 'UnregisterForAllMenus()'))):
    for _need in _needs:
        if _need not in _body(_br, _fn):
            fail('WAY_Breach.%s: missing %s' % (_fn, _need))
_mo = _br.split('Event OnMenuOpen(string menuName)')[1].split('EndEvent')[0] if 'Event OnMenuOpen(string menuName)' in _br else ''
if 'paused = true' not in _mo or 'StopBeam()' not in _mo or 'paused = false' not in _br.split('Event OnMenuClose')[-1].split('EndEvent')[0]:
    fail('WAY_Breach: the beam stops while a menu where the game can be saved is open (0.23.2)')
if 'BreachEvery == 0' not in _br or 'BreachSpawnMeters * 70.0' not in _br:
    fail('WAY_Breach.OnUpdate: a daedra every BreachEvery seconds while the player is within BreachSpawnMeters')
_ca = open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read()
for _fn, _needs in (('PluginLoaded(string p)', ('GetModByName(p) != 255', 'GetLightModByName(p) != 65535', 'p == ""')),
                    ('LookInstalled(int i)', ('PluginLoaded(LookPlugin(i)) && PluginLoaded(LookPlugin2(i))',)),
                    ('InstallLook()', ('JContainers.fileExistsAtPath("Data/SKSE/Plugins/WhoAreYou/" + LookFile(i))',)),
                    ('ChosenLook()', ('If BreachLookPicked', 'return BreachLook - 1', 'return InstallLook()')),
                    ('BreachLookNow()', ('pick >= 0 && LookInstalled(pick)', 'i < BREACH_LOOKS - 1 && !LookInstalled(i)')),
                    ('NextBreachLook()', ('BreachLookPicked = true', 'LookInstalled(i - 1)', 'BreachLook = 0', 'pick + 2')),
                    ('SetBreachTest(bool noBeam, bool noRing)', ('b.SetTest(noBeam, noRing)',)),
                    ('OpenBreach()', ('CloseBreach(', 'BreachGate(BreachLookNow())', 'b.SetTest(BreachTestNoBeam, BreachTestNoRing)', 'b.Open(BreachMax)', 'BreachMeters * 70.0')),
                    ('NextBreachMax()', ('BreachMaxChoices', 'b.SetMost(BreachMax)')),
                    ('TestBreach()', ('BreachOpen()', 'scampsBM'))):
    for _need in _needs:
        if _need not in _body(_ca, _fn):
            fail('WAY_ChainAuras.%s: missing %s' % (_fn, _need))
if 'story.GivePower(BreachPower, scampsBM)' not in _ca or 'CloseBreach("Scamps Mastery is gone")' not in _ca:
    fail('WAY_ChainAuras: Scamps B Mastery gives Breach of Oblivion; losing it closes the gate')
_up14 = alias_src.split('ElseIf power == 14')[1].split('EndIf\nEndFunction')[0] if 'ElseIf power == 14' in alias_src else ''
for _need in ('auras.BreachOpen()', 'auras.CloseBreach(', 'DailyReady(power)', 'auras.OpenBreach()'):
    if _need not in _up14:
        fail('WAY_PlayerAlias.UsePower(14): missing %s' % _need)
for _need in ('breachTestId = AddTextOption(', 'breachMaxId = AddTextOption(', 'Auras().BreachLookText()', 'story.TestBreach()',
              'Auras().NextBreachMax()', 'Auras().NextBreachLook()', 'breachBeamId = AddTextOption(', 'breachRingId = AddTextOption(',
              'ab.SetBreachTest(!ab.BreachTestNoBeam, ab.BreachTestNoRing)', 'ar.SetBreachTest(ar.BreachTestNoBeam, !ar.BreachTestNoRing)'):
    if _need not in mcm_src:
        fail('the MCM: missing %s' % _need)
for _fn in ('NearestHostile', 'SetNoCollision'):
    if _fn + '(' not in _native or '"%s"sv' % _fn not in _cpp:
        fail('WAY_Native.%s: declared in WAY_Native.psc and registered in main.cpp' % _fn)
if 'ref->SetCollision(false)' not in _cpp or 'SetCollisionLayer(RE::COL_LAYER::kNonCollidable)' not in _cpp or 'AddTask' not in _cpp.split('void SetNoCollision')[1][:900]:
    fail('main.cpp SetNoCollision: the flag and the loaded model\'s layer, on the main thread')
# the Legion commander's aura: a cloak applying the aura perk to everyone within 20 m who isn't hostile to you
_ab6 = by_edid.get('WAY_AbLegionAura')
_ck6 = mine.get(_u(_ab6, 'EFID'))
_sp6 = mine.get(_u(_ck6, 'DATA', 0x8)) if _ck6 is not None else None
_fx6 = mine.get(_u(_sp6, 'EFID')) if _sp6 is not None else None
_pk6 = by_edid.get('WAY_Perk_LegionAura')
if _ab6 is None or struct.unpack('<IIIfIIffI', _ab6.get('SPIT'))[2] != 4 or struct.unpack_from('<f', _ab6.get('EFIT'))[0] != bonuses.feet(20) \
   or _ck6 is None or _ck6.edid != 'WAY_FxCloakLegion' or struct.unpack_from('<I', _ck6.get('DATA'), 0x40)[0] != 35 \
   or _sp6 is None or _sp6.edid != 'WAY_SpLegionAura' or _fx6 is None or _fx6.edid != 'WAY_FxLegionAura':
    fail("The Legion commander's aura: an ability with a 20 m cloak applying WAY_SpLegionAura (WAY_FxLegionAura)")
elif _pk6 is None or struct.unpack_from('<I', _fx6.get('DATA'), 0x88)[0] != _pk6.formid \
     or struct.unpack_from('<I', _fx6.get('DATA'), 0x40)[0] != 1 or not struct.unpack_from('<I', _fx6.get('DATA'), 0)[0] & 0x8000:
    fail("WAY_FxLegionAura: a hidden Script effect applying WAY_Perk_LegionAura")
else:
    _cd6 = [d for s, d in _fx6.subs if s == 'CTDA']
    if len(_cd6) != 1 or struct.unpack_from('<H', _cd6[0], 8)[0] != 719 or struct.unpack_from('<I', _cd6[0], 12)[0] != 0x14 \
       or struct.unpack_from('<f', _cd6[0], 4)[0] != 0.0 or _cd6[0][0] >> 5 != 0:
        fail('WAY_FxLegionAura: only on those not hostile to you (IsHostileToActor player == 0)')
    _ev6 = [struct.unpack('<f', d)[0] for s, d in _pk6.subs if s == 'EPFD']
    _lp6 = bv('good_kinship_with_the_dead.am_aura')
    if sorted(round(x, 4) for x in _ev6) != sorted([bonuses.down(_lp6)] * 2 + [bonuses.up(_lp6)] * 2):
        fail('WAY_Perk_LegionAura: +25% damage (weapons, damage spells), 25% less taken (weapons, fire/frost/shock)')
# 0.22.0: the Swarm commander's aura: a 35 m cloak whose spell raises SpeedMult by 10 (with the carry nudge)
# for those not hostile to you; the attack speed is the DLL's
_ab7 = by_edid.get('WAY_AbSwarmAura')
_ck7 = mine.get(_u(_ab7, 'EFID'))
_sp7 = mine.get(_u(_ck7, 'DATA', 0x8)) if _ck7 is not None else None
_ef7 = [(mine.get(struct.unpack('<I', d)[0]), ) for s, d in _sp7.subs if s == 'EFID'] if _sp7 is not None else []
_mg7 = [struct.unpack_from('<f', d)[0] for s, d in _sp7.subs if s == 'EFIT'] if _sp7 is not None else []
if _ab7 is None or struct.unpack('<IIIfIIffI', _ab7.get('SPIT'))[2] != 4 or struct.unpack_from('<f', _ab7.get('EFIT'))[0] != bonuses.feet(35) \
   or _ck7 is None or _ck7.edid != 'WAY_FxCloakSwarm' or struct.unpack_from('<I', _ck7.get('DATA'), 0x40)[0] != 35 \
   or _sp7 is None or _sp7.edid != 'WAY_SpSwarmAura' or [e[0].edid if e[0] is not None else None for e in _ef7] != ['WAY_FxSwarmSpeed', 'WAY_FxSwarmNudge'] \
   or _mg7 != [float(bv('good_kinship_with_the_dead.bm_aura')), struct.unpack('<f', struct.pack('<f', 0.1))[0]]:
    fail("The Swarm commander's aura: an ability with a 35 m cloak applying WAY_SpSwarmAura (+10 SpeedMult, the carry nudge)")
else:
    for (_e7,), _av7 in zip(_ef7, (30, 32)):
        _d7 = _e7.get('DATA')
        _cd7 = [d for s, d in _e7.subs if s == 'CTDA']
        if struct.unpack_from('<i', _d7, 0x44)[0] != _av7 or not struct.unpack_from('<I', _d7, 0)[0] & 0x8002 == 0x8002 \
           or len(_cd7) != 1 or struct.unpack_from('<H', _cd7[0], 8)[0] != 719 or struct.unpack_from('<I', _cd7[0], 12)[0] != 0x14:
            fail('%s: hidden, recovering, on actor value %d, only on those not hostile to you' % (_e7.edid, _av7))
if 'WAY_AbSwarmAura' not in [mine[struct.unpack('<I', d)[0]].edid for s, d in (by_edid.get('WAY_SwarmCommander') or by_edid['WAY_CreatorQuest']).subs if s == 'SPLO' and struct.unpack('<I', d)[0] in mine]:
    fail('WAY_SwarmCommander: has the aura')
for _id in ('legionTestId = AddTextOption(', 'legionFallId = AddTextOption(', 'story.TestLegion()', 'story.TestLegionCommander()',
            'swarmTestId = AddTextOption(', 'swarmFallId = AddTextOption(', 'story.TestSwarm()', 'story.TestSwarmFall()'):
    if _id not in mcm_src:
        fail('the Testing page: missing %s' % _id)
if 'forms a ring' in mcm_src:
    fail('the Testing page: the Legion forms no ring any more (0.21.2)')

# ---- Stage 4 step 5a (0.24.0): Docs/Stage4_Step5_Research.md ------------------------------------------
def _entries(edid):
    """(entry point, function, value) of each entry-point entry of one of our perks."""
    out, r = [], by_edid.get(edid)
    if not r:
        return out
    ep = None
    for s, d in r.subs:
        if s == 'DATA' and len(d) == 3:
            ep = (d[0], d[1])
        elif s == 'EPFD' and ep and len(d) == 4:
            out.append((ep[0], ep[1], round(struct.unpack('<f', d)[0], 4)))
            ep = None
    return out
_brew = {p: [e for e in _entries('WAY_Perk_' + bonuses.chain_key('good_the_ingredient_hunter', p)) if e[0] == 89]
         for p in ('a', 'am')}
if _brew != {'a': [(89, 2, 2.0)], 'am': [(89, 2, 2.0)]}:
    fail('The ingredient hunter: A and A Mastery each add 2 potions per brew (entry 89, add), so 3 and 5 in all: %r' % _brew)
for _k in (('good_the_ingredient_hunter', 'a'), ('good_the_useful_lockpick', 'b'), ('good_bending_the_world', 'am'),
           ('good_the_shooting_star', 'bm')):
    if _k in bonuses.CHAIN_LATER:
        fail('%s %s is built in 0.24.0: it must leave CHAIN_LATER' % _k)
_mark = by_edid.get('WAY_FxMagelightMark')
_bam = by_edid.get('WAY_Perk_' + bonuses.chain_key('good_bending_the_world', 'am'))
_marks = [c for c in (_bam.all('CTDA') if _bam else []) if struct.unpack_from('<H', c, 8)[0] == 214]
if not _mark or len(_marks) != 3 or any(struct.unpack_from('<I', c, 12)[0] & 0xFFFFFF != _mark.formid & 0xFFFFFF
                                        for c in _marks):
    fail('Bending Mastery: its weapon, spell and incoming-damage entries must check WAY_FxMagelightMark (%d found, 3 expected)'
         % len(_marks))
if bonuses.AURA_NUM.get('MagelightMeters') != 10 or bonuses.AURA_NUM.get('MagelightPct') != bv('good_bending_the_world.am_mark') \
        or bonuses.AURA_NUM.get('BreathPct') != bv('good_east_empire_sailor.breath') \
        or bonuses.AURA_NUM.get('LockBreakOpenPct') != bv('good_the_useful_lockpick.b_open_chance'):
    fail('step 5a: the design says Magelight 10 m and 5%, breath 5% longer, a lucky break 5%')
_ref = _body(_ausrc, 'Refresh()')
for _n in ('WAY_Native.SetLockBreakOpen(AuraLockBreakOpenPct as float)', 'WAY_Native.SetLockBreakOpen(0.0)',
           'WAY_Native.SetResearchLog(research)', 'breath = story.StartOn("hold_breath")',
           'RegisterForModEvent("WAY_LockLucky", "OnLockLucky")'):
    if _n not in _ref:
        fail('WAY_ChainAuras.Refresh: missing %s' % _n)
_tick = _ausrc.split('Event OnUpdate()')[1].split('EndEvent')[0]
for _n in ('MarkMagelightFoes()', 'WAY_Native.StretchBreath(AuraBreathPct as float)', 'PlayerRef.IsSwimming()', 'bendAM || breath'):
    if _n not in _tick:
        fail('WAY_ChainAuras.OnUpdate: missing %s' % _n)
if 'mark.Cast(PlayerRef, foes[i])' not in _body(_ausrc, 'MarkMagelightFoes()') \
        or 'WAY_Native.MagelightFoes(AuraMagelightMeters * 70.0)' not in _body(_ausrc, 'MarkMagelightFoes()'):
    fail('WAY_ChainAuras.MarkMagelightFoes: marks the enemies near a landed Magelight (10 m = 700 units)')
for _n in ('Event OnLockLucky(', 'Event OnPlayerBowShot(', 'Function SetResearch(bool on)'):
    if _n not in _ausrc:
        fail('WAY_ChainAuras: missing %s' % _n)
if 'what == "hold_breath"' not in alias_src:
    fail('WAY_PlayerAlias.AddBonus: hold_breath')
if bt("hold your breath {good_east_empire_sailor.breath}% longer") not in bonuses.PERKS['good_east_empire_sailor'][1] \
        or bonuses.B['good_east_empire_sailor'][2] != 'all':
    fail('East Empire sailor: its text names holding your breath, and the moment is now fully active')
for _n in ('InstallStep5Hooks();', 'static constexpr std::size_t idx = 0x1C;',
           'AddEventSink<RE::TESContainerChangedEvent>(&g_containerSink)', 'AddEventSink<RE::TESHitEvent>(&g_hitSink)',
           'a_event->baseObj == LOCKPICK', 'RE::LockpickingMenu::GetTargetReference()', 'lock->SetLocked(false);',
           'RE::EffectSetting::Archetype::kLight', 'process->SetBreathTimer(now);',
           'g_lockBreakOpen.store(0.0f, std::memory_order_relaxed);', 'g_research.store(false, std::memory_order_relaxed);',
           'LogFunctionStart("Actor::IsOverEncumbered", REL::RelocationID(36457, 37453));',
           'LogFunctionStart("InventoryChanges::GetInventoryWeight", REL::RelocationID(15883, 16123));'):
    if _n not in _cpp:
        fail('WhoAreYou.dll (0.24.0): missing %s' % _n)
for _id in ('researchId = AddTextOption("Step 5 research log "', 'rs.SetResearch(!rs.ResearchOn())'):
    if _id not in mcm_src:
        fail('the Testing page: missing %s' % _id)

# ---- Stage 4 step 5a, part 2 (0.24.1): the vampire gift (Rusted-1, 2026-12-08: no lines, a gift of some value) ----
_vgsrc = open(os.path.join(psc_dir, 'WAY_VampireGiftEffect.psc'), encoding='utf-8').read()
if ('good_a_vampire_friend', 'bm') in bonuses.CHAIN_LATER:
    fail('A vampire friend B Mastery is built in 0.24.1: it must leave CHAIN_LATER')
for _fid in bonuses.VAMPIRE_GIFTS:
    if 'Game.GetFormFromFile(0x%06X, "Skyrim.esm")' % _fid not in _vgsrc:
        fail('WAY_VampireGiftEffect: the gift list 0x%06X (bonuses.VAMPIRE_GIFTS) must be the one the script gives' % _fid)
for _n in ('akTarget.StopCombat()', 'akTarget.RemoveFromAllFactions()', 'akTarget.PathToReference(player',
           'player.AddItem(gift, 1)', 'akTarget.Disable(true)', 'akTarget.Delete()'):
    if _n not in _vgsrc:
        fail('WAY_VampireGiftEffect: missing %s' % _n)
if any(('Debug.Trace' in l or 'Say(' in l or 'Topic' in l) for l in _vgsrc.split('\n')):
    fail('WAY_VampireGiftEffect: no lines (Rusted-1: "there are no lines")')
_vfx = by_edid.get('WAY_FxVampireGift')
if not _vfx or struct.unpack_from('<I', _vfx.get('DATA'), 0)[0] & 0x5:
    fail('WAY_FxVampireGift must not be hostile or detrimental (the vampire would fight again)')
if not by_edid.get('WAY_SpVampireGift'):
    fail('WAY_SpVampireGift is missing')
for _k, _v in (('VampireTurnChance', 25), ('VampireTurnHealth', 50), ('VampireTurnMeters', 30), ('VampirePersuadePct', bv('good_a_vampire_friend.bm_persuade'))):
    if bonuses.AURA_NUM.get(_k) != _v:
        fail('A vampire friend B Mastery: Aura%s should be %d' % (_k, _v))
if 'vampBM' not in bonuses.AURA_REACTS or bonuses.CHAIN_REACTS.get('vampBM') != ('good_a_vampire_friend', 'bm'):
    fail('A vampire friend B Mastery: vampBM must be a chain reaction WAY_ChainAuras reads')
if 'vampBM = chains.Reacts("vampBM")' not in _body(_ausrc, 'Refresh()'):
    fail('WAY_ChainAuras.Refresh: vampBM')
_tick = _ausrc.split('Event OnUpdate()')[1].split('EndEvent')[0]
if _tick.count('breath || vampBM || pocketsRun || beastsOn || falmerOn || sheoOn)') != 1 or 'VampireTurn()' not in _tick or _ausrc.count('breath || vampBM || pocketsRun || beastsOn || falmerOn || sheoOn)') != 2:
    fail('WAY_ChainAuras.OnUpdate: the vampire roll must keep the timer running and run while fighting')
_vt = _body(_ausrc, 'VampireTurn()')
for _n in ('GetHostilesNear(PlayerRef, AuraVampireTurnMeters * 70.0)', 'vampRolled.Find(v) < 0',
           'GetActorValuePercentage("Health") < AuraVampireTurnHealth / 100.0', 'GetLeveledActorBase().GetSex() != sex',
           '!v.IsEssential()', '!story.IsBoss(v)', 'roll <= AuraVampireTurnChance', 'Chains().VampireGift.Cast(PlayerRef, v)'):
    if _n not in _vt:
        fail('WAY_ChainAuras.VampireTurn: missing %s' % _n)
if 'Spell Property VampireGift Auto' not in _gcsrc:
    fail('WAY_GoodChains: Spell Property VampireGift')
if 'pct += Auras().AuraVampirePersuadePct as float' not in _body(alias_src, 'PersuasionWith(Actor who)'):
    fail('WAY_PlayerAlias.PersuasionWith: vampires are 10% easier to persuade with the Mastery')
if 'vt.VampireTestAlways = !vt.VampireTestAlways' not in mcm_src:
    fail('the Testing page: the "every vampire gives up" switch')

# ---- Stage 4 step 5 (0.24.2): extra arrows (Arrow through the window A and A Mastery) ---------------------
_arrow = {p: ('good_arrow_through_the_window', p) for p in ('a', 'am')}
if bonuses.ARROW_EXTRA != {'a': 1, 'am': 3}:
    fail('Extra arrows: the design says two arrows per shot, five with the Mastery (1 and 3 more extra)')
for _p, _k in _arrow.items():
    if _k in bonuses.CHAIN_LATER:
        fail('Arrow through the window %s is built in 0.24.2: it must leave CHAIN_LATER' % _p)
    if ('extra_arrows', bonuses.ARROW_EXTRA[_p], None) not in bonuses.CHAIN_PERKS[_k][4]:
        fail('Arrow through the window %s: missing its extra_arrows script bonus' % _p)
if 'Crossbows still fire one bolt' not in bonuses.CHAIN_PERKS[_arrow['a']][1]:
    fail('extra arrows (0.24.8): the A text should say crossbows still fire one bolt')
if 'second arrow' not in bonuses.CHAIN_PERKS[_arrow['a']][1] or 'five arrows' not in bonuses.CHAIN_PERKS[_arrow['am']][1]:
    fail('Arrow through the window: the perk texts must tell about the extra arrows')
_ids = json.load(open(os.path.join(ROOT, 'Tools', 'formids.json'), encoding='utf-8'))['ids']
_ea = _body(alias_src, 'ExtraArrows()')
for _p, _add in (('a', 1), ('am', 3)):
    _fid = int(_ids.get('WAY_Ab_' + bonuses.chain_key('good_arrow_through_the_window', _p), '0'), 16)
    if not _fid or 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Spell' % _fid not in _ea:
        fail('WAY_PlayerAlias.ExtraArrows: must look up WAY_Ab_..._%s by its permanent ID (%s)' % (_p, _fid and hex(_fid)))
    if 'n += %d' % _add not in _ea:
        fail('WAY_PlayerAlias.ExtraArrows: %s adds %d' % (_p, _add))
if 'float Property ArrowSpreadDeg = %.1f Auto' % bonuses.ARROW_SPREAD not in alias_src:
    fail('WAY_PlayerAlias.ArrowSpreadDeg must match bonuses.ARROW_SPREAD')
if 'WAY_Native.SetExtraArrows(ExtraArrows(), spread)' not in _body(alias_src, 'SendSpeed()'):
    fail('WAY_PlayerAlias.SendSpeed must send the extra arrows (every load and every change)')
if 'Function SetExtraArrows(int count, float spreadDegrees) global native' not in open(os.path.join(psc_dir, 'WAY_Native.psc'), encoding='utf-8').read():
    fail('WAY_Native: SetExtraArrows')
_cpp3 = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
for _n in ('class BowShotSink final', 'AddEventSink<RE::TESPlayerBowShotEvent>(&g_bowShotSink)',
           'std::clamp(a_event->shotPower, 0.0f, 1.0f)', 'LaunchExtraArrows(count, spread, power, weapon, ammo); });',
           'if (!weap || !weap->IsBow() || !ammo', 'player->GetCurrentAmmo()', 'data.power = a_power;',
           'rt.power = a_power;', 'rt.weaponDamage *= a_power / launchedPower;', 'aimFrom = "the crosshair";', 'RE::Projectile::Launch(&handle, data);', 'data.poison = nullptr;',
           'rt.flags.set(RE::Projectile::Flags::kDestroyAfterHit);', 'g_extraArrows.store(0, std::memory_order_relaxed);',
           'a_vm->RegisterFunction("SetExtraArrows"sv, "WAY_Native"sv, SetExtraArrows);'):
    if _n not in _cpp3:
        fail('WhoAreYou.dll (0.24.2): missing %s' % _n)
if 'InstallArrowHook' in _cpp3 or 'VTABLE_ArrowProjectile' in _cpp3:
    fail('WhoAreYou.dll (0.24.5): the arrow-update hook is gone; extras come from the release event')
if 'arrowsId = AddTextOption("Extra arrows per bow shot "' not in mcm_src:
    fail('the Testing page: the extra arrows row')

# ---- Stage 4 step 5 (0.24.9): Bending the world B Mastery, magic to Magicka -------------------------------
_bm = ('good_bending_the_world', 'bm')
if (bonuses.MAGIC_TO_MAGICKA_PCT, bonuses.MAGIC_RESIST_BM) != (bv('good_bending_the_world.bm_to_magicka'),
                                                               bv('good_bending_the_world.bm_magic_resist')):
    fail('Bending the world B Mastery: the design says 80% back as Magicka and 25% less magic damage')
if _bm in bonuses.CHAIN_LATER:
    fail('Bending the world B Mastery is all built in 0.24.9: it must leave CHAIN_LATER')
if any(e[0] == 'chain_absorb' for e in bonuses.CHAIN_PERKS[_bm][2]):
    fail('Bending the world B Mastery: the 20% absorb chance was replaced in 0.24.9')
if ('resist_magic', bv('good_bending_the_world.bm_magic_resist')) not in bonuses.CHAIN_PERKS[_bm][2]:
    fail('Bending the world B Mastery: 25% magic resistance')
if ('magic_to_magicka', bv('good_bending_the_world.bm_to_magicka'), None) not in bonuses.CHAIN_PERKS[_bm][4]:
    fail('Bending the world B Mastery: missing its magic_to_magicka script bonus')
for _w in (bt('{good_bending_the_world.bm_magic_resist}% less damage from magic'),
           bt('{good_bending_the_world.bm_to_magicka}% of the damage magic does to you comes back as Magicka')):
    if _w not in bonuses.CHAIN_PERKS[_bm][1]:
        fail('Bending the world B Mastery text: missing "%s"' % _w)
if 'reflect' in bonuses.CHAIN_PERKS[_bm][1].lower() or 'absorb' in bonuses.CHAIN_PERKS[_bm][1].lower():
    fail('Bending the world B Mastery text still tells about reflecting or absorbing spells')
_fid = int(_ids.get('WAY_Ab_' + bonuses.chain_key(*_bm), '0'), 16)
_mm = _body(alias_src, 'MagicToMagickaPct()')
if not _fid or 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Spell' % _fid not in _mm or 'return WAY_Balance.good_bending_the_world__bm_to_magicka()' not in _mm:
    fail('WAY_PlayerAlias.MagicToMagickaPct: must look up the B Mastery ability by its permanent ID (%s) and give 80' % (_fid and hex(_fid)))
if 'WAY_Native.SetMagicToMagicka((MagicToMagickaPct() as float) / 100.0)' not in _body(alias_src, 'SendSpeed()'):
    fail('WAY_PlayerAlias.SendSpeed must send the magic-to-Magicka share')
if 'Function SetMagicToMagicka(float share) global native' not in open(os.path.join(psc_dir, 'WAY_Native.psc'), encoding='utf-8').read():
    fail('WAY_Native: SetMagicToMagicka')
for _n in ('RE::VTABLE_ValueModifierEffect[0]', 'RE::VTABLE_DualValueModifierEffect[0]', 'RE::VTABLE_AbsorbEffect[0]',
           'InstallMagicToMagickaHooks();', 'static constexpr std::size_t idx = 0x04;  // ActiveEffect::Update',
           'static constexpr std::size_t idx = 0x14;  // ActiveEffect::Start', 'a_effect->GetTargetActor() == a_player',
           'IsHostileMagicFromOthers(a_effect, a_player)',
           'const float lost = before - values->GetActorValue(RE::ActorValue::kHealth);',
           'RestoreActorValue(RE::ActorValue::kMagicka, back);', 'return caster.get() != a_player;',
           'g_magicToMagicka.store(0.0f, std::memory_order_relaxed);',
           'a_vm->RegisterFunction("SetMagicToMagicka"sv, "WAY_Native"sv, SetMagicToMagicka);'):
    if _n not in _cpp3:
        fail('WhoAreYou.dll (0.24.9): missing %s' % _n)
if 'MagicHealthChange' in _cpp3:
    fail('WhoAreYou.dll (0.24.11): the ModifyActorValue hook never ran; Update and Start replace it')
_mage = sk_id_all.get(bonuses.TEST_WEAK_MAGE)
if not _mage or sk_type.get(_mage) != 'NPC_' or 'Game.GetFormFromFile(0x%06X, "Skyrim.esm")' % _mage not in _body(alias_src, 'TestSpawnWeak(int which)'):
    fail('WAY_PlayerAlias.TestSpawnWeak(4) must place the Skyrim.esm NPC %s by its ID' % bonuses.TEST_WEAK_MAGE)
for _n in ('spawnMageId = AddTextOption("Spawn a weak hostile mage "', 'pendingChainSpawn = 4'):
    if _n not in mcm_src:
        fail('the Testing page: the hostile mage button (%s)' % _n)
if 'magickaBackId = AddTextOption("Magic damage back as Magicka "' not in mcm_src:
    fail('the Testing page: the magic-to-Magicka row')

# ---- Stage 4 step 5c (0.24.13): alchemy ----------------------------------------------------------------------
if (bonuses.INGREDIENT_KEEP_START, bonuses.INGREDIENT_KEEP_AM, bonuses.ALCHEMY_LONGER_START, bonuses.POTION_LONGER_AM,
        bonuses.POISON_LONGER_B) != tuple(bv(k) for k in ('good_the_ingredient_hunter.keep_chance',
        'good_the_ingredient_hunter.am_keep_chance', 'good_the_freezing_argonian.duration',
        'good_the_freezing_argonian.am_duration', 'good_the_freezing_argonian.b_duration')):
    fail('5c: the numbers must be the balance file\'s (WAY_PlayerAlias reads them from WAY_Balance)')
for _k in (('good_the_ingredient_hunter', 'am'), ('good_the_freezing_argonian', 'am'), ('good_the_freezing_argonian', 'b')):
    if _k in bonuses.CHAIN_LATER:
        fail('%s %s is built in 0.24.13: it must leave CHAIN_LATER' % _k)
    if ('alchemy_dll', 1, None) not in bonuses.CHAIN_PERKS[_k][4]:
        fail('%s %s: missing its alchemy_dll script bonus' % _k)
for _oid in ('good_the_ingredient_hunter', 'good_the_freezing_argonian'):
    if ('alchemy_dll', 1, None) not in bonuses.SCRIPTS[_oid]:
        fail('%s: missing its alchemy_dll script bonus' % _oid)
for _k, _w in ((('good_the_ingredient_hunter', 'am'), bt('{=100-(100-good_the_ingredient_hunter.keep_chance)*(100-good_the_ingredient_hunter.am_keep_chance)/100}% in all')),
               (('good_the_freezing_argonian', 'am'), bt('last {good_the_freezing_argonian.am_duration}% longer')),
               (('good_the_freezing_argonian', 'b'), bt('last {good_the_freezing_argonian.b_duration}% longer'))):
    if _w not in bonuses.CHAIN_PERKS[_k][1]:
        fail('%s %s text: missing "%s"' % (_k + (_w,)))
if bt('{good_the_ingredient_hunter.keep_chance}% chance not to be used up') not in bonuses.PERKS['good_the_ingredient_hunter'][1] or \
        bt('last {good_the_freezing_argonian.duration}% longer') not in bonuses.PERKS['good_the_freezing_argonian'][1]:
    fail('5c: the starting texts must tell about ingredients not used up and lasting 10% longer')
_alias_fns = {'PotionLongerPct()': [('good_the_freezing_argonian', None, 'n += WAY_Balance.good_the_freezing_argonian__duration()'),
                                    ('good_the_freezing_argonian', 'am', 'n += WAY_Balance.good_the_freezing_argonian__am_duration()')],
              'PoisonLongerPct()': [('good_the_freezing_argonian', None, 'n += WAY_Balance.good_the_freezing_argonian__duration()'),
                                    ('good_the_freezing_argonian', 'b', 'n += WAY_Balance.good_the_freezing_argonian__b_duration()')],
              'IngredientKeepPct()': [('good_the_ingredient_hunter', None, '(100 - WAY_Balance.good_the_ingredient_hunter__keep_chance())'),
                                      ('good_the_ingredient_hunter', 'am', '(100 - WAY_Balance.good_the_ingredient_hunter__am_keep_chance())')]}
for _fn, _rows in _alias_fns.items():
    _b = _body(alias_src, _fn)
    for _oid, _p, _v in _rows:
        _edid = 'WAY_Ab_' + (bonuses.chain_key(_oid, _p) if _p else _oid)
        _fid = int(_ids.get(_edid, '0'), 16)
        if not _fid or 'HasAbilityId(0x%06X)' % _fid not in _b:
            fail('WAY_PlayerAlias.%s: must look up %s by its permanent ID (%s)' % (_fn, _edid, _fid and hex(_fid)))
        if _v not in _b:
            fail('WAY_PlayerAlias.%s: %s gives %s' % (_fn, _edid, _v))
if 'WAY_Native.SetAlchemyBonuses(PotionLongerPct() as float, PoisonLongerPct() as float, IngredientKeepPct() as float)' not in _body(alias_src, 'SendSpeed()'):
    fail('WAY_PlayerAlias.SendSpeed must send the alchemy bonuses')
if 'Function SetAlchemyBonuses(float potionPct, float poisonPct, float keepPct) global native' not in open(os.path.join(psc_dir, 'WAY_Native.psc'), encoding='utf-8').read():
    fail('WAY_Native: SetAlchemyBonuses')
if 'RegisterForModEvent("WAY_IngredientKept", "OnIngredientKept")' not in alias_src:
    fail('WAY_PlayerAlias: the "not used up" notification')
for _n in ('(made->GetFormID() >> 24) == 0xFF', 'a_caster->actor == player && a_effect->duration > 0.0f',
           'a_effect->duration = was * (1.0f + pct / 100.0f);', 'made->IsPoison() ? g_poisonLonger : g_potionLonger',
           'KeepIngredients(0); });', 'AtAlchemyLab(player)', 'player->AddObjectToContainer(item, nullptr, back, nullptr);',
           'ui->AddEventSink<RE::MenuOpenCloseEvent>(&g_craftingMenuSink);', 'g_ingredientKeep.store(0.0f, std::memory_order_relaxed);',
           'a_vm->RegisterFunction("SetAlchemyBonuses"sv, "WAY_Native"sv, SetAlchemyBonuses);'):
    if _n not in _cpp3:
        fail('WhoAreYou.dll (0.24.13): missing %s' % _n)
if 'alchemyId = AddTextOption("Alchemy: longer / kept "' not in mcm_src:
    fail('the Testing page: the alchemy row')

# ---- Stage 4 step 5d (0.24.14): combat ------------------------------------------------------------------------
if (bonuses.LOCK_HIT_OPEN_PCT, bonuses.ILLUSION_AREA_B, bonuses.ILLUSION_AREA_BM, bonuses.RAISED_SKELETONS) != \
        (bv('good_the_useful_lockpick.bm_open_chance'), bv('good_the_ice_cream_prank.b_area'), bv('good_the_ice_cream_prank.bm_area'), 2):
    fail('5d: the numbers must be the balance file\'s (and two skeletons: WAY_PlayerAlias.RaisedSkeletons has it written in)')
_5d = (('good_the_useful_lockpick', 'bm'), ('good_the_ice_cream_prank', 'b'), ('good_the_ice_cream_prank', 'bm'),
       ('good_kinship_with_the_dead', 'b'))
for _k in _5d:
    if _k in bonuses.CHAIN_LATER:
        fail('%s %s is built in 0.24.14: it must leave CHAIN_LATER' % _k)
    if ('combat_dll', 1, None) not in bonuses.CHAIN_PERKS[_k][4]:
        fail('%s %s: missing its combat_dll script bonus' % _k)
for _k, _w in ((_5d[0], bt('{good_the_useful_lockpick.bm_open_chance}% chance per hit')),
               (_5d[1], bt('{good_the_ice_cream_prank.b_area}% bigger area')),
               (_5d[2], bt('{good_the_ice_cream_prank.bm_area}% bigger area again')),
               (_5d[3], 'two weak skeletons rise beside you to fight for 30 seconds')):
    if _w not in bonuses.CHAIN_PERKS[_k][1]:
        fail('%s %s text: missing "%s"' % (_k + (_w,)))
_alias_fns = {'LockHitOpenPct()': [('good_the_useful_lockpick', 'bm', 'return WAY_Balance.good_the_useful_lockpick__bm_open_chance()')],
              'IllusionAreaPct()': [('good_the_ice_cream_prank', 'b', 'n += WAY_Balance.good_the_ice_cream_prank__b_area()'),
                                    ('good_the_ice_cream_prank', 'bm', 'n += WAY_Balance.good_the_ice_cream_prank__bm_area()')],
              'RaisedSkeletons()': [('good_kinship_with_the_dead', 'b', 'return 2')]}
for _fn, _rows in _alias_fns.items():
    _b = _body(alias_src, _fn)
    for _oid, _p, _v in _rows:
        _edid = 'WAY_Ab_' + bonuses.chain_key(_oid, _p)
        _fid = int(_ids.get(_edid, '0'), 16)
        if not _fid or 'HasAbilityId(0x%06X)' % _fid not in _b:
            fail('WAY_PlayerAlias.%s: must look up %s by its permanent ID (%s)' % (_fn, _edid, _fid and hex(_fid)))
        if _v not in _b:
            fail('WAY_PlayerAlias.%s: %s gives "%s"' % (_fn, _edid, _v))
if 'WAY_Native.SetCombatBonuses(LockHitOpenPct() as float, IllusionAreaPct() as float, RaisedSkeletons() as float)' not in _body(alias_src, 'SendSpeed()'):
    fail('WAY_PlayerAlias.SendSpeed must send the combat bonuses')
if 'Function SetCombatBonuses(float lockHitPct, float areaPct, float skeletons) global native' not in open(os.path.join(psc_dir, 'WAY_Native.psc'), encoding='utf-8').read():
    fail('WAY_Native: SetCombatBonuses')
for _ev in ('RegisterForModEvent("WAY_LockHit", "OnLockHit")', 'RegisterForModEvent("WAY_UndeadRaised", "OnUndeadRaised")'):
    if _ev not in alias_src:
        fail('WAY_PlayerAlias: ' + _ev)
for _n in ('TryLockHit(a_event);', 'lock->GetLockLevel(target) == RE::LOCK_LEVEL::kRequiresKey',
           'type < W::kOneHandSword || type > W::kTwoHandAxe', 'ref->AddChange(RE::TESObjectREFR::ChangeFlags::kLockExtra);',
           'effect->baseEffect->GetMagickSkill() == RE::ActorValue::kIllusion',
           'effect->effectItem.area = static_cast<std::uint32_t>(std::lround(area * (1.0f + pct / 100.0f)));',
           'mgef->HasArchetype(RE::EffectSetting::Archetype::kReanimate)', 'mgef->GetMinimumSkillLevel() < 50',
           'SKSE::ModCallbackEvent e{ "WAY_UndeadRaised", "", count, nullptr };', 'now - last >= 1000 && g_raisedLast.compare_exchange_strong(last, now)',
           'ApplyIllusionArea();  // the records back to their own areas',
           'a_vm->RegisterFunction("SetCombatBonuses"sv, "WAY_Native"sv, SetCombatBonuses);'):
    if _n not in _cpp3:
        fail('WhoAreYou.dll (0.24.14): missing %s' % _n)
_ap = os.path.join(ROOT, 'SKSE', 'Plugins', 'WhoAreYou', 'chain_abilities.json')
_abil = json.load(open(_ap, encoding='utf-8')) if os.path.exists(_ap) else {}
for _k in _5d + (('good_the_ingredient_hunter', 'am'), ('good_the_freezing_argonian', 'b')):
    _want = int(_ids.get('WAY_Ab_' + bonuses.chain_key(*_k), '0'), 16)
    _row = _abil.get(_k[0], [])
    if not _want or len(_row) != 4 or _row[bonuses.CHAIN_PARTS.index(_k[1])] != _want:
        fail('chain_abilities.json: %s %s must give its ability ID (%s): rebuild the plugins' % (_k + (hex(_want),)))
_pa = _body(chains_src, 'PartAbility(int i, int part)') if 'chains_src' in dir() else open(os.path.join(psc_dir, 'WAY_GoodChains.psc'), encoding='utf-8').read()
if 'JValue.readFromFile(ABILITY_PATH)' not in _pa or 'Game.GetFormFromFile(id, "WhoAreYou.esp") as Spell' not in _pa:
    fail('WAY_GoodChains.PartAbility must fall back on chain_abilities.json')
if 'story.SendCastSpeed() ; 0.24.14' not in open(os.path.join(psc_dir, 'WAY_GoodChains.psc'), encoding='utf-8').read():
    fail('WAY_GoodChains.Grant must send the DLL numbers again')
if "'SKSE/Plugins/WhoAreYou/chain_abilities.json'" not in open(os.path.join(ROOT, 'Tools', 'package.py'), encoding='utf-8').read():
    fail('package.py must ship chain_abilities.json')
if 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as ActorBase' % int(_ids['WAY_SummonSkeleton'], 16) not in alias_src:
    fail('WAY_PlayerAlias.OnUndeadRaised: the skeleton by its permanent ID')
if 'Function SpawnBeside(ActorBase who, int count)' not in open(os.path.join(psc_dir, 'WAY_GoodChains.psc'), encoding='utf-8').read():
    fail('WAY_GoodChains.SpawnBeside')
if 'combatId = AddTextOption("Locks / Illusion / undead "' not in mcm_src:
    fail('the Testing page: the combat row')

# ---- 0.24.17: step 5e research (log only) ---------------------------------------------------------------------
for _n in ('LogJumpOwner("InventoryChanges::GetInventoryWeight", REL::RelocationID(15883, 16123));',
           'std::size_t PrologueLength(const std::uint8_t* a_code, std::size_t a_need)',
           'reinterpret_cast<std::uintptr_t>(&OverEncumberedWatch::thunk)', '.trampolineSize = 256',
           'const bool result = func(a_this);'):
    if _n not in _cpp3:
        fail('WhoAreYou.dll (0.24.17): missing %s' % _n)
if 'return result;' not in _cpp3.split('struct OverEncumberedWatch')[1].split('InstallOverEncumberedWatch')[0]:
    fail('the over-encumbered hook must give the game its own answer unless a Pockets part changes it')
if 'heavyId = AddTextOption("Make me over-encumbered "' not in mcm_src or 'PlayerRef.ModActorValue("CarryWeight", -1000.0)' not in alias_src:
    fail('the Testing page: the over-encumbered button')

# ---- Stage 4 step 5e (0.24.18): Pockets and pouches -----------------------------------------------------------
if (bonuses.POCKETS_SLOW_A, bonuses.POCKETS_SLOW_AM) != (bv('good_pockets_and_pouches.a_run_slow'), bv('good_pockets_and_pouches.am_run_slow')):
    fail('5e: the slowdown numbers must be the balance file\'s')
for _p in ('a', 'am', 'b', 'bm'):
    _k = ('good_pockets_and_pouches', _p)
    if _k in bonuses.CHAIN_LATER:
        fail('Pockets and pouches %s is built in 0.24.18: it must leave CHAIN_LATER' % _p)
    if ('pockets_dll', 1, None) not in bonuses.CHAIN_PERKS[_k][4]:
        fail('Pockets and pouches %s: missing its pockets_dll script bonus' % _p)
if ('pockets_dll', 1, None) not in bonuses.SCRIPTS['good_pockets_and_pouches']:
    fail('Pockets and pouches (start): missing its pockets_dll script bonus')
if ('chain_speed', -bv('good_pockets_and_pouches.a_run_slow'), 'over_limit') not in bonuses.CHAIN_PERKS[('good_pockets_and_pouches', 'a')][2] or \
        ('chain_speed', bv('good_pockets_and_pouches.a_run_slow') - bv('good_pockets_and_pouches.am_run_slow'), 'over_limit') not in bonuses.CHAIN_PERKS[('good_pockets_and_pouches', 'am')][2]:
    fail('Pockets A / A Mastery: the slowdown while over your limit (-30, then +15 back: 15% slower in all)')
_alias_fns = {'PocketsWeightRules()': [('WAY_Ab_good_pockets_and_pouches', 'rules += 1'),
                                       ('WAY_Ab_chain_pockets_and_pouches_b', 'rules += 2'),
                                       ('WAY_Ab_chain_pockets_and_pouches_bm', 'rules += 4')],
              'PocketsOverMode()': [('WAY_Ab_chain_pockets_and_pouches_a', 'return 2'),
                                    ('WAY_Ab_chain_pockets_and_pouches_b', 'return 1')]}
for _fn, _rows in _alias_fns.items():
    _b = _body(alias_src, _fn)
    for _edid, _v in _rows:
        _fid = int(_ids.get(_edid, '0'), 16)
        if not _fid or 'HasAbilityId(0x%06X)' % _fid not in _b or _v not in _b:
            fail('WAY_PlayerAlias.%s: %s (%s) must give "%s"' % (_fn, _edid, _fid and hex(_fid), _v))
if 'WAY_Native.SetPockets(PocketsWeightRules(), PocketsOverMode())' not in _body(alias_src, 'SendSpeed()'):
    fail('WAY_PlayerAlias.SendSpeed must send the Pockets settings')
_auras = open(os.path.join(psc_dir, 'WAY_ChainAuras.psc'), encoding='utf-8').read()
if 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as GlobalVariable' % int(_ids['WAY_OverLimitGlobal'], 16) not in _auras or         'SetOverLimit(WAY_Native.PlayerReallyOver())' not in _auras or _auras.count('|| pocketsRun') != 2:
    fail('WAY_ChainAuras: the over-limit global, by its permanent ID, every second while Pockets A is on')
for _n in ('std::uintptr_t HookStart(std::uintptr_t a_address, std::uintptr_t a_thunk, const char* a_name)',
           'REL::safe_write(a_address + 6, a_thunk);', 'a_this->owner != player', 'kModArmorWeight',
           'ui->IsMenuOpen(RE::MapMenu::MENU_NAME)', 'InstallPackWeightHook();',
           'a_vm->RegisterFunction("SetPockets"sv, "WAY_Native"sv, SetPockets);',
           'a_vm->RegisterFunction("PlayerReallyOver"sv, "WAY_Native"sv, PlayerReallyOver);',
           'g_weightRules.store(0, std::memory_order_relaxed);'):
    if _n not in _cpp3:
        fail('WhoAreYou.dll (0.24.18): missing %s' % _n)
if 'pocketsId = AddTextOption("Pockets: weights / over limit "' not in mcm_src:
    fail('the Testing page: the Pockets row')

# ---- Stage 4 step 5b (0.25.0): Born to smith ----------------------------------------------------------------------
if (bonuses.SMITH_REFUND_IMPROVE, bonuses.SMITH_REFUND_MAKE) != (bv('good_born_to_smith.refund_chance'), bv('good_born_to_smith.a_refund_chance')):
    fail('5b: the refund numbers must be the balance file\'s')
for _p in ('a', 'am', 'b', 'bm'):
    _k = ('good_born_to_smith', _p)
    if _k in bonuses.CHAIN_LATER:
        fail('Born to smith %s is built in 0.25.0: it must leave CHAIN_LATER' % _p)
    if ('smith_dll', 1, None) not in bonuses.CHAIN_PERKS[_k][4]:
        fail('Born to smith %s: missing its smith_dll script bonus' % _p)
if ('smith_dll', 1, None) not in bonuses.SCRIPTS['good_born_to_smith']:
    fail('Born to smith (start): missing its smith_dll script bonus')
_sb, _sbm = bv('good_born_to_smith.b_improve'), bv('good_born_to_smith.bm_improve')
_want_entries = {'a': ('armor_weight', 0.5), 'am': ('armor_weight', 0.6667), 'b': ('smithing', (100 + _sb) / 100.0),
                 'bm': ('smithing', round((100.0 + _sbm) / (100 + _sb), 4))}   # 1.1 and 1.1818 at first
for _p, (_ep, _v) in _want_entries.items():
    if not any(e['ep'] == _ep and abs(e['value'] - _v) < 1e-4 for e in bonuses.CHAIN_PERKS[('good_born_to_smith', _p)][3]):
        fail('Born to smith %s: its perk entry %s x%s' % (_p, _ep, _v))
_alias_fns = {'SmithDivisor()': [('WAY_Ab_chain_born_to_smith_am', 'return 4'), ('WAY_Ab_good_born_to_smith', 'return 2')],
              'SmithImproveRefund()': [('WAY_Ab_chain_born_to_smith_am', 'return 100.0'),
                                       ('WAY_Ab_good_born_to_smith', 'return WAY_Balance.good_born_to_smith__refund_chance() as float')],
              'SmithMakeRefund()': [('WAY_Ab_chain_born_to_smith_a', 'return WAY_Balance.good_born_to_smith__a_refund_chance() as float')],
              'SmithMadeLevel()': [('WAY_Ab_chain_born_to_smith_bm', 'return 2'), ('WAY_Ab_chain_born_to_smith_b', 'return 1')]}
for _fn, _rows in _alias_fns.items():
    _b = _body(alias_src, _fn)
    for _edid, _v in _rows:
        _fid = int(_ids.get(_edid, '0'), 16)
        if not _fid or 'HasAbilityId(0x%06X)' % _fid not in _b or _v not in _b:
            fail('WAY_PlayerAlias.%s: %s (%s) must give "%s"' % (_fn, _edid, _fid and hex(_fid), _v))
if 'WAY_Native.SetSmithing(SmithDivisor(), SmithImproveRefund(), SmithMakeRefund(), SmithMadeLevel())' not in _body(alias_src, 'SendSpeed()'):
    fail('WAY_PlayerAlias.SendSpeed must send the Born to smith settings')
for _n in ('RegisterForModEvent("WAY_SmithRefund", "OnSmithRefund")', 'RegisterForModEvent("WAY_SmithMade", "OnSmithMade")',
           'made.SetItemHealthPercent(health)', 'PlayerRef.RemoveItem(sender, 1, true)', 'PlayerRef.AddItem(made, 1, true)'):
    if _n not in alias_src:
        fail('WAY_PlayerAlias (0.25.0): missing %s' % _n)
for _n in ('void ApplyRecipeMaterials(int a_divisor)', 'constexpr RE::FormID SMITH_BENCH_KEYWORDS[] = { 0x00088105, 0x000F46CE, 0x00088108, 0x000ADB78 };',
           '(std::max)(1, (original[i] + a_divisor - 1) / a_divisor)', 'void RefundMaterials(bool a_improve, int a_try)',
           '"WAY_SmithMade"', '"WAY_SmithRefund"', 'a_vm->RegisterFunction("SetSmithing"sv, "WAY_Native"sv, SetSmithing);',
           'SKSE::GetTaskInterface()->AddTask([]() { NoteMaterials(); });'):
    if _n not in _cpp3:
        fail('WhoAreYou.dll (0.25.0): missing %s' % _n)
if 'smithId = AddTextOption("Smithing: materials / refunds / made "' not in mcm_src:
    fail('the Testing page: the Born to smith row')

# ---- Stage 5 build 5a (0.26.0): the Conquered perks' later parts, fleeing and burning ----------------------------
if (bonuses.CONQ_BANDIT_FLEE, bonuses.CONQ_FORSWORN_FLEE, bonuses.CONQ_FLEE_SECONDS, bonuses.CONQ_FLEE_METERS,
        bonuses.CONQ_SUN_DPS, bonuses.CONQ_SUN_SECONDS, bonuses.CONQ_VAMP_BLAST_CHANCE, bonuses.CONQ_VAMP_BLAST,
        bonuses.CONQ_VAMP_BLAST_METERS, bonuses.CONQ_STOMP_FEET) != (bv('bad_the_bandit_raid.conq_flee_chance'),
        bv('bad_the_forsworn_ambush.conq_flee_chance'), 15, 20, 5, 10, bv('bad_the_vampire_in_the_nursery.conq_explode_chance'), 150, 5, 5):
    fail('5a: a number changed; WAY_PlayerAlias, the texts and the MCM say 15% / 10% / 15 s / 20 m / 5 a second '
         'for 10 s / 10% / 150 / 5 m / 1.5 m')
for _k in ('bandits', 'vampires', 'forsworn'):
    if bonuses.CONQUERED[_k][5] != 'all':
        fail('5a: Conquered %s is whole now ("all")' % _k)
# (5a checked Conquered spiders stayed "part" until the venom bottles; 5d, 0.29.0, makes it whole: see below)
_conq_src = _body(alias_src, 'LoadConquerSpells()')
for _edid in ('WAY_SpConqFlee', 'WAY_SpConqBurningSun', 'WAY_SpConqSunBlast'):
    _fid = int(_ids.get(_edid, '0'), 16)
    if not _fid or 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Spell' % _fid not in _conq_src:
        fail('WAY_PlayerAlias.LoadConquerSpells: %s must be 0x%06X' % (_edid, _fid))
_ch = _body(alias_src, 'ConquerHit(Actor target)')
_ck = _body(alias_src, 'ConquerKill(Actor victim)')
_vb = _body(alias_src, 'VampireBlast(Actor victim)')
for _src, _need, _what in ((_ch, 'Utility.RandomInt(1, 100) <= WAY_Balance.bad_the_forsworn_ambush__conq_flee_chance() && FearWeight(target, FearKeys.Find("forsworn"))', 'Forsworn 10% a hit'),
                           (_ch, 'conqSun.Cast(PlayerRef, target)', 'Burning Sun on a hit'),
                           (_ck, 'Utility.RandomInt(1, 100) <= WAY_Balance.bad_the_bandit_raid__conq_flee_chance()', 'bandits 15% a kill'),
                           (_ck, 'NearestOfFear(bandits, victim, 20.0)', 'bandits within 20 m'),
                           (_ck, 'Utility.RandomInt(1, 100) <= WAY_Balance.bad_the_vampire_in_the_nursery__conq_explode_chance() && FearWeight(victim, FearKeys.Find("vampires"))', 'vampires 10% a kill'),
                           (_vb, 'WAY_Native.GetHostilesNear(victim, 5.0 * 70.0)', 'the blast within 5 m'),
                           (_vb, 'Game.GetFormFromFile(0x08C1AC, "Skyrim.esm") as Explosion', 'ExplosionTurnUndeadMass01'),
                           (_body(alias_src, 'OnPlayerKill(Actor victim)'), 'ConquerKill(victim)', 'kills reach ConquerKill')):
    if _need not in _src:
        fail('WAY_PlayerAlias (5a): %s (%s)' % (_what, _need))
for _n in ('If Story.IsConquerSpell(akSource)', 'Story.ConquerHit(target)'):
    if _n not in watch_src:
        fail('WAY_WatchEffect (5a): missing %s' % _n)
_stomp = open(os.path.join(psc_dir, 'WAY_AuraStompEffect.psc'), encoding='utf-8').read()
if 'akTarget.Kill(PlayerRef)' not in _stomp or bonuses.AURA_EFFECTS['WAY_FxAuraStompCheck'][4] != 'stomp':
    fail('Conquered spiders: WAY_AuraStompEffect must kill the spider as the player')
if 'conquerExtrasId = AddTextOption("Conquered extras ", story.ConquerExtras() + " ", 0)' not in mcm_src:
    fail('the Testing page: the Conquered extras row')

# ---- Stage 5 build 5b (0.27.0): kills that make allies ------------------------------------------------------------
if (bonuses.CONQ_DREMORA_MAX, bonuses.CONQ_DREMORA_IDLE, bonuses.CONQ_RISE_SECONDS, bonuses.CONQ_RISE_MAX) != (3, 120, 30, 4):
    fail('5b: a number changed; WAY_PlayerAlias, the texts and the MCM say 3 Dremora / 2 minutes / 30 s / 4 risen')
for _k in ('daedra', 'undead'):
    if bonuses.CONQUERED[_k][5] != 'all':
        fail('5b: Conquered %s is whole now ("all")' % _k)
if not any(e['ep'] == 'summon_count' and e['value'] == 8 for e in bonuses.CONQUERED['undead'][4]):
    fail('5b: Conquered undead must let its rise spell have 8 more raised (so your summons stay)')
for _edid, _need in (('WAY_SpConqRise', 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Spell ; WAY_SpConqRise'),
                     ('WAY_ConqDremora', 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as ActorBase ; WAY_ConqDremora')):
    _fid = int(_ids.get(_edid, '0'), 16)
    if not _fid or _need % _fid not in alias_src:
        fail('WAY_PlayerAlias (5b): %s must be 0x%06X' % (_edid, _fid))
_sk5 = _body(alias_src, 'SummonKill(Actor victim, Actor killer)')
for _src, _need, _what in ((_sk5, 'WAY_Native.IsPlayerSummon(killer)', 'only kills by your summons'),
                           (_sk5, 'IsUndeadMinion(killer) && CanRise(victim)', 'undead killers, risable victims'),
                           (_body(alias_src, 'RiseVictim(Actor victim)'), 'risen = new Actor[4]', '4 risen at once'),
                           (_body(alias_src, 'SpawnDremora(Actor victim)'), 'dremoras = new Actor[3]', '3 Dremora at once')):
    if _need not in _src:
        fail('WAY_PlayerAlias (5b): %s (%s)' % (_what, _need))
if 'Story.SummonKill(target, by)' not in watch_src or 'lastHitter = akAggressor as Actor' not in watch_src:
    fail('WAY_WatchEffect.OnDying must tell the alias about other killers, and the last one to hit (5b, 0.27.1)')
_sa = open(os.path.join(psc_dir, 'WAY_SummonedActor.psc'), encoding='utf-8').read()
if 'float Property IdleLeave = 0.0 Auto' not in _sa or 'If idleTicks * 5.0 < IdleLeave' not in _sa:
    fail('WAY_SummonedActor: the Dremora warrior leaves after IdleLeave seconds out of combat')

# ---- Stage 5 build 5c (0.28.0): friendly animals --------------------------------------------------------------------
if (bonuses.CONQ_BESIDE_METERS, bonuses.CONQ_BEAR_GIFT, bonuses.CONQ_BEAR_CLAWS, bonuses.CONQ_PACK_COUNT,
        bonuses.CONQ_PACK_SECONDS, bonuses.CONQ_PACK_NIGHT) != (20, 15, 10, 6, 60, (20, 6)):
    fail('5c: a number changed; the scripts and texts say 20 m / 15% / 10 claws / 6 werewolves / 60 s / 8 pm to 6 am')
if bonuses.CONQUER_LATER_ONLY:
    fail('5c: every fear has a Conquered ability now')
for _k in ('wolves', 'bears', 'werewolves'):
    if bonuses.CONQUERED[_k][5] != 'all':
        fail('5c: Conquered %s is whole ("all")' % _k)
_csrc = _body(alias_src, 'ConquerSpellOf(int i)')
for _edid in ('WAY_Ab_conquered_wolves', 'WAY_Ab_conquered_bears', 'WAY_Ab_conquered_werewolves'):
    _fid = int(_ids.get(_edid, '0'), 16)
    if not _fid or 'id = 0x%06X ; %s' % (_fid, _edid) not in _csrc:
        fail('WAY_PlayerAlias.ConquerSpellOf: %s must be 0x%06X' % (_edid, _fid))
for _edid, _src, _need in (('WAY_PowerCallPack', _body(alias_src, 'CallPackPower()'), 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Spell ; WAY_PowerCallPack'),
                           ('WAY_TamedFaction', _body(alias_src, 'TamedFaction()'), 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Faction ; WAY_TamedFaction'),
                           ('WAY_PackWerewolf', _body(alias_src, 'CallPack()'), 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as ActorBase ; WAY_PackWerewolf'),
                           ('WAY_SummonFaction', _body(alias_src, 'Wild(Actor a)'), 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Faction ; WAY_SummonFaction'),
                           ('WAY_WolvesBesideGlobal', _ausrc, 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as GlobalVariable     ; WAY_WolvesBesideGlobal'),
                           ('WAY_BearsBesideGlobal', _ausrc, 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as GlobalVariable      ; WAY_BearsBesideGlobal'),
                           ('WAY_WerewolvesBesideGlobal', _ausrc, 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as GlobalVariable ; WAY_WerewolvesBesideGlobal')):
    _fid = int(_ids.get(_edid, '0'), 16) if _edid != 'WAY_SummonFaction' else 0x922
    if not _fid or _need % _fid not in _src:
        fail('5c: %s must be looked up as 0x%06X' % (_edid, _fid))
if 'ElseIf power == 15' not in _body(alias_src, 'UsePower(int power)') or 'CallPack()' not in _body(alias_src, 'UsePower(int power)'):
    fail('5c: UsePower(15) must run Call Pack')
if 'WAY_PowerCallPack' not in [v[3] for v in bonuses.ALL_POWERS if v[0] == 15]:
    fail('5c: Call Pack is power 15')
for _n in ('If hour >= 6.0 && hour < 20.0', 'float wait = callPackAt + 1.0 - now', 'angle += 30.0'):
    if _n not in _body(alias_src, 'CallPack()'):
        fail('5c: Call Pack (%s)' % _n)
for _n in ('Utility.RandomInt(1, 100) > 15', 'PlayerRef.AddItem(claws, 10)', 'Game.GetFormFromFile(0x10394D, "Skyrim.esm")  ; FoodHoney'):
    if _n not in _body(alias_src, 'BearGift(Actor bear)'):
        fail('5c: the bear gift (%s)' % _n)
if 'Story.NoteBeast(target)' not in watch_src or 'ConquerCatchUp()' not in alias_src.split('Event OnPlayerLoadGame()')[1].split('EndEvent')[0]:
    fail('5c: the watcher must tame, and a load must catch up older conquered fears')
if 'WAY_Native.GetActorsNear(PlayerRef, 20.0 * 70.0)' not in _body(_ausrc, 'BeastsBeside(bool fighting)'):
    fail('5c: "beside you" is 20 m')
if 'bool perkLater = !story.ConquerSpellOf(f)' not in mcm_src:
    fail('5c: the MCM must ask ConquerSpellOf (older saves)')

# ---- Stage 5 build 5d (0.29.0): frostbite venom -------------------------------------------------------------------
if (bonuses.CONQ_VENOM_MAX, bonuses.CONQ_VENOM_MULT, bonuses.CONQ_VENOM_ITEM) != (5, 3, 0x0E41B8):
    fail('5d: a number changed; the scripts and texts say 1 to 5 bottles, x3, vanilla FrostbiteVenom 0x0E41B8')
if bonuses.CONQUERED['spiders'][5] != 'all' or 'three times as strong' not in bonuses.CONQUERED['spiders'][3]:
    fail('5d: Conquered spiders is whole now, and its text names the venom')
_sv = _body(alias_src, 'SpiderVenom(Actor spider)')
for _n in ('Utility.RandomInt(1, 5)', 'Game.GetFormFromFile(0x0E41B8, "Skyrim.esm") as Potion ; FrostbiteVenom',
           'If want > have', 'spider.AddItem(venom, want - have, true)', 'Conquered("spiders")'):
    if _n not in _sv:
        fail('5d: WAY_PlayerAlias.SpiderVenom (%s)' % _n)
_sf = _body(alias_src, 'SendFearsToPlugin()')
if 'venom = 3.0' not in _sf or 'WAY_Native.SetVenomBoost(venom, Game.GetFormFromFile(0x0E41B8, "Skyrim.esm") as Potion)' not in _sf:
    fail('5d: SendFearsToPlugin must send the venom boost')
if 'Story.SpiderVenom(target)' not in watch_src:
    fail('5d: the watcher must hand dead spiders to SpiderVenom')
_cpp = open(os.path.join(ROOT, 'Plugin', 'src', 'main.cpp'), encoding='utf-8').read()
for _n in ('RegisterFunction("SetVenomBoost"sv', 'a_effect->magnitude = was * mult;', 'g_venomBoost.store(1.0f, std::memory_order_relaxed);'):
    if _n not in _cpp:
        fail('5d: WhoAreYou.dll (%s)' % _n)
if 'Function SetVenomBoost(float mult, Potion venom) global native' not in open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_Native.psc'), encoding='utf-8').read():
    fail('5d: WAY_Native.SetVenomBoost')

# ---- Stage 5 build 5e (0.30.0): the Falmer lose track of you -------------------------------------------------------
if (bonuses.CONQ_FALMER_SECONDS, bonuses.CONQ_FALMER_HIDE) != (5, 1000):
    fail('5e: a number changed; the scripts and texts say 5 s and +1000')
if bonuses.CONQUERED['falmer'][5] != 'all' or "For 5 seconds after you hit a Falmer" not in bonuses.CONQUERED['falmer'][3]:
    fail('5e: Conquered Falmer is whole now, and its text names the 5 seconds')
_fg = by_edid.get('WAY_FalmerHiddenGlobal')
_fp = by_edid.get('WAY_Perk_' + bonuses.conquer_key('falmer'))
if not _fg or _ids.get('WAY_FalmerHiddenGlobal') != '0xC6E' or 'Game.GetFormFromFile(0x000C6E, "WhoAreYou.esp") as GlobalVariable ; WAY_FalmerHiddenGlobal' not in _ausrc:
    fail('5e: WAY_FalmerHiddenGlobal must be 0xC6E and looked up by that ID')
elif not _fp or not any(struct.unpack_from('<HxxI', cd, 8) == (74, _fg.formid) for cd in _fp.all('CTDA')):
    fail('5e: the Falmer perk must read WAY_FalmerHiddenGlobal')
elif struct.pack('<f', 1000.0) not in b''.join(d for sg, d in _fp.subs if sg == 'EPFD'):
    fail('5e: the Falmer perk needs its +1000 sneak entry')
if 'Auras().FalmerHit()' not in _body(alias_src, 'ConquerHit(Actor target)'):
    fail('5e: ConquerHit must start the Falmer window')
for _n in ('falmerUntil = Utility.GetCurrentRealTime() + 5.0', 'hidden.SetValue(1.0)', 'RegisterForSingleUpdate(1.0)'):
    if _n not in _body(_ausrc, 'FalmerHit()'):
        fail('5e: WAY_ChainAuras.FalmerHit (%s)' % _n)
for _n in ('If left <= 0.0 || left > 5.0', 'hidden.SetValue(0.0)'):
    if _n not in _body(_ausrc, 'FalmerTick()'):
        fail('5e: WAY_ChainAuras.FalmerTick (%s)' % _n)

# ---- Stage 6 build 6a (0.31.0): Namira's pact ----------------------------------------------------------------------
if bonuses.NAMIRA_FEAST != (10, 30) or bonuses.B.get('daedric_namira', (0, 0, ''))[2] != 'all':
    fail('6a: Namira is whole, +10 for 30 s')
_np = by_edid.get('WAY_Perk_daedric_namira')
_nv = _np.get('VMAD') if _np else b''
if not _np or b'WAY_PRKF_NamiraFeed' not in _nv or not _nv.endswith(bytes([10, 0]) + b'Fragment_0') or _np.get('EPF2') != b'Feed' + bytes([0]):
    fail('6a: the Namira perk needs its Feed button and fragment script')
elif [struct.unpack_from('<H', cd, 8)[0] for cd in _np.all('CTDA')] != [72, 74, 127, 560, 46]:
    fail('6a: the Namira perk needs vanilla DA11Cannibalism conditions (player; not eaten, a person, dead)')
_nsrc = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_PRKF_NamiraFeed.psc'), encoding='utf-8').read()
_nid = int(_ids.get('WAY_SpNamiraFeast', '0'), 16)
_nfeed = _body(alias_src, 'NamiraFeed(Actor body)')   # 0.33.0: the fragment and the feed key both use it
if not _nid or 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Spell ; WAY_SpNamiraFeast' % _nid not in _nfeed         or 'PlayerRef.StartCannibal(body)' not in _nfeed or 'story.NamiraFeed(akTargetRef as Actor)' not in _nsrc         or 'Game.GetFormFromFile(0x000803, "WhoAreYou.esp") as Quest).GetAlias(0) as WAY_PlayerAlias' not in _nsrc:
    fail('6a: WAY_PRKF_NamiraFeed must feed and cast WAY_SpNamiraFeast (0x%06X)' % _nid)
if 'Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") as Spell ; WAY_Ab_daedric_namira' % int(_ids.get('WAY_Ab_daedric_namira', '0'), 16) not in alias_src         or 'namiraId = AddTextOption("Namira' not in mcm_src or 'deadBanditId = AddTextOption("Spawn a dead bandit "' not in mcm_src:
    fail('6a: the Testing page needs its Namira rows (pact on/off by ID, a dead bandit)')
if not os.path.exists(os.path.join(ROOT, 'Scripts', 'WAY_PRKF_NamiraFeed.pex')):
    fail('6a: WAY_PRKF_NamiraFeed.pex is missing')

# ---- Stage 6 builds 6b and 6c (0.32.0): Vaermina and Sheogorath ---------------------------------------------------
if (bonuses.VAERMINA_MAX, bonuses.VAERMINA_IDLE, bonuses.SHEO_TELEPORT_DAYS, bonuses.SHEO_AWAY, bonuses.SHEO_BURST_DAYS,
        bonuses.SHEO_BURST) != (5, 30, (1.0, 3.0), 5, (0.5, 1.5), (5, 20)):
    fail('6b/6c: a number changed; the scripts and texts say 5 ghosts, 30 s, 1-3 days, 5 s, 0.5-1.5 days, 5/s for 20 s')
for _k in ('daedric_vaermina', 'daedric_sheogorath', 'daedric_namira'):
    if bonuses.B.get(_k, (0, 0, ''))[2] != 'all':
        fail('6: %s is whole now' % _k)
for _edid, _src, _need in (('WAY_VaerminaGhost', _body(alias_src, 'SpawnVaerminaGhost(ObjectReference where)'), 'as ActorBase ; WAY_VaerminaGhost'),
                           ('WAY_SpSheoFlames', _body(alias_src, 'SheogorathBurst()'), 'as Spell ; WAY_SpSheoFlames'),
                           ('WAY_SpSheoFrost', _body(alias_src, 'SheogorathBurst()'), 'as Spell ; WAY_SpSheoFrost')):
    _fid = int(_ids.get(_edid, '0'), 16)
    if not _fid or ('Game.GetFormFromFile(0x%06X, "WhoAreYou.esp") ' % _fid) + _need not in _src:
        fail('6b/6c: %s must be looked up as 0x%06X' % (_edid, _fid))
_vg = by_edid.get('WAY_VaerminaGhost')
if not _vg or (props_of(_vg, 'WAY_SummonedActor') or {}).get('IdleLeave') != 30.0 or 'GhostShader' not in (props_of(_vg, 'WAY_SummonedActor') or {}):
    fail('6b: WAY_VaerminaGhost needs its ghost glow and IdleLeave 30')
if 'vaerminaGhosts = new Actor[5]' not in _body(alias_src, 'SpawnVaerminaGhost(ObjectReference where)'):
    fail('6b: at most 5 ghosts')
if 'If hostile && (asleep || testVaerminaAll)' not in _body(alias_src, 'VaerminaKill(Actor victim, bool asleep, bool hostile)'):
    fail('6b: only hostile, sleeping victims')
if 'Story.VaerminaKill(target, target.GetSleepState() == 3 || (seenAsleep && !fought), hostileAtStart)' not in watch_src         or 'hostileAtStart = target.IsHostileToActor(PlayerRef)' not in watch_src:
    fail('6b: the watcher must tell Vaermina who was asleep and hostile')
_houses = json.load(open(os.path.join(ROOT, 'SKSE', 'Plugins', 'WhoAreYou', 'sheogorath_houses.json'), encoding='utf-8'))
if len(_houses) < 50 or any(len(h) != 6 or not h[0] for h in _houses):
    fail('6c: sheogorath_houses.json looks wrong (%d rows)' % len(_houses))
_sh = _body(alias_src, 'SheogorathTeleport()')
for _n in ('JArray.getInt(row, 0), "Skyrim.esm"', 'Utility.Wait(5.0)', 'PlayerRef.MoveTo(back)', 'back.Delete()'):
    if _n not in _sh:
        fail('6c: SheogorathTeleport (%s)' % _n)
_st = _body(_ausrc, 'SheoTick()')
for _n in ('Utility.RandomFloat(1.0, 3.0)', 'Utility.RandomFloat(0.5, 1.5)', 'story.SheogorathSafe()'):
    if _n not in _st:
        fail('6c: SheoTick (%s)' % _n)
if 'sheoOn = story.StartOn("sheogorath")' not in _body(_ausrc, 'Refresh()'):
    fail('6c: WAY_ChainAuras.Refresh must know the Sheogorath pact')
for _n in ('vaerminaId = AddTextOption', 'vaerminaAllId = AddTextOption', 'vaerminaGhostId = AddTextOption',
           'sheoId = AddTextOption', 'sheoTripId = AddTextOption', 'sheoBurstId = AddTextOption'):
    if _n not in mcm_src:
        fail('6b/6c: Testing page row %s' % _n)

# ---- 0.33.0: Namira's feed key ---------------------------------------------------------------------------------------
if 'WAY_NamiraKeyGlobal' not in bonuses.CHAIN_GLOBALS or _ids.get('WAY_NamiraKeyGlobal') != '0xC7C'         or 'Game.GetFormFromFile(0x000C7C, "WhoAreYou.esp") as GlobalVariable ; WAY_NamiraKeyGlobal' not in _body(alias_src, 'SetNamiraUseKey(bool on)'):
    fail('0.33.0: WAY_NamiraKeyGlobal must be 0xC7C and set by SetNamiraUseKey')
if _ids.get('WAY_Perk_daedric_namira') != '0xC70' or 'Game.GetFormFromFile(0x000C70, "WhoAreYou.esp") as Perk ; WAY_Perk_daedric_namira' not in alias_src:
    fail('0.33.0: the feed key must check the Namira perk (0xC70)')
if 'UpdateNamiraKey()' not in _body(alias_src, 'Setup()') or 'namiraKeyId = AddKeyMapOption(' not in mcm_src         or 'Event OnOptionKeyMapChange' not in mcm_src or bonuses.NAMIRA_DEFAULT_KEY != 34 or 'int namiraKey = 34 ; G' not in alias_src:
    fail('0.33.0: the feed key setting (MCM key map, default G, registered on load)')

# ---- Stage 7 (0.34.0): the family tree's unique modifiers -------------------------------------------------------------
# A mirror of WAY_Creator.WorkOutFamily, run on the Testing page's seven shapes and a few more families.
def _family(male, female, mine):
    FM = bonuses.FAMILY_MODS
    out, shape = {}, []
    def add(r, n, name):
        out.setdefault(r, []).append((name, n))
    allp = male + female
    father, mother = male[3], female[3]
    mall, fall = len(set(male)) == 1, len(set(female)) == 1
    if mall and fall and male[0] == female[0]:
        add(male[0], FM['pure_blood'], 'Pure Blood'); shape.append('Pure Blood')
    elif mall and fall:
        add(male[0], FM['intertwined'], 'Intertwined'); add(female[0], FM['intertwined'], 'Intertwined')
        shape.append('Intertwined')
    else:
        if mall:
            add(male[0], FM['favored'], 'Favored'); shape.append('Favored')
        elif fall:
            add(female[0], FM['favored'], 'Favored'); shape.append('Favored')
        other = next((x for x in allp[1:] if x != allp[0]), '')
        if allp.count(allp[0]) == 4 and allp.count(other) == 4:
            add(allp[0], FM['fifty_fifty'], '50-50'); add(other, FM['fifty_fifty'], '50-50'); shape.append('50-50')
        if allp.count(father) == 1 and allp.count(mother) == 7:
            add(father, FM['outlier'], 'Outlier'); shape.append('Outlier')
        elif allp.count(mother) == 1 and allp.count(father) == 7:
            add(mother, FM['outlier'], 'Outlier'); shape.append('Outlier')
        if len(set(allp)) == 8:
            for x in allp:
                add(x, FM['genetic_soup'], 'Genetic Soup')
            shape.append('Genetic Soup')
    if mine not in (father, mother):
        if father == mother:
            add(father, 2 * FM['how'], 'How?')
        else:
            add(father, FM['how'], 'How?'); add(mother, FM['how'], 'How?')
        shape.append('How?')
    return {r: sum(n for _, n in v) for r, v in out.items()}, shape
_P, _o = 'race_nord', [x['id'] for x in data['lists']['races'] if x['id'] != 'race_nord']
_F = bonuses.FAMILY_MODS   # 0.38.0: from the balance file (8, 2, 6, 3, 1, 1, 1 at first)
_tests = [  # the Testing page's shapes (WAY_Creator.TestFamilyShape), then more
    ([_P] * 4, [_P] * 4, _P, {_P: _F['pure_blood']}, ['Pure Blood']),
    ([_P] * 4, [_o[0]] * 4, _P, {_P: _F['intertwined'], _o[0]: _F['intertwined']}, ['Intertwined']),
    ([_P] * 4, [_o[0], _o[1], _o[0], _P], _P, {_P: _F['favored']}, ['Favored']),
    ([_P, _o[0], _P, _o[0]], [_o[0], _P, _o[0], _P], _P, {_P: _F['fifty_fifty'], _o[0]: _F['fifty_fifty']}, ['50-50']),
    ([_P] * 4, [_P, _P, _P, _o[0]], _P, {_P: _F['favored'], _o[0]: _F['outlier']}, ['Favored', 'Outlier']),
    ([_o[0], _o[1], _o[2], _P], _o[3:7], _P, dict((x, _F['genetic_soup']) for x in [_o[0], _o[1], _o[2], _P] + _o[3:7]), ['Genetic Soup']),
    ([_P, _o[1], _o[2], _o[0]], [_o[1], _o[2], _P, _o[0]], _P, {_o[0]: 2 * _F['how']}, ['How?']),
    ([_P] * 4, [_P] * 4, _o[0], {_P: _F['pure_blood'] + 2 * _F['how']}, ['Pure Blood', 'How?']),   # all Nord, you're not
    ([_P] * 4, [_o[0]] * 4, _o[1], {_P: _F['intertwined'] + _F['how'], _o[0]: _F['intertwined'] + _F['how']}, ['Intertwined', 'How?']),
    ([_P] * 4, [_o[0]] * 4, '', {_P: _F['intertwined'] + _F['how'], _o[0]: _F['intertwined'] + _F['how']}, ['Intertwined', 'How?']),  # a race from another mod
    ([_P, _o[0], _P, _o[1]], [_o[2], _o[0], _o[3], _P], _P, {}, []),
]
for _m, _f, _mine, _want, _wshape in _tests:
    _got, _gshape = _family(_m, _f, _mine)
    if _got != _want or _gshape != _wshape:
        fail('Stage 7: family %s / %s (you %s) gives %s %s, expected %s %s' % (_m, _f, _mine, _got, _gshape, _want, _wshape))
if bonuses.FAMILY_MODS != {k: bv('family_tree.' + k) for k in ('pure_blood', 'favored', 'fifty_fifty', 'intertwined',
                                                                    'outlier', 'genetic_soup', 'how')}:
    fail('Stage 7: the family modifiers must be the balance file\'s (WAY_Creator.WorkOutFamily reads them from WAY_Balance)')
_wf = _body(_creator, 'WorkOutFamily()')
for _n in ('int pure = WAY_Balance.family_tree__pure_blood()', 'int twined = WAY_Balance.family_tree__intertwined()',
           'int favored = WAY_Balance.family_tree__favored()', 'int fifty = WAY_Balance.family_tree__fifty_fifty()',
           'int outlier = WAY_Balance.family_tree__outlier()', 'int soupMod = WAY_Balance.family_tree__genetic_soup()',
           'int how = WAY_Balance.family_tree__how()',
           'AddFamilyMod(male[0], pure, "Pure Blood ")', 'AddFamilyMod(female[0], twined, "Intertwined ")',
           'AddFamilyMod(male[0], favored, "Favored ")', 'AddFamilyMod(other, fifty, "50-50 ")', 'AddFamilyMod(father, outlier, "Outlier ")',
           'AddFamilyMod(all[i], soupMod, "Genetic Soup ")', 'AddFamilyMod(father, 2 * how, "How? ")', 'If mine != father && mine != mother'):
    if _n not in _wf:
        fail('Stage 7: WorkOutFamily (%s)' % _n)
if 'int total = base + FamilyBonus(raceId)' not in _body(_creator, 'FamilyTotal(string raceId, int base)') \
        or 'WorkOutFamily() ; Stage 7' not in _body(_creator, 'ApplyStory()'):
    fail('Stage 7: ApplyStory must work out the family first, and FamilyTotal add it')
_tree = [s for s in data['steps'] if s['key'].startswith('tree_')]
if [s.get('side') for s in _tree] != ['m', 'f'] * 4 or [s['gen'] for s in _tree][-2:] != ['parents', 'parents']:
    fail('Stage 7: the tree steps need "side" m/f, ancestors first and parents last')
if any(len(r.get('game_races', [])) != 2 for r in data['lists']['races']):
    fail('Stage 7: every race needs its game races (normal and vampire) for How?')
if 'AddTextOptionST("FamilyRewrite"' not in mcm_src or 'Creator.TestFamilyShape(shape)' not in mcm_src:
    fail('Stage 7: the Testing rows')

# ---- 0.24.12: "still to come" texts read fresh from chain_later.json (saves keep the old ChainLater arrays) ---
_lp = os.path.join(ROOT, 'SKSE', 'Plugins', 'WhoAreYou', 'chain_later.json')
_later = json.load(open(_lp, encoding='utf-8')) if os.path.exists(_lp) else {}
for (_cid, _part), _txt in bonuses.CHAIN_LATER.items():
    if _cid in _later and _later[_cid][bonuses.CHAIN_PARTS.index(_part)] != _txt:
        fail('chain_later.json is out of date for %s %s: rebuild the plugins' % (_cid, _part))
for _cid, _row in _later.items():
    for _k, _part in enumerate(bonuses.CHAIN_PARTS):
        if _row[_k] != bonuses.CHAIN_LATER.get((_cid, _part), ''):
            fail('chain_later.json: %s %s says "%s", bonuses.CHAIN_LATER says otherwise' % (_cid, _part, _row[_k]))
if not _later or _later.get('good_bending_the_world', ['', '', '', 'x'])[3] != '':
    fail('chain_later.json: missing, or Bending the world B Mastery still has something to come')
_pl = _body(open(os.path.join(psc_dir, 'WAY_GoodChains.psc'), encoding='utf-8').read(), 'PartLater(int i, int part)')
if 'JValue.readFromFile(LATER_PATH)' not in _pl or 'JMap.getObj(later, ChainKey[i])' not in _pl:
    fail('WAY_GoodChains.PartLater must read chain_later.json first')
if "'SKSE/Plugins/WhoAreYou/chain_later.json'" not in open(os.path.join(ROOT, 'Tools', 'package.py'), encoding='utf-8').read():
    fail('package.py must ship chain_later.json')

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
# ---- 0.35.0: the family bonus notifications ---------------------------------------------------------------------------
if 'ShowFamilyNotes() ; Stage 7' not in _body(_creator, 'ApplyStory()') \
        or 'famMsg[famMsgCount] = "Family bonus " + modName + "unlocked: " + note' not in _creator \
        or _body(_creator, 'WorkOutFamily()').count('AddShape(') != 10:
    fail('0.35.0: each family modifier must leave a notification, shown when the story is written')

# ---- Stage 8 (0.36.0): the Thalmor fear --------------------------------------------------------------------------------
if bonuses.FEARS[-1] != ('thalmor', 'bad_the_thalmor_interrogation', 'the Thalmor', bv('bad_the_thalmor_interrogation.overcome'),
                          bv('bad_the_thalmor_interrogation.conquer'), True) \
        or [f[0] for f in bonuses.FEARS[:12]] != ['bandits', 'falmer', 'caves', 'spiders', 'wolves', 'bears', 'daedra',
                                                   'vampires', 'werewolves', 'magic', 'undead', 'forsworn']:
    fail('Stage 8: the Thalmor fear is the 13th (never reorder the fears), with the balance file\'s goals')
if [x[1] for x in bonuses.FEAR_MATCH['thalmor']] != ['ThalmorFaction', 'MGThalmorFaction']:
    fail('Stage 8: who counts as Thalmor')
if len(alias_props.get('FearKeys', [])) != len(bonuses.FEARS) or 'FearKey' in alias_props:
    fail('Stage 8: the per-fear lists are the renamed ones (FearKeys...), so old saves pick up the 13th fear')
_ts = _body(alias_src, 'ThalmorSoul(Actor victim)')
if 'Game.GetFormFromFile(0x02E504, "Skyrim.esm") ; SoulGemBlackFilled' not in _ts \
        or 'Game.AdvanceSkill("Conjuration", %.1f)' % bonuses.THALMOR_CONJ_XP not in _ts \
        or 'ThalmorSoul(victim)' not in _body(alias_src, 'ConquerKill(Actor victim)'):
    fail('Stage 8: the Thalmor conquered: a filled black soul gem and Conjuration experience per kill')
if 'TestSpawnActors(TestSpawns[i], TestSpawnCounts[i], FearKeys[i] == "thalmor")' not in alias_src:
    fail('Stage 8: the spawned Thalmor must attack')
_th = [x for x in data['lists']['bad'] if x['id'] == 'bad_the_thalmor_interrogation']
if not _th or _th[0].get('kind') != 'fear' or bt('Kill {bad_the_thalmor_interrogation.overcome} Thalmor to overcome this fear, and {bad_the_thalmor_interrogation.conquer} in all') not in _th[0]['desc']:
    fail('Stage 8: the Thalmor fear in the Bad moments')

# ---- 0.38.0: the balance file (Tools/balance.json, Docs/Balance_Editor.html) -------------------------------------------
# Every number in it is used by the game (balance.N) and shown to the player: in a text (balance.T), in a creator
# description (build_options.DESC_NUMBERS, the fears' lines), or by the scripts (the chain goals in the menu's progress
# rows, the family modifiers in the family notes). A number the player never sees doesn't belong in the editor.
_DN = next(ast.literal_eval(n.value) for n in _bo.body
           if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'DESC_NUMBERS')
_shown = set(_balance.SHOWN) | {(k if '.' in k else oid + '.' + k) for oid, ks in _DN.items() for k in ks if k not in (None, '-')} \
    | {f[1] + '.' + w for f in bonuses.FEARS for w in ('overcome', 'conquer')}
_by_scripts = {k for k in _balance.VALUES if k.startswith('family_tree.') or k.split('.')[1] in ('goal', 'a_goal', 'b_goal')}
if set(_balance.VALUES) - _balance.USED:
    fail('balance.json: numbers the game never uses: %s' % sorted(set(_balance.VALUES) - _balance.USED))
if set(_balance.VALUES) - _shown - _by_scripts:
    fail('balance.json: numbers the player never sees: %s' % sorted(set(_balance.VALUES) - _shown - _by_scripts))
if _shown - set(_balance.VALUES):
    fail('build_options.DESC_NUMBERS: keys missing from balance.json: %s' % sorted(_shown - set(_balance.VALUES)))
_gc = _body(_gcsrc, 'LoadBalance()') + _body(alias_src, 'LoadBalance()') + _body(_ausrc, 'LoadBalance()') \
    + _body(open(os.path.join(psc_dir, 'WAY_Army.psc'), encoding='utf-8').read(), 'LoadBalance()')
_LIVE = next(ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(ROOT, 'Tools', 'build_plugins.py'), encoding='utf-8').read()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'LIVE_PROPS')
for _s, _ps in _LIVE.items():
    for _pn in _ps:
        if '%s = WAY_Balance.%s()' % (_pn, _pn) not in _gc:
            fail('0.38.0: %s.LoadBalance must give %s again from WAY_Balance (old saves)' % (_s, _pn))
for _n in ('LoadBalance() ; 0.38.0', 'Auras().LoadBalance()', '(GetOwningQuest() as WAY_Army).LoadBalance()'):
    if _n not in alias_src.split('Event OnPlayerLoadGame()')[1].split('EndEvent')[0]:
        fail('0.38.0: WAY_PlayerAlias.OnPlayerLoadGame must call %s' % _n)
if 'LoadBalance() ; 0.38.0' not in _gcsrc.split('Event OnPlayerLoadGame()')[1].split('EndEvent')[0]:
    fail('0.38.0: WAY_GoodChains.OnPlayerLoadGame must call LoadBalance before CheckAll')
_wb = open(os.path.join(psc_dir, 'WAY_Balance.psc'), encoding='cp1252').read()
for _k, _v in _balance.VALUES.items():   # 0.38.5: only the numbers a script calls are in it (Skyrim's 511 limit)
    _fn = 'int Function %s() global\n' % _k.replace('.', '__')
    if _fn in _wb and _fn + '\treturn %d\n' % _v not in _wb:
        fail('Source/Scripts/WAY_Balance.psc is out of date (%s): run Tools/build_plugins.py' % _k)
        break
for _src_name in os.listdir(psc_dir):
    if _src_name.endswith('.psc'):
        for _call in set(re.findall(r'WAY_Balance\.(\w+)\(\)', open(os.path.join(psc_dir, _src_name), encoding='cp1252').read())):
            if 'Function %s() global' % _call not in _wb:
                fail('%s calls WAY_Balance.%s, which the balance file does not have' % (_src_name, _call))

# ---- Stage 9 (0.37.0): recognizing DLC and other mods' content (Docs/Stage9_Compatibility_Spec.md)
# 1. the kind keywords exist, and the DLL knows the same kinds in the same order (people: the 9th to 18th)
_kinds_cpp = re.findall(r'\{ "(\w+)", "[^"]*", Rule::k\w+ \}', compat_src)
if _kinds_cpp != list(bonuses.KIND_KEYWORD):
    fail('Stage 9: compat.cpp MakeKinds and bonuses.KIND_KEYWORD must list the same kinds in the same order')
if _kinds_cpp[8:18] != list(bonuses.RACE_FORMS) or 'FIRST_PEOPLE = 8' not in compat_src or 'LAST_PEOPLE = 17' not in compat_src:
    fail('Stage 9: the people kinds are compat.cpp\'s 9th to 18th, in RACE_FORMS order')
for _k, _e in bonuses.KIND_KEYWORD.items():
    if _e not in by_edid or by_edid[_e].type != 'KYWD':
        fail('Stage 9: WhoAreYou.esp has no keyword %s' % _e)
# 2. the compatibility file the build wrote: every kind's keyword, the vanilla forms, the people's vanilla race first
_cf = os.path.join(ROOT, 'SKSE', 'Plugins', 'WhoAreYou', 'Compat', 'WhoAreYou_Base.json')
_cj = json.load(open(_cf, encoding='utf-8')) if os.path.exists(_cf) else {}
def _cform(x):
    if isinstance(x, tuple):
        return '%s|0x%06X' % x
    return 'Skyrim.esm|0x%06X' % sk_id_all[x]
for _k, _rules in bonuses.COMPAT.items():
    if _cj.get(_k + '_keyword') != 'WhoAreYou.esp|0x%03X' % (by_edid[bonuses.KIND_KEYWORD[_k]].formid & 0xFFF):
        fail('Stage 9: %s: the compatibility file must name the kind\'s keyword' % _k)
    if _rules.get('forms') and _cj.get(_k) != [_cform(f) for f in _rules['forms']]:
        fail('Stage 9: %s: the compatibility file must list its vanilla forms' % _k)
for _f in [f for r in bonuses.COMPAT.values() for f in r.get('forms', []) + r.get('skip', []) + r.get('need', [])
           + r.get('race_keywords', []) + r.get('fallback', []) if isinstance(f, str)] + ['ActorTypeDragon']:
    if _f not in sk_id_all:
        fail('Stage 9: %s is not in Skyrim.esm' % _f)
for _k, _forms in bonuses.RACE_FORMS.items():
    if bonuses.COMPAT[_k]['forms'][0] != _forms[0] or sk_type.get(sk_id_all[_forms[0]]) != 'RACE':
        fail('Stage 9: %s: the first form is the vanilla race the others count as' % _k)
for _src, _dst in (('Compat/WhoAreYou_Base.json', 'Compat/WhoAreYou_Base.json'), ('Compat/README.txt', 'Compat/README.txt')):
    if "'SKSE/Plugins/WhoAreYou/%s': 'Core/SKSE/Plugins/WhoAreYou/%s'" % (_src, _dst) not in open(
            os.path.join(ROOT, 'Tools', 'package.py'), encoding='utf-8').read():
        fail('Stage 9: package.py must ship %s' % _src)
# 3. the perks: the vanilla forms OR the kind (nothing vanilla needs the DLL), daedra summons by the kind only
def _has(conds, func, p1):
    return any(cd[0] == bonuses.F[func] and cd[1] == p1 for cd in conds)
for _name, _conds, _k in (('SPIDERS', bonuses.SPIDERS, 'spider'), ('WOLVES', bonuses.WOLVES, 'wolf'),
                          ('BEARS', bonuses.BEARS, 'bear'), ('FALMER', bonuses.FALMER, 'falmer'),
                          ('WEREWOLVES', bonuses.WEREWOLVES, 'werewolf'), ('SMALL_ANIMALS', bonuses.SMALL_ANIMALS, 'small_animal'),
                          ('FALMER_POISON', bonuses.FALMER_POISON, 'falmer_poison'),
                          ('SPIDER_VENOM', bonuses.SPIDER_VENOM, 'spider_venom'),
                          ('DRAGON_BREATH', bonuses.DRAGON_BREATH, 'dragon_breath')):
    if not _has(_conds, 'HasKeyword', bonuses.KIND_KEYWORD[_k]) or [cd[4] for cd in _conds] != [True] * (len(_conds) - 1) + [False] \
       or len(_conds) < 2:
        fail('Stage 9: %s must be "the vanilla forms OR the %s kind"' % (_name, _k))
if bonuses.SUMMON_DAEDRA != [bonuses.c('SpellHasKeyword', 'WAY_SummonDaedra')] \
   or not _has(bonuses.SUMMON_UNDEAD, 'SpellHasKeyword', 'MagicSummonUndead') \
   or not _has(bonuses.SUMMON_UNDEAD, 'SpellHasKeyword', 'WAY_SummonUndead') \
   or not _has(bonuses.MAGELIGHT, 'GetIsID', 'Magelight') or not _has(bonuses.MAGELIGHT, 'SpellHasKeyword', 'WAY_ThrownLight'):
    fail('Stage 9: daedra summons by the kind; undead summons and Magelight by vanilla OR the kind')
if bonuses.CAST_KEYWORDS[3] != 'WAY_SummonDaedra' or ('keyword_cast', bv('good_scamps_for_chores.b_cast'), 'WAY_SummonDaedra') not in \
        bonuses.CHAIN_PERKS[('good_scamps_for_chores', 'b')][4]:
    fail('Stage 9: Scamps for chores casts daedra summons 10% faster by the kind (4th cast keyword: old saves)')
# 4. the scripts
if ap.get('KindRaces') != [sk_id_all[r] for r, _k in bonuses.KIND_RACES] \
   or ap.get('KindKeywords') != [by_edid[bonuses.KIND_KEYWORD[k]].formid for _r, k in bonuses.KIND_RACES] \
   or ap.get('SummonDaedraKind') != by_edid['WAY_SummonDaedra'].formid:
    fail('Stage 9: WAY_PlayerAlias.KindRaces / KindKeywords / SummonDaedraKind')
_m = _body(alias_src, 'Matches(Actor a, Form f)')
if 'KindRaces.Find(r)' not in _m or 'a.HasKeyword(KindKeywords[k])' not in _m:
    fail('Stage 9: Matches must count the same kind of race from the DLC and other mods')
if 'fx.HasKeyword(SummonDaedraKind)' not in _body(alias_src, 'SummonsDaedra(Spell sp)') \
   or 'WAY_Native.PeopleRace(r)' not in _body(alias_src, 'PersuasionWith(Actor who)'):
    fail('Stage 9: the haunted house by the daedra-summon kind; persuasion by the people race')
if 'WAY_Native.PeopleRace(mine)' not in open(os.path.join(psc_dir, 'WAY_Creator.psc'), encoding='utf-8').read():
    fail('Stage 9: How? (PlayerTreeRace) counts a recognized race as its vanilla race')
if gc.get('BanishKind') != by_edid['WAY_Banish'].formid or 'fx.HasKeyword(BanishKind)' not in _gcsrc:
    fail('Stage 9: WAY_GoodChains.BanishKind: any banishing effect counts')
if au.get('FleeingAnimalKind') != by_edid['WAY_KindFleeingAnimal'].formid or 'a.HasKeyword(FleeingAnimalKind)' not in _ca_src:
    fail('Stage 9: WAY_ChainAuras.FleeingAnimalKind: Foxy helps with any animal of those kinds')
for _n in ('string Function CompatSummary() global native', 'Race Function PeopleRace(Race r) global native'):
    if _n not in native_src:
        fail('Stage 9: WAY_Native.psc must declare %s' % _n)
if 'compat::Apply();' not in cpp_src.split('case SKSE::MessagingInterface::kDataLoaded:')[1].split('break;')[0] \
   or 'compat::RegisterPapyrus(a_vm);' not in cpp_src or 'src/compat.cpp' not in open(
        os.path.join(ROOT, 'Plugin', 'CMakeLists.txt'), encoding='utf-8').read():
    fail('Stage 9: the DLL tags at kDataLoaded and registers CompatSummary / PeopleRace')
for _n in ('WAY_Native.CompatSummary()', '0x0322B1, "Dragonborn.esm"', '0x0145C5, "Dragonborn.esm"',
           '0x015124, "Dawnguard.esm"', '0x033C66, "Dragonborn.esm"'):
    if _n not in mcm_src:
        fail('Stage 9: Testing page: %s' % _n)
# 5. the race rules (a mirror of compat.cpp TagRaces) on Skyrim and the DLC: what they must and must not find
def _rule_races():
    _out = {}
    for _fn in ('Skyrim.esm', 'Dawnguard.esm', 'Dragonborn.esm'):
        _pl = Plugin(os.path.join(r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data', _fn), types={'RACE'})
        for _r in _pl.records:
            _kw = _r.get('KWDA')
            _kws = set(struct.unpack('<%dI' % (len(_kw) // 4), _kw)) if _kw else set()
            _subs = _r.subs
            _sk = [d.rstrip(bytes(1)).decode('cp1252').lower().replace(chr(92), '/') for i, (s, d) in enumerate(_subs)
                   if s == 'ANAM' and i and _subs[i - 1][0] in ('MNAM', 'FNAM')]
            _sk = [x[7:] if x.startswith('meshes/') else x for x in _sk]
            for _k, _ru in bonuses.COMPAT.items():
                if not (_ru.get('skeletons') or _ru.get('words')):
                    continue
                if _ru.get('skeletons') and not any(x.startswith(s) for x in _sk for s in _ru['skeletons']):
                    continue
                if _ru.get('words') and not any(w.lower() in _r.edid.lower() for w in _ru['words']):
                    continue
                if any(sk_id_all[x] in _kws for x in _ru.get('skip', [])) or not all(sk_id_all[x] in _kws for x in _ru.get('need', [])):
                    continue
                _out.setdefault(_k, set()).add(_r.edid)
    return _out
_rr = _rule_races()
for _k, _e in (('werewolf', 'DLC2WerebearBeastRace'), ('falmer', 'FalmerFrozenVampRace'), ('spider', 'DLC2ExpSpiderBaseRace'),
               ('nord', 'DLC1NordRace'), ('nord', 'NordRaceAstrid'), ('small_animal', 'DLC2MudcrabSolstheimRace'),
               ('small_animal', 'DLC1HuskyBareRace'), ('wolf', 'WolfRace'), ('bear', 'BearSnowRace')):
    if _e not in _rr.get(_k, set()):
        fail('Stage 9: the %s rule should find %s' % (_k, _e))
for _k, _e in (('wolf', 'DLC1DeathHoundRace'), ('wolf', 'FoxRace'), ('spider', 'DwarvenSpiderRace'),
               ('falmer', 'ChaurusRace'), ('nord', 'DLC2RieklingRace')):
    if _e in _rr.get(_k, set()):
        fail('Stage 9: the %s rule must not find %s' % (_k, _e))

# ---- 0.38.2: the Conquered hits (Burning Sun, fleeing, the Falmer) only react to enemies -------------------------------
_ch = re.search(r'Function ConquerHit\(Actor target\)(.*?)EndFunction', open(os.path.join(ROOT, 'Source', 'Scripts',
                'WAY_PlayerAlias.psc'), encoding='cp1252').read(), re.S).group(1)
_g = _ch.find('target.IsPlayerTeammate() || !target.IsHostileToActor(PlayerRef)')
if _g < 0 or _g > _ch.find('Conquered('):
    fail('0.38.2: ConquerHit must skip followers and anyone not hostile before any Conquered part')

# ---- 0.38.4: Namira's feed setting is on the Your Story page, not the Good moments page -----------------------------
_mcm = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_MCM.psc'), encoding='cp1252').read()
_good = re.search(r'Function AddGoodPage\(bool testing\)(.*?)EndFunction', _mcm, re.S).group(1)
_story = re.search(r'\n\tAddFears\(\)\n(.*?)AddHeaderOption\("The creator ", 0\)', _mcm, re.S)
if 'namiraWithId' in _good or 'namiraKeyId' in _good:
    fail('0.38.4: the Namira feed rows belong on the Your Story page, not the Good moments page')
if not _story or 'AddNamiraSettings(' not in _story.group(1):
    fail('0.38.4: the Your Story page must show AddNamiraSettings after the fears')

# ---- 0.38.5: Skyrim sees at most 511 global functions in one script (a 9-bit count); past that it keeps count % 512
# and every other call returns 0 (0.38.0 to 0.38.4: WAY_Balance had 554, and the family bonuses showed +0).
import glob as _glob
for _pex_src in _glob.glob(os.path.join(ROOT, 'Source', 'Scripts', '*.psc')):
    _txt = open(_pex_src, encoding='cp1252').read()
    _nglobal = len(re.findall(r'^[^;\n]*\bFunction\s+\w+\s*\([^)\n]*\)[^;\n]*\bglobal\b', _txt, re.M | re.I))
    _nmember = len(re.findall(r'^[^;\n]*\bFunction\s+\w+\s*\(', _txt, re.M | re.I)) - _nglobal
    if _nglobal > 400 or _nmember > 400:
        fail('0.38.5: %s has %d global and %d other functions; Skyrim drops them past 511 (keep under 400)'
             % (os.path.basename(_pex_src), _nglobal, _nmember))

# ---- 1.0: every option is whole (the MCM would otherwise tell players "the rest arrive in a later version") ------
_unfinished = [o['id'] for _l in data['lists'].values() for o in _l if o.get('status') not in ('all', 'nothing')]
if _unfinished:
    fail('1.0: options not marked whole (status): %s' % ', '.join(_unfinished[:10]))
for _o in (o for _l in data['lists'].values() for o in _l):
    if 'drawn 15%' in _o['desc'] or 'drain 10% more' in _o['desc']:
        fail('1.0: %s still promises something that isn\'t built' % _o['id'])

# ---- 1.0.1: wording that was behind what the abilities do stays gone (creator, perk pop-ups, WAY_Balance's copy) ----
_stale = ['wearing full iron', 'speech exp', 'movement penalty', 'Armor you smith weighs', '1.5 times as strong',
          'running costs 5x', '10% farther', 'both movement and attack', 'also applies thorns', '5x the Speech',
          'summon double', 'Bone-ship', 'easier to break', 'plague']
_shown = [(_o['id'], _o['desc']) for _l in data['lists'].values() for _o in _l]
_shown += [(_k, _t) for _k, _pair in bonuses.CHAIN_CHOICES.items() for _t in _pair]
_shown += [('WAY_Balance.psc', open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_Balance.psc'), encoding='cp1252').read())]
_shown += [(r.edid, (r.get('DESC') or b'').decode('cp1252')) for r in by_edid.values() if r.type == 'MESG']
for _id, _t in _shown:
    for _w in _stale:
        if _w in _t:
            fail('1.0.1: %s still has the old wording "%s"' % (_id, _w))
_pk = by_edid.get('WAY_FxPerk_good_pockets_and_pouches')
if not _pk or struct.pack('<I', _pk.formid) not in by_edid['WAY_Ab_good_pockets_and_pouches'].all('EFID'):
    fail('1.0.1: the Pockets starting bonus lacks its Active Effects text')

# ---- 1.0.2: Reading the dragon tongue's starting bonus, Speech experience for a Word of Power ---------------------
_au2 = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_ChainAuras.psc'), encoding='utf-8').read()
_gc2 = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_GoodChains.psc'), encoding='utf-8').read()
_mcm2 = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_MCM.psc'), encoding='utf-8').read()
_tk = 'good_reading_the_dragon_tongue'
if _tk not in [c[0] for c in bonuses.GOOD_CHAINS]:
    fail('1.0.2: HasMoment needs the dragon tongue\'s chain')
_lw = _body(_au2, 'LearnedWord()')
if not (0 <= _lw.find('Reacts("tongueA")') < _lw.find('pct = AuraWordXpPct') < _lw.find('ElseIf Chains().HasMoment("%s")' % _tk)
        < _lw.find('WAY_Balance.%s__word_xp()' % _tk) < _lw.find('GiveSkillXP(')):
    fail('1.0.2: LearnedWord: the first perk\'s number replaces the starting bonus\'s')
if 'LearnedWord()' not in _au2.split('Event OnTrackedStatsEvent(')[1].split('EndEvent')[0]:
    fail('1.0.2: a learned Word of Power must reach LearnedWord')
# the two scripts share the alias, so either one can switch the event off for both
if 'If tongueA || chains.HasMoment("%s")' % _tk not in _body(_au2, 'Refresh()'):
    fail('1.0.2: WAY_ChainAuras must keep the statistics event for the starting bonus')
if not re.search(r'If !HasMoment\("%s"\)[^\n]*\n\s*UnregisterForTrackedStatsEvent\(\)' % _tk, _body(_gc2, 'Register()')):
    fail('1.0.2: WAY_GoodChains must not switch the statistics event off while the moment needs it')
if not (0 <= _body(_gc2, 'Start(int i)').find('stage[i] = 1') < _body(_gc2, 'Start(int i)').find('Auras().Refresh()')):
    fail('1.0.2: a story just written must switch the word wall listener on')
if 'stage[i] > 0' not in _body(_gc2, 'HasMoment(string momentKey)'):
    fail('1.0.2: HasMoment reads the chain\'s stage (0 after a Reset)')
_bal2 = open(os.path.join(ROOT, 'Source', 'Scripts', 'WAY_Balance.psc'), encoding='cp1252').read()
if 'return %d' % bv(_tk + '.word_xp') not in _body(_bal2, _tk + '__word_xp()') or bonuses.AURA_NUM['WordXpPct'] != 5 * bv(_tk + '.word_xp'):
    fail('1.0.2: the starting bonus is in WAY_Balance, and the first perk gives 5x as much (the design)')
if ('gives you %d%% of a Speech level' % bv(_tk + '.word_xp')) not in find(everything, _tk)['desc']:
    fail('1.0.2: the creator must name the Speech experience')
for _n in ('wordTestId = AddTextOption(', 'pendingWordTest = true', 'story.TestWord()'):
    if _n not in _mcm2:
        fail('1.0.2: the Testing row for a Word of Power: missing %s' % _n)

if problems:
    print('\nPROBLEMS:')
    for p in problems:
        print(' -', p)
    sys.exit(1)
print('all checks passed')

