"""Runs the compiled scripts (.pex) outside the game and checks how much stress each situation removes.

    py -I tools/simulate.py ["<FOMOD package folder>"]

A small Papyrus interpreter: it executes the real compiled instructions, with stand-ins for the game, Glad You're
Here and OStim. Two scripts running at once are modelled by switching between them at every call to the game.
Exits with 1 if any check fails.
"""
import os, struct, sys

OPS = [('nop',0),('iadd',3),('fadd',3),('isub',3),('fsub',3),('imul',3),('fmul',3),('idiv',3),('fdiv',3),('imod',3),
       ('not',2),('ineg',2),('fneg',2),('assign',2),('cast',2),('cmp_eq',3),('cmp_lt',3),('cmp_le',3),('cmp_gt',3),
       ('cmp_ge',3),('jmp',1),('jmpt',2),('jmpf',2),('callmethod',3),('callparent',2),('callstatic',3),('return',1),
       ('strcat',3),('propget',3),('propset',3),('array_create',2),('array_length',2),('array_get',3),('array_set',3),
       ('array_find',4),('array_rfind',4)]
VARARG = {'callmethod', 'callparent', 'callstatic'}


class Id(str):
    pass


def read_pex(path):
    """-> {function name (lower case): (params, locals, code)} for the script's empty state"""
    b = open(path, 'rb').read(); pos = 0

    def u(fmt):
        nonlocal pos
        v = struct.unpack_from('>' + fmt, b, pos)[0]; pos += struct.calcsize(fmt); return v

    def text():
        nonlocal pos
        n = u('H'); pos += n; return b[pos - n:pos].decode('utf-8')
    assert u('I') == 0xFA57C0DE
    pos = 16
    for _ in range(3): text()
    strings = [text() for _ in range(u('H'))]
    s = lambda: strings[u('H')]

    def value():
        t = u('B')
        return [lambda: None, lambda: Id(s()), s, lambda: u('i'), lambda: u('f'), lambda: bool(u('B'))][t]()

    def function():
        nonlocal pos
        s(); s(); pos += 5                                  # return type, doc string, user flags, flags
        params = [(s(), s()) for _ in range(u('H'))]
        local = [(s(), s()) for _ in range(u('H'))]
        code = []
        for _ in range(u('H')):
            op, n = OPS[u('B')]
            args = [value() for _ in range(n)]
            code.append((op, args, [value() for _ in range(value())] if op in VARARG else []))
        return params, local, code
    if u('B'):                                              # debug info
        pos += 8
        for _ in range(u('H')):
            pos += 7; n = u('H'); pos += 2 * n
    for _ in range(u('H')): pos += 3                        # user flags
    assert u('H') == 1
    s(); pos += 4; s(); s(); pos += 4; s()                  # name, size, parent, doc string, flags, auto state
    for _ in range(u('H')): s(); s(); pos += 4; value()     # variables
    assert u('H') == 0, 'properties are not supported'
    out = {}
    for _ in range(u('H')):
        s()
        for _ in range(u('H')):
            name = s().lower(); out[name] = function()
    assert pos == len(b), 'did not read the whole file'
    return out


class Obj:
    """a game object; kinds are the Papyrus types it can be cast to"""
    def __init__(self, name, *kinds, **attrs):
        self.name, self.kinds = name, {k.lower() for k in kinds} | {'form'}
        self.__dict__.update(attrs)


class World:
    def __init__(self, stress, enabled=1.0, stress_mod=True):
        self.player_base = Obj('playerbase', 'ActorBase', text='Little Kid', voice=None, height=0.7)   # must not matter
        self.player = Obj('player', 'Actor', child=False, rank=0, base=self.player_base, race=race())
        self.female_child, self.male_child = Obj('FemaleChild', 'VoiceType'), Obj('MaleChild', 'VoiceType')
        self.total = Obj('Stress_Total', 'GlobalVariable', value=float(stress))
        self.enabled = Obj('Stress_Enabled', 'GlobalVariable', value=enabled)
        self.family = Obj('family', 'Quest', 'WW42HugFollowerScript', ret=2)
        self.follower = Obj('follower', 'Quest', 'WW42HugFollowerScript', ret=2)
        self.forms = {(0x21AF77, 'ImGladYoureHere.esp'): self.family,
                      (0x13AE9, 'Skyrim.esm'): self.female_child, (0x13AE8, 'Skyrim.esm'): self.male_child}
        if stress_mod:
            self.forms.update({(0x801, 'Stress and Fear.esp'): self.total, (0x8A5, 'Stress and Fear.esp'): self.enabled})
        self.actors, self.actions, self.messages, self.events, self.ended = [], [], [], {}, False

    def static(self, cls, fn, a):
        key = (cls + '.' + fn).lower()
        if key == 'game.getplayer': return self.player
        if key == 'game.getformfromfile': return self.forms.get((a[0], a[1]))
        if key == 'utility.wait': return None
        if key == 'debug.notification': self.messages.append(a[0]); return None
        if key == 'stringutil.find': return a[0].lower().find(a[1].lower(), a[2])
        if key == 'miscutil.getraceeditorid': return a[0].edid
        if key == 'othread.getactors': return list(self.actors)
        if key == 'othread.getactor':
            return self.actors[a[1]] if not self.ended and 0 <= a[1] < len(self.actors) else None
        if key == 'ometadata.getactionactor': return self.actions[a[1]][0]
        if key == 'ometadata.getactiontarget': return self.actions[a[1]][1]
        if key == 'ometadata.findactionsuperloadcsvv2':
            assert len(a) == 25
            assert not any(v for i, v in enumerate(a) if i not in (0, 6, 9, 10, 12)), 'unexpected filter'
            split = lambda v: [x for x in v.split(',') if x]
            for n, (actor, target, tags) in enumerate(self.actions):
                if int(a[6]) in (actor, target) and all(t in tags for t in split(a[10])) \
                        and (not a[9] or any(t in tags for t in split(a[9]))) \
                        and not any(t in tags for t in split(a[12])): return n
            return -1
        raise AssertionError('unknown call ' + key)

    def method(self, o, fn, a):
        fn = fn.lower()
        if fn == 'getvalue': return o.value
        if fn == 'setvalue': o.value = float(a[0]); return None
        if fn == 'mod': o.value += a[0]; return o.value      # one step: the game runs these one at a time
        if fn == 'ischild': return o.child
        if fn == 'getrace': return o.race
        if fn == 'ischildrace': return o.child
        if fn in ('getname', 'getdisplayname'): return o.base.text if 'actor' in o.kinds else o.text
        if fn == 'getheight': return o.height
        if fn == 'getvoicetype': return {'FemaleChild': self.female_child, 'MaleChild': self.male_child}.get(o.voice, o.voice)
        if fn == 'getrelationshiprank': assert a[0] is self.player; return o.rank
        if fn in ('getactorbase', 'getleveledactorbase'): return o.base
        raise AssertionError('unknown method ' + fn)


def cast(v, typ):
    typ = typ.lower()
    if typ == 'bool': return bool(v)
    if typ == 'int': return int(v or 0)
    if typ == 'float': return float(v or 0)
    if typ == 'string': return str(v)
    return v if isinstance(v, Obj) and typ in v.kinds else None


def run(w, script, name, args):
    """a generator that pauses at every call out to the game, so two events can be interleaved"""
    params, local, code = script[name.lower()]
    assert len(params) == len(args), name + ' takes %d arguments' % len(params)
    types = {n.lower(): t for n, t in params + local}
    zero = {'int': 0, 'float': 0.0, 'bool': False, 'string': ''}
    v = {n.lower(): zero.get(t.lower()) for n, t in local}
    v.update({n.lower(): a for (n, _), a in zip(params, args)})
    get = lambda x: v[x.lower()] if isinstance(x, Id) else x

    def put(x, val):
        v[x.lower()] = val
    pc = 0
    while pc < len(code):
        op, a, extra = code[pc]
        if op == 'jmp': pc += a[0]; continue
        if op in ('jmpt', 'jmpf'):
            pc += a[1] if bool(get(a[0])) == (op == 'jmpt') else 1; continue
        if op == 'return': return get(a[0])
        if op == 'nop': pass
        elif op == 'assign': put(a[0], get(a[1]))
        elif op == 'cast': put(a[0], cast(get(a[1]), types[a[0].lower()]))
        elif op == 'not': put(a[0], not get(a[1]))
        elif op in ('ineg', 'fneg'): put(a[0], -get(a[1]))
        elif op == 'cmp_eq':
            x, y = get(a[1]), get(a[2]); put(a[0], x is y if isinstance(x, Obj) or isinstance(y, Obj) else x == y)
        elif op.startswith('cmp_'):
            x, y = get(a[1]), get(a[2]); put(a[0], {'lt': x < y, 'le': x <= y, 'gt': x > y, 'ge': x >= y}[op[4:]])
        elif op in ('iadd', 'fadd'): put(a[0], get(a[1]) + get(a[2]))
        elif op in ('isub', 'fsub'): put(a[0], get(a[1]) - get(a[2]))
        elif op == 'array_length': put(a[0], len(get(a[1]) or []))
        elif op == 'array_get': put(a[0], get(a[1])[get(a[2])])
        elif op == 'propget':
            assert a[0].lower() == 'retperformedanimation'; yield; put(a[2], get(a[1]).ret)
        elif op == 'callstatic':
            yield; put(a[2], w.static(a[0], a[1], [get(x) for x in extra]))
        elif op == 'callmethod':
            vals = [get(x) for x in extra]
            if a[1].lower() == 'self':
                if a[0].lower() == 'registerformodevent': w.events[vals[0]] = vals[1]
                else: put(a[2], (yield from run(w, script, a[0], vals)))
            else:
                target = get(a[1]); assert target is not None, 'call on None: ' + a[0]
                yield; put(a[2], w.method(target, a[0], vals))
        else: raise AssertionError('unsupported instruction ' + op)
        pc += 1


def play(*jobs):
    """run the events together, one step each in turn"""
    jobs = list(jobs)
    while jobs:
        for j in list(jobs):
            try: next(j)
            except StopIteration: jobs.remove(j)


fails = total = 0


def check(what, got, want):
    global fails, total
    total += 1
    if got != want: fails += 1
    print('%s %s%s' % ('PASS' if got == want else 'FAIL', what, '' if got == want else ': got %r, expected %r' % (got, want)))


def race(edid='NordRace', text='Nord', child=False):
    return Obj('race', 'Race', edid=edid, text=text, child=child)


def person(rank=0, child=False, name='Ysolda', voice=None, height=1.0, of=None):
    base = Obj('base', 'ActorBase', text=name, voice=voice, height=height)
    return Obj('npc', 'Actor', child=child, rank=rank, base=base, race=of or race())


VAG, ANAL = {'sexual', 'intercourse', 'vaginalpenetration'}, {'sexual', 'intercourse', 'analpenetration'}
ORAL, HAND, NIPPLE, KISS = {'sexual', 'oral'}, {'sexual'}, {'sexual', 'oral', 'nipplestimulation'}, set()


def main(package):
    gyh = read_pex(os.path.join(package, 'GladYoureHere', 'Scripts', 'MoreStressGone_GYHScript.pex'))
    ost = read_pex(os.path.join(package, 'OStim', 'Scripts', 'MoreStressGone_OStimScript.pex'))
    for ev in ('OnInit', 'OnPlayerLoadGame'):
        w = World(0); play(run(w, gyh, ev, [])); check('hug patch registers in ' + ev, w.events, {'GYH_OnHugActor': 'OnGYHHug'})
        w = World(0); play(run(w, ost, ev, []))
        check('OStim patch registers in ' + ev, w.events, {'ostim_orgasm': 'OnOStimOrgasm', 'FMR_Conception': 'OnFMRConception'})

    def hug(start, who, family=False, ret=2, **kw):
        w = World(start, **kw); q = w.family if family else w.follower; q.ret = ret
        play(run(w, gyh, 'OnGYHHug', [q, who])); return w.total.value, len(w.messages)
    check('hug: your child -25', hug(80, person(child=True), True), (55, 1))
    check('hug: spouse -18', hug(80, person(4), True), (62, 1))
    check('hug: lover outside the family quest -18', hug(80, person(4)), (62, 1))
    for rank, n in ((3, 10), (2, 10), (1, 5), (0, 5), (-4, 5)):
        check('hug: relationship rank %d -%d' % (rank, n), hug(80, person(rank)), (80 - n, 1))
    check("hug: someone else's child -5", hug(80, person(child=True)), (75, 1))
    check('hug: animations off (-1) still counts', hug(80, person(), ret=-1), (75, 1))
    check('hug: refused or busy in a scene (-2) does nothing', hug(80, person(), ret=-2), (80, 0))
    check('hug: stress 150 counts from 100', hug(150, person(4), True), (82, 1))
    check('hug: never below 0', hug(3, person()), (0, 1))
    check('hug: no message at 0', hug(0, person()), (0, 0))
    check('hug: no message with stress switched off', hug(50, person(), enabled=0.0), (45, 0))
    check('hug: Stress and Fear missing', hug(50, person(), stress_mod=False), (50, 0))

    def scene(start, partners, actions, pos=0, ended=False, who=None, **kw):
        w = World(start, **kw); w.actors = list(partners); w.actors.insert(pos, w.player); w.actions = actions; w.ended = ended
        play(run(w, ost, 'OnOStimOrgasm', ['ostim_orgasm', 'scene', float(pos), who or w.player])); return w.total.value, len(w.messages)
    for label, tags, n in (('vaginal', VAG, 20), ('anal', ANAL, 15), ('oral', ORAL, 10), ('manual', HAND, 5), ('nipple', NIPPLE, 5)):
        for rank, bonus in ((0, 0), (1, 0), (2, 5), (3, 5), (4, 10)):
            for pos in (0, 1):
                check('OStim: %s, partner rank %d, player position %d: -%d' % (label, rank, pos, n + bonus),
                      scene(80, [person(rank)], [(0, 1, tags)], pos), (80 - n - bonus, 1))
    check('OStim: highest act counts', scene(80, [person()], [(0, 1, KISS), (1, 0, ORAL), (0, 1, VAG)]), (60, 1))
    check('OStim: acts between others do not count', scene(80, [person(), person()], [(1, 2, VAG), (0, 1, HAND)]), (75, 1))
    check('OStim: group bonus is from the partner in the act', scene(80, [person(4), person(0)], [(0, 2, VAG)]), (60, 1))
    check('OStim: solo -5', scene(80, [], [(0, 0, HAND)]), (75, 1))
    check('OStim: only kissing -5, no bonus', scene(80, [person(4)], [(0, 1, KISS)]), (75, 1))
    check('OStim: partner climax does nothing', scene(80, [person()], [(0, 1, VAG)], who=person()), (80, 0))
    check('OStim: nothing if a child is in the scene', scene(80, [person(), person(child=True)], [(0, 1, VAG)]), (80, 0))
    check('OStim: bonus kept if the scene ends right then', scene(80, [person(4)], [(0, 1, VAG)], ended=True), (50, 1))
    check('OStim: stress 150 counts from 100', scene(150, [person(4)], [(0, 1, VAG)]), (70, 1))
    check('OStim: Stress and Fear missing', scene(50, [person()], [(0, 1, VAG)], stress_mod=False), (50, 0))

    kids = {'child flag': person(child=True), 'child race flag': person(of=race(child=True)),
            'FemaleChild voice': person(voice='FemaleChild'), 'MaleChild voice': person(voice='MaleChild'),
            'race EditorID': person(of=race('zzzLaMChickRace', 'Nord')), 'race name': person(of=race('XRace', 'Nord Child')),
            'name': person(name='Orphan Girl'), "FMR's grown son": person(name="Player's Nord Bard son"), "FMR's grown daughter": person(name="Player's Nord Bard daughter"),
            'height 0.86': person(height=0.86), 'short Riekling child': person(name='Cute Riekling Kid', height=0.8)}
    for why, kid in kids.items():
        check('OStim: nothing with a child in the scene (%s)' % why, scene(80, [person(4), kid], [(0, 1, VAG)]), (80, 0))
        for pair in ((0, 1), (1, 0)):
            w = World(80); two = (w.player, kid)
            play(run(w, ost, 'OnFMRConception', [two[pair[0]], two[pair[1]], 1]))
            check('conception: nothing with a child (%s), %s' % (why, 'child is the ' + ('father' if pair == (0, 1) else 'mother')), w.total.value, 80)
    for who, p in (('0.88 tall', person(height=0.88)), ('Cute Riekling, 0.80', person(name='Cute Riekling', height=0.8)),
                   ("J'zargo, 0.85", person(name="J'zargo", height=0.85)), ('Jason', person(name='Jason')), ('no race', person())):
        if who == 'no race': p.race = None
        check('OStim: adult (%s) counts' % who, scene(80, [p], [(0, 1, VAG)]), (60, 1))

    def conceive(start, mother, father, **kw):
        w = World(start, **kw); pick = {'player': w.player, 'base': w.player_base, 'npc': person(), None: None}
        play(run(w, ost, 'OnFMRConception', [pick[mother], pick[father], 3])); return w.total.value, len(w.messages)
    for m, f in (('player', 'npc'), ('player', None), ('npc', 'player'), ('npc', 'base')):
        check('conception: mother %s, father %s: -40' % (m, f), conceive(80, m, f), (40, 1))
    check('conception: not involving you', conceive(80, 'npc', 'npc'), (80, 0))
    check('conception: unknown father, not involving you', conceive(80, 'npc', None), (80, 0))
    check('conception: never below 0', conceive(30, 'player', 'npc'), (0, 1))
    check('conception: stress 150 counts from 100', conceive(150, 'player', 'npc'), (60, 1))

    lost = []
    for delay in range(60):                                 # every overlap of a climax and a conception
        w = World(90); npc = person(4); w.actors = [w.player, npc]; w.actions = [(0, 1, VAG)]
        def late(job, n=delay):
            for _ in range(n): yield
            yield from job
        play(run(w, ost, 'OnOStimOrgasm', ['ostim_orgasm', 'scene', 0.0, w.player]), late(run(w, ost, 'OnFMRConception', [npc, w.player, 3])))
        if w.total.value != 20: lost.append((delay, w.total.value))
    check('climax and conception at the same moment: both count (30 + 40)', lost, [])

    print('ALL %d CHECKS PASSED' % total if not fails else '%d OF %d CHECKS FAILED' % (fails, total))
    sys.exit(bool(fails))


here = os.path.dirname(os.path.abspath(__file__))
main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'FOMOD', 'More Stress Gone FOMOD'))
