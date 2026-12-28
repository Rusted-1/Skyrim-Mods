"""Build SKSE/Plugins/WhoAreYou/options.json from the draw.io design.

Usage:  py -I Tools/build_options.py "<design>.drawio"

Option text comes straight from the diagram, so re-run this after editing the design.
Short menu titles and chain requirements are set by hand below (keyed by draw.io cell id).
"""
import sys, re, html, json, os
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('WAY_OPTIONS_OUT') or os.path.join(HERE, '..', 'SKSE', 'Plugins', 'WhoAreYou', 'options.json')
# (WAY_OPTIONS_OUT: Tools/check_balance.py's probe build writes elsewhere)

root = ET.parse(sys.argv[1]).getroot()
cells = {c.get('id'): c for c in root.iter('mxCell')}
# Stage 8 (0.36.0): Rusted-1's Thalmor fear box, from the picture he sent on 2026-12-06 (not in the diagram file);
# TEXT_FIXES has the spelling-fixed version.
cells['WAY_thalmor'] = {'value': 'You were interrogated by the thalmor, there methods put the dragon cults to shame '
                        'as they hurt you in ways that not even you soul will forget. Take 20% more damage from the '
                        'thalmore and move 5% slower when fighting them'}

def txt(cid):
    v = cells[cid].get('value') or ''
    v = re.sub(r'<br\s*/?>|</div>|</p>|</li>', ' ', v)
    v = re.sub(r'<[^>]+>', '', v)
    v = html.unescape(v).replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', v).strip()

def body(cid, name):
    """Text with the leading name ("Dragon-", "Akatosh - ") removed."""
    t = txt(cid)
    if t.lower().startswith(name.lower()):
        t = t[len(name):].lstrip(' -:')
    return t[:1].upper() + t[1:]

CHUNK_CHARS = 180  # max characters per text slot in the details pop-up (renamed carrier reference)
CHUNK_SLOTS = 4    # text slots WAY_Text1..4 in WhoAreYou.esp (see build_plugins.TEXT_ALIASES)

def tidy(t):
    """Start with a capital letter and end with punctuation."""
    t = re.sub(r'\+ (?=\d)', '+', t.strip())  # "+ 3%" -> "+3%"
    if t:
        t = t[:1].upper() + t[1:]
        if t[-1] not in '.!?)"':
            t += '.'
    return t

def wrap(text, width=CHUNK_CHARS):
    """Split at word boundaries into pieces of at most `width` characters.
    Done here, NOT in Papyrus: Papyrus keeps one shared, case-insensitive copy of every string, so
    splitting text into single words in-game picks up other scripts' capitals ("body" -> "BODY").
    Whole pieces are safe."""
    lines, cur = [], ''
    for w in text.split(' '):
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= width:
            cur += ' ' + w
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')

def opt(prefix, cid, name, group='', requires='', kind='', effects=None, strip_name=True):
    o = {'id': prefix + '_' + slug(name), 'name': name,
         'desc': body(cid, name) if strip_name else txt(cid)}
    if group: o['group'] = group
    if requires: o['requires'] = requires
    if kind: o['kind'] = kind
    o['effects'] = (effects or []) + ABILITY_EFFECTS.get(o['id'], [])
    o['status'] = bonuses.status(o['id'])
    return o

C = 'oLCUVczdq3yVoXKRW1s0-'
WAY = 'WhoAreYou.esp'

# ---- bonuses: Tools/bonuses.py says which option gets which ability; formids.json holds their IDs
sys.path.insert(0, HERE)
import bonuses, formids
from balance import T
IDS = formids.load()
def form(edid): return '__formData|%s|0x%X' % (WAY, formids.get(IDS, edid))
ABILITY_EFFECTS = {}   # option id -> effects for options.json
for edid, name, effs, oid, kind in bonuses.all_abilities():
    e = {'type': 'spell', 'form': form(edid)}
    if kind == 'race':     # magnitude = base + generation bonus of every pick of this race (set in game)
        e.update(scale='family', base=bonuses.RACE_BASE, unit=bonuses.RACE_UNIT.get(oid, '%'))
    elif kind == 'parent': # only when a PARENT pick is this race
        e['when'] = 'parent'
    ABILITY_EFFECTS.setdefault(oid, []).append(e)

# Step 3: script bonuses (bonuses.SCRIPTS) -> "type": "script" entries the creator hands to
# WAY_PlayerAlias, plus the hidden helper abilities some of them need ("hidden": not listed in the MCM).
DATA = r'D:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data'
_SK_IDS = None
def skyrim_form(edid):
    global _SK_IDS
    if _SK_IDS is None:
        from esp import Plugin
        _SK_IDS = {r.edid: r.formid for r in Plugin(os.path.join(DATA, 'Skyrim.esm'), types={'RACE', 'SPEL'}).records}
    return '__formData|Skyrim.esm|0x%X' % _SK_IDS[edid]
skyrim_race = skyrim_form
for oid, items in bonuses.SCRIPTS.items():
    effs = ABILITY_EFFECTS.setdefault(oid, [])
    for what, value, who in items:
        e = {'type': 'script', 'what': what, 'value': float(value)}
        if who == 'family':        # like the race abilities: base + generation bonus of every pick
            e.update(scale='family', base=value)
        elif isinstance(who, str):   # 'opposite_sex', or a fear's key (Stage 3)
            e['who'] = who
        elif who:
            e['races'] = [skyrim_race(r) for r in who]
        effs.append(e)
    whats = {w for w, _, _ in items}
    if whats & bonuses.WATCHER_NEEDED or oid in bonuses.CHAIN_NEEDS_WATCHER:
        effs.append({'type': 'spell', 'form': form('WAY_AbWatcher'), 'hidden': 1})
    if 'animals_ignore' in whats:
        effs.append({'type': 'spell', 'form': form('WAY_AbKyneCalm'), 'hidden': 1})
    if 'small_animals_calm' in whats:
        effs.append({'type': 'spell', 'form': form('WAY_AbFoxyCalm'), 'hidden': 1})
# Powers and spells a choice gives (bonuses.POWERS): listed in the MCM like the abilities.
for oid, (kind, name, edid, desc) in bonuses.POWERS.items():
    ABILITY_EFFECTS.setdefault(oid, []).append({'type': 'spell', 'form': form(edid)})
# Stage 4 step 4a: the Good moments' own summoning spells and powers (bonuses.GOOD_POWERS)
for oid, (_n, _kind, name, edid, *_rest) in bonuses.GOOD_POWERS.items():
    ABILITY_EFFECTS.setdefault(oid, []).append({'type': 'spell', 'form': form(edid)})
# Vanilla spells a Good moment gives (Stage 4): the creator adds one only if you don't know it yet,
# so Reset never takes away a spell you learned yourself.
for oid, edids in bonuses.VANILLA_SPELLS.items():
    ABILITY_EFFECTS.setdefault(oid, []).extend({'type': 'spell', 'form': skyrim_form(e)} for e in edids)

bloodline = []
for n, name in [(34, 'Dragon'), (35, 'Frost Dragon'), (36, 'Dragon Priest'), (29, 'Daedroth'), (26, 'Xivilai'),
                (30, 'Spider Daedra'), (31, 'Winged Twilight'), (32, 'Golden Saint (Aureal)'),
                (33, 'Dark Seducer (Mazken)'), (13, 'Werewolf'), (18, 'Vampire Lord'), (21, 'Werebear'),
                (22, 'Lich'), (23, 'Giant'), (24, 'Hagraven'), (25, 'Troll')]:
    bloodline.append(opt('creature', C + str(n), name, group='A curious creature'))
for n, name in [(64, 'Akatosh'), (66, 'Arkay'), (65, 'Dibella'), (69, 'Julianos'), (70, 'Kynareth'),
                (71, 'Mara'), (72, 'Stendarr'), (73, 'Talos'), (74, 'Zenithar')]:
    bloodline.append(opt('divine', C + str(n), name, group='A pact with a Divine'))
for n, name in [(39, 'Azura'), (40, 'Boethiah'), (41, 'Clavicus Vile'), (42, 'Hermaeus Mora'), (43, 'Hircine'),
                (44, 'Jyggalag'), (45, 'Malacath'), (46, 'Mehrunes Dagon'), (58, 'Mephala'), (47, 'Meridia'),
                (48, 'Molag Bal'), (49, 'Namira'), (50, 'Nocturnal'), (51, 'Peryite'), (52, 'Sanguine'),
                (53, 'Sheogorath'), (59, 'Vaermina')]:
    bloodline.append(opt('daedric', C + str(n), name, group='A pact with a Daedric Prince'))

races = []
for n, name in [(83, 'Nord'), (84, 'Imperial'), (85, 'Breton'), (86, 'Redguard'), (90, 'Orsimer'),
                (88, 'Dunmer'), (89, 'Bosmer'), (87, 'Altmer'), (91, 'Khajiit'), (92, 'Argonian')]:
    o = opt('race', C + str(n), name)
    o['game_races'] = [skyrim_race(r) for r in bonuses.RACE_FORMS[name.lower()]]   # Stage 7: How? (your race)
    if name == 'Argonian':
        o['desc'] = body(C + '92', 'Argonians')
    # The race base was lowered from 3% to 2% (2026-12-05); the diagram boxes still say 3.
    fixed = re.sub(r'^(\+ ?)?3(?=%| starting)', lambda m: (m.group(1) or '') + '2', o['desc'])
    assert fixed != o['desc'], 'race text no longer starts with 3: ' + o['desc']
    o['desc'] = fixed
    races.append(o)

birth = [opt('birth', C + str(n), name, strip_name=False) for n, name in
         [(182, 'A loving home'), (184, 'A bad home'), (183, 'Born mid-battle'),
          (185, 'You fell right out'), (189, 'Born in a library')]]

homeland = [opt('home', C + str(n), name) for n, name in
            [(201, 'Skyrim'), (200, 'Cyrodiil'), (202, 'High Rock'), (209, 'Hammerfell'), (203, 'Morrowind'),
             (207, 'Summerset Isle'), (206, 'Valenwood'), (205, 'Elsweyr'), (204, 'Black Marsh')]]

youth = [opt('youth', cid, name, strip_name=False) for cid, name in [
    ('OnjeG2Sn2rh3PjOK5u1v-4', 'Market guard in training'), ('OnjeG2Sn2rh3PjOK5u1v-5', 'Minor clerk'),
    ('Pd1sWDdZK2Vdt-ngi0qj-2', 'Street thief'), ('Pd1sWDdZK2Vdt-ngi0qj-3', 'Budding alchemist'),
    ('Pd1sWDdZK2Vdt-ngi0qj-5', 'Inspired by a wizard'), ('Pd1sWDdZK2Vdt-ngi0qj-6', "A lord's helper"),
    ('Pd1sWDdZK2Vdt-ngi0qj-7', 'Saved by a healer'), ('Pd1sWDdZK2Vdt-ngi0qj-8', 'Student of the Dwemer')]]

P5 = '5PHItvnpfRrBOVcnP1FO-'; R8 = '8RKIedOXPmYjS3BF9ADe-'; Y8 = 'Y8U4D8nT9xGJ8rqg56YX-'
W6 = '6wZrKN6YzL9mPwM5yt_1-'
IQ = 'IQob2qbRkNF0-NB5EU72-'; QV = 'qVA9EFcAbevIF0wpQMtn-'; MI = 'MiGoIBO1bZZJyBfi9n5G-'; TM = 'TML42KRYBAYbpIGpdmSB-'
good = [opt('good', cid, name, requires=req, strip_name=False) for cid, name, req in [
    (R8 + '13', 'The dragon dreams', ''), (P5 + '7', 'Foxy', ''), (P5 + '39', 'The runaway atronach', ''),
    (P5 + '38', 'A werewolf best friend', ''), (P5 + '46', 'Heart and soul healing', ''),
    (R8 + '2', 'Lost in a Dwemer factory', ''), (P5 + '48', 'Kinship with the dead', ''),
    (P5 + '50', 'The lonely Khajiit ghost', ''), (Y8 + '5', 'Joining the Vigilants', ''),
    (Y8 + '13', 'East Empire sailor', ''), (P5 + '52', 'Arrow through the window', ''),
    (P5 + '56', 'The freezing Argonian', ''), (IQ + '1', 'Watching the fighters', ''),
    (IQ + '2', 'Struck by lightning', ''), (R8 + '14', 'The ingredient hunter', ''),
    (P5 + '53', 'The shooting star', ''), (P5 + '54', 'Throwing hands', ''),
    (R8 + '1', 'Rage against the dead', ''), (R8 + '15', 'One with the snow', ''), (QV + '1', 'Born to smith', ''),
    (R8 + '17', 'Reading the dragon tongue', ''), (R8 + '18', 'A vampire friend', ''),
    (QV + '2', 'Pockets and pouches', ''), (R8 + '16', 'Fire and flame', ''),
    # added in diagram Version IV(2), 2026-12-04
    (W6 + '1', 'Born to sneak', ''), (W6 + '19', 'The useful lockpick', ''),
    (W6 + '37', 'The ice cream prank', ''), (W6 + '55', 'Bending the world', ''),
    (W6 + '56', 'Scamps for chores', ''),
    # chain follow-ups: only offered when the earlier moment was picked in an earlier slot
    (P5 + '43', 'The atronach returns', 'good_the_runaway_atronach'),
    (P5 + '8', "Foxy's spirit", 'bad_foxy_passes_away'),
    (R8 + '7', 'Mechanical defenders', 'bad_the_dwemer_trap'),
    (Y8 + '7', 'Banisher of daedra', 'good_joining_the_vigilants'),
    (Y8 + '11', 'Feared by the daedra', 'good_banisher_of_daedra'),
    (Y8 + '15', 'Around the world', 'good_east_empire_sailor')]]

bad = []
for cid, name, kind, req in [
    (QV + '12', 'The bandit raid', 'fear', ''), (QV + '25', 'Captured by the Falmer', 'fear', ''),
    (QV + '3', 'Trapped in a cave', 'fear', ''), (QV + '5', 'The spider in your stomach', 'fear', ''),
    (QV + '6', 'Wolves took your sister', 'fear', ''), (QV + '7', 'The bear attack', 'fear', ''),
    (QV + '8', 'The haunted house', 'fear', ''), (IQ + '4', 'The vampire in the nursery', 'fear', ''),
    (IQ + '5', 'The werewolf rampage', 'fear', ''), (IQ + '6', 'The melted magician', 'fear', ''),
    (IQ + '7', 'Kidnapped by necromancers', 'fear', ''), (TM + '30', 'The Forsworn ambush', 'fear', ''),
    ('WAY_thalmor', 'The Thalmor interrogation', 'fear', ''),
    (MI + '3', 'Trying to breathe water', 'injury', ''), (MI + '4', "Ate the alchemist's shop", 'injury', ''),
    (MI + '5', 'The belly-flop', 'injury', ''), (MI + '6', 'Melted the forge', 'injury', ''),
    (MI + '7', 'Allergic to the sun', 'injury', ''), (TM + '1', "Can't swim", 'injury', ''),
    (TM + '2', 'A weak stomach', 'injury', ''), (TM + '4', 'The Fus mishap', 'injury', ''),
    (QV + '32', 'Down the stairs', 'injury', ''), (QV + '33', 'The snapped bowstring', 'injury', ''),
    (QV + '34', 'Magic makes you sick', 'injury', ''), (MI + '1', 'Alchemy disaster', 'injury', ''),
    (MI + '2', 'Headbutting rocks', 'injury', ''),
    (P5 + '6', 'Foxy passes away', 'loss', 'good_foxy'),
    (R8 + '4', 'The Dwemer trap', 'loss', 'good_lost_in_a_dwemer_factory')]:
    group = {'fear': 'Fears', 'injury': 'Injuries', 'loss': 'Losses'}[kind]
    bad.append(opt('bad', cid, name, group=group, requires=req, kind=kind, strip_name=False))

# The diagram's attraction/prejudice boxes are design NOTES (the rule), not player text. Each option
# gets its own player-facing text built from the rule (decided 2026-12-04):
#   a people group (Humans/Elves/Beasts) = base numbers, a single race = DOUBLED.
NONE_P = txt(TM + '129')
PLURAL = {'Nord': 'Nords', 'Imperial': 'Imperials', 'Breton': 'Bretons', 'Redguard': 'Redguards',
          'Orsimer': 'Orsimer', 'Dunmer': 'Dunmer', 'Bosmer': 'Bosmer', 'Altmer': 'Altmer',
          'Khajiit': 'Khajiit', 'Argonian': 'Argonians'}
PEOPLE_GROUPS = {'Humans': ['Nords', 'Imperials', 'Bretons', 'Redguards'],
                 'Elves': ['Orsimer', 'Dunmer', 'Bosmer', 'Altmer'],
                 'Beasts': ['Khajiit', 'Argonians']}
PREJ_BASE = bonuses.PREJ_BASE   # vs a people group (one table, also used for the perks)
ATTR_BASE = bonuses.ATTR_BASE   # with a people group

def who(name):
    if name in PEOPLE_GROUPS:
        m = PEOPLE_GROUPS[name]
        return '%s (%s and %s)' % (name, ', '.join(m[:-1]), m[-1])
    return PLURAL[name]

def prej_text(name, k):
    m = '*2' if k == 2 else ''
    return T('You deal {prejudice.damage%s}%% more damage to %s and take {prejudice.taken%s}%% less weapon damage from '
             'them, and intimidating them is {prejudice.intimidate%s}%% easier. However, buying, selling and persuasion with '
             'them are {prejudice.trade%s}%% harder.' % (m, who(name), m, m, m))

def attr_text(name, k):
    m = '*2' if k == 2 else ''
    return T('Persuading %s is {attraction.persuade%s}%% easier, and you get {attraction.prices%s}%% better prices when '
             'buying and selling with them.' % (who(name), m, m))

def peoples(prefix, text):
    out = [{'id': prefix + '_' + g.lower(), 'name': g, 'group': 'A people', 'desc': text(g, 1)}
           for g in PEOPLE_GROUPS]
    out += [{'id': prefix + '_' + r['id'][5:], 'name': r['name'], 'group': 'A single race',
             'desc': text(r['name'], 2)} for r in races]
    for o in out:   # abilities (perks) from bonuses.py; persuasion is a script in step 3
        o['effects'] = ABILITY_EFFECTS.get(o['id'], [])
        o['status'] = bonuses.status(o['id'])
    return out
attraction = peoples('attr', attr_text)
prejudice = [{'id': 'prej_none', 'name': 'No one', 'desc': NONE_P.split('-', 1)[1].strip(),
               'effects': ABILITY_EFFECTS['prej_none'], 'status': bonuses.status('prej_none')}] \
    + peoples('prej', prej_text)

# "short" = the step's name in the summary list ("Short: Answer" must fit LIST_MAX characters).
steps = [{'key': 'bloodline', 'title': 'What runs in your blood?', 'short': 'Blood', 'list': 'bloodline'}]
for gen in ('Ancestors', 'Great-grandparents', 'Grandparents', 'Parents'):
    for side, who in (('m', 'male'), ('f', 'female')):
        steps.append({'key': 'tree_%s_%s' % (slug(gen), side), 'title': '%s - the %s line' % (gen, who),
                      'short': '%s, %s' % (gen, who), 'list': 'races',
                      'gen': slug(gen), 'gen_bonus': bonuses.GEN_BONUS[slug(gen)], 'side': side})
steps += [{'key': 'birth', 'title': 'How were you born?', 'short': 'Born', 'list': 'birth'},
          {'key': 'homeland', 'title': 'Where were you raised?', 'short': 'Raised in', 'list': 'homeland'},
          {'key': 'youth', 'title': 'What did you do when you were young?', 'short': 'Youth', 'list': 'youth'}]
for i, kind in enumerate(('good', 'bad', 'good', 'bad', 'good'), 1):
    steps.append({'key': 'moment%d' % i, 'title': 'Defining moment %d (%s)' % (i, kind.title()),
                  'short': 'Moment %d' % i, 'list': kind})
steps += [{'key': 'attraction', 'title': 'Who are you attracted to?', 'short': 'Attracted to', 'list': 'attraction'},
          {'key': 'prejudice', 'title': 'Are you prejudiced against anyone?', 'short': 'Prejudice', 'list': 'prejudice'}]

data = {'version': 1, 'steps': steps, 'lists': {
    'bloodline': bloodline, 'races': races, 'birth': birth, 'homeland': homeland, 'youth': youth,
    'good': good, 'bad': bad, 'attraction': attraction, 'prejudice': prejudice}}

# ---- text fixes on top of the diagram's wording (the diagram stays as Rusted-1 wrote it) ----------
# option id -> (the diagram's text, new full text)   or   [(exact old piece, new piece), ...]
# The old text MUST still match the diagram: if the box was edited, the build stops so the fix can
# be checked again (never silently overwrite a newer wording).
TEXT_FIXES = {
    'bad_the_thalmor_interrogation': (
        'You were interrogated by the thalmor, there methods put the dragon cults to shame as they hurt you in ways '
        'that not even you soul will forget. Take 20% more damage from the thalmore and move 5% slower when fighting '
        'them',
        'You were interrogated by the Thalmor. Their methods put the Dragon Cult to shame, as they hurt you in ways '
        'not even your soul will forget. Take 20% more damage from the Thalmor, and move 5% slower when fighting '
        'them.'),
    # Rusted-1's rewrite (2026-12-05)
    'bad_the_forsworn_ambush': (
        "Your caravan was attacked by the forsworn, they took great pleasure in killing the young Nord young ones, "
        "many of whom were your friends. You now fear them. Take 15% more damage from the forsworn and deal 5% less.",
        "Your caravan was attacked by the forsworn, they took great pleasure in killing the Nord's young, many of "
        "whom were your friends. You now fear them. Take 15% more damage from the forsworn and deal 5% less."),
    # text brought in line with the Stage 2 decisions (approved by Rusted-1, 2026-12-05)
    'divine_kynareth': ("Animals no longer attack you, start with +5 stamina.",
                        "Wild animals ignore you unless you attack them first, and you start with +5 stamina."),
    'daedric_boethiah': (
        "You are able to persuade and intimidate all people 5% more easily, gain 2% more experience when you kill an NPC.",
        "You are able to persuade and intimidate all people 5% more easily, and every NPC you kill gives a little "
        "experience to the weapon or magic skill you killed them with."),
    'daedric_jyggalag': (
        "Deal 5% more damage to those those who are not on the side of the law. (Bandits, forsworn, ect.)",
        "Deal 5% more damage to those who are not on the side of the law: bandits, the Forsworn, and anyone with "
        "a bounty."),
    'daedric_molag_bal': (
        "Soul trap any enemy if you have a soul gem. Intimidation checks are 5% easier.",
        "Enemies you kill are soul trapped if you carry an empty soul gem big enough for them, which also trains "
        "Conjuration like casting Soul Trap. Intimidation checks are 5% easier."),
    'daedric_azura': (
        "When you kill an animal, and not a person, refills the enchanted weapon by 5%, you deal 10% more damage "
        "during twilight.",
        "When you kill an animal, and not a person, your equipped enchanted weapon is recharged by 5%. You deal 10% "
        "more damage during twilight (5 to 7 am and 6 to 8 pm)."),
    'home_elsweyr': ("Sneak 3% faster.", "You move 3% faster while sneaking."),
    'birth_born_mid_battle': (
        "When your parents were fighting something: Gain +2 to health, heavy armor, and melee weapon damage.",
        "When your parents were fighting something: Gain +2 health, and your heavy armor and melee weapon damage "
        "are 2% better."),
    'birth_born_in_a_library': (
        "In a library: Gain +2 to magic, magic regen, and speech.",
        "In a library: Gain +2 magic, your magic regenerates 2% faster, and your speech is 2% better."),
    'birth_you_fell_right_out': (
        "Unexpectedly, your mother's water randomly broke and you literally fell out in a second: Gain +2% movement "
        "speed and stamina.",
        "Unexpectedly, your mother's water randomly broke and you literally fell out in a second: Move 2% faster "
        "and gain +2 stamina."),
    'race_argonian': ("2% plague resistance (if a parent: gain water breathing)",
                      "2% plague resistance. If either of your parents is Argonian, you can also breathe underwater."),
    # typos and grammar only - the meaning is unchanged
    'daedric_hermaeus_mora': [('5% faster - Start', '5% faster. Start')],
    'daedric_sheogorath': [('a random persons house', "a random person's house")],
    'daedric_namira': [('+10 to health, stamina, and magic,', '+10 to Health, Stamina and Magicka')],
    'creature_giant': [(', You move', ', you move')],
    'creature_dark_seducer_mazken': [('Persuasions are 5% easier', 'Persuasion is 5% easier')],
    'youth_street_thief': [('you Find', 'you find')],
    'good_the_dragon_dreams': [('15% Less', '15% less')],
    'good_foxy': [('have a 10% to aid', 'have a 10% chance to aid')],
    'good_lost_in_a_dwemer_factory': [('when you but a child', 'when you were but a child'),
                                      ('a dwemer factory', 'a Dwemer factory')],
    'good_foxy_s_spirit': [('foxy has come back', 'Foxy has come back')],
    'good_banisher_of_daedra': [('all effected enemies', 'all affected enemies')],
    'good_feared_by_the_daedra': [('two vigilant of Stendarr', 'two Vigilants of Stendarr')],
    'good_the_lonely_khajiit_ghost': [('a good night sleep', "a good night's sleep"),
                                      ('how they was always', 'how they were always')],
    'good_joining_the_vigilants': [('the Vigilant of Stendarr', 'the Vigilants of Stendarr'),
                                   ('Gain "Banish daedra spell"', 'Gain the "Banish Daedra" spell.')],
    'good_east_empire_sailor': [('hold your breath for 5% more', 'hold your breath 5% longer')],
    'good_arrow_through_the_window': [('a family friends house', "a family friend's house"),
                                      ('a 8% chance', 'an 8% chance')],
    'good_watching_the_fighters': [('often won. weapons', 'often won. Weapons')],
    'good_struck_by_lightning': [('a blast called. "Shocking Comeback"', 'a blast called "Shocking Comeback".')],
    'good_the_shooting_star': [('15 % less', '15% less')],
    'good_throwing_hands': [('the passive. "Down you go."', 'the passive "Down you go."')],
    'good_one_with_the_snow': [('snow and Ice', 'snow and ice')],
    'good_a_vampire_friend': [('a old mansion', 'an old mansion')],
    'good_mechanical_defenders': [('the power. "Mechanical defenders",', 'the power "Mechanical defenders",'),
                                  ('smithing , heavy', 'smithing, heavy'), ('full dwemer armor', 'full Dwemer armor')],
    'bad_the_werewolf_rampage': [('went the a rampage', 'went on a rampage'), ('to Finally kill', 'to finally kill')],
    'bad_the_melted_magician': [('said thats not', "said that's not")],
    'bad_melted_the_forge': [('a iron dagger', 'an iron dagger'), ('10% when smithing', '10% chance when smithing')],
}

# Descriptions brought in line with what is built (Rusted-1 asked, 2026-12-06): applied after TEXT_FIXES.
DESC_UPDATES = {
    # 1.0 (Rusted-1, 2026-12-10): drawing speed was never built - "Remove the phrase"
    'good_watching_the_fighters': [('Weapons are drawn 15% faster and melee weapons swing', 'Melee weapons swing')],
    # 1.0 (Rusted-1: "Text says 20%"): the 20% boosts the whole frost spell, its stamina drain too
    'good_one_with_the_snow': [('drain 10% more stamina', 'drain 20% more stamina'),
                               ('Your frost summons are also 15% more powerful and take',
                                'Your frost atronachs also deal 15% more damage and take')],
    # 1.0.1 (Rusted-1 asked, 2026-12-27): wording that was behind what the abilities do now
    'race_nord': [('frost resist', 'frost resistance')],
    'race_imperial': [('gold finding', 'gold from containers')],
    'race_breton': [('magic resist', 'magic resistance')],
    'race_dunmer': [('fire resist', 'fire resistance')],
    'race_bosmer': [('poison and plague resistance', 'poison and disease resistance')],
    'race_altmer': [('starting magic', 'Magicka')],
    'race_argonian': [('2% plague resistance', '+2% disease resistance')],
    'home_black_marsh': [('plagues and poisons', 'diseases and poisons')],
    'daedric_peryite': [('poisons and plagues', 'poisons and diseases')],
    'divine_talos': [('have a chance to spawn a friendly Nord ghost warrior wearing full iron to fight',
                      'have a 10% chance to call a friendly Nord ghost warrior in Ancient Nord armor to fight')],
    'daedric_mephala': [('Poisons last 5% longer, they deal 5% more damage',
                         'Poisons you make are 5% stronger, and poisons last 5% longer')],
    'daedric_hermaeus_mora': [('You gain experience 5% faster', 'All your skills improve 5% faster')],
    'birth_born_in_a_library': [('and your speech is 2% better', 'and you buy 2% cheaper and sell 2% higher')],
    'youth_street_thief': [('slightly more gold in all containers', '5% more gold in all containers')],
    'youth_minor_clerk': [('Gain more experience from reading skill books and find more scrolls in chests',
                           'A skill book you read for the first time also gives 25% of a level, and you find 15% more '
                           'scrolls in containers')],
    'youth_budding_alchemist': [('you are able to find more ingredients in containers',
                                 'you find 10% more ingredients in containers')],
    'good_kinship_with_the_dead': [('the Bone-ship spell', 'the Bone Ship spell')],
    'good_struck_by_lightning': [('have a small chance to paralyze', 'have a 5% chance to paralyze'),
                                 ('drain the magic of the target, giving it to you',
                                  'drain 5 magic from the target, giving it to you')],
    'good_rage_against_the_dead': [('and have a random chance to cause them to burst',
                                    'and your weapon hits have a 10% chance to cause them to burst')],
    'good_a_vampire_friend': [('damage from Vampire faction members', 'damage from vampires')],
    'good_the_useful_lockpick': [('naturally find more lock picks', 'naturally find 50% more lockpicks')],
    'good_born_to_smith': [('25% chance to refund the item when improving gear',
                            '25% chance to get all the materials back when improving gear')],
    'good_reading_the_dragon_tongue': [('You also gain speech exp from absorbing word walls.',   # built in 1.0.2
                                        'Every Word of Power you learn from a wall also gives you 5% of a Speech level.')],
    # its "no movement penalty" was never built (Docs/Stage4_Testing.md)
    'good_pockets_and_pouches': [('50 points, Items 10 pounds or less weigh half as much, you also do not suffer a '
                                  'movement penalty while over encumbered, but still cannot run or use fast travel',
                                  '50 points, and items of 10 pounds or less weigh half as much in your pack')],
    'bad_down_the_stairs': [('jumping costs 10 more stamina', 'jumping costs 10 stamina')],
    'bad_the_thalmor_interrogation': [('damage from the Thalmor, and move 5% slower when fighting them',
                                       'damage from the Thalmor, and from any damage spell while you fight them, and '
                                       'move 5% slower when fighting them')],
    'bad_the_bandit_raid': [('You take 10% more damage from bandits and find 50% less loot in their chests and dungeons.',
                             'You take 10% more damage from bandits, and you find only half the gold, gems, potions, '
                             'ingredients and arrows on their bodies and in their camps.')],
    'bad_trying_to_breathe_water': [('run 10% slower', 'move 10% slower')],
    'bad_ate_the_alchemist_s_shop': [("alchemists shop", "alchemist's shop"),
        ('Randomly gain any effect that is normally granted by any ingredient every 1 minute for 5 seconds.',
         'Every minute you gain a random effect that an ingredient can give (anything but Frenzy) for 5 seconds.')],
    'bad_melted_the_forge': [('25% chance when you make something for it to become an iron dagger. 10% chance when '
                              'smithing something for you to burst into flames. Take 1 fire damage for 10 seconds.',
                              'When you make something at a forge, there is a 25% chance it becomes an iron dagger and '
                              'a 10% chance you burst into flames, taking 1 fire damage per second for 10 seconds.')],
    'bad_can_t_swim': [('When in water or raining, move 15% slower, sink if you are not actively moving around in water.',
                        'You swim 50% slower, and in the rain you move 15% slower.')],
    'bad_a_weak_stomach': [('When you eat raw meat,', 'When you eat raw meat or fish,')],
    'bad_the_fus_mishap': [("When using Thu'ums, random chance to spawn 5 mudcrabs and/or spiders that will be hostile "
                            "to you.", 'Every time you shout, there is a 10% chance that 5 mudcrabs and/or spiders '
                            'appear and attack you.')],
    'bad_alchemy_disaster': [('Potions are 25% weaker, you may not get any ingredients when harvesting, and may randomly '
                              'be paralyzed when making a potion while taking 2 points of shock damage for 5 seconds.',
                              'Potions you make are 25% weaker, harvesting a plant has a 25% chance to give you nothing, '
                              'and each potion you make has a 10% chance to paralyze you for 5 seconds while you take 2 '
                              'shock damage per second.')],
    'bad_headbutting_rocks': [('Your skills level up 1.5 times as slow and your speech is always reduced by 25%. Take 5% '
                               'more damage to the head.',
                               'Your skills level up 1.5 times as slowly, persuading people is 25% harder and prices are '
                               '25% worse, and sneak attacks and power attacks deal 5% more damage to you.')],
    'bad_foxy_passes_away': [('5% less damage to small animals',
                              '5% less damage to small animals (foxes, skeevers, rabbits, mudcrabs, chickens, dogs and goats)')],
    'bad_the_dwemer_trap': [('cool dwemer place', 'cool Dwemer place'), ('in a dwemer ruin', 'in a Dwemer ruin')],
}
# ---- balance numbers in the descriptions (Tools/balance.json; see Tools/balance.py) ---------------------------------
# option id -> what each number in its description is, in order: a key ("what" alone = "<option id>.what", or a whole
# "owner.what"), or None for a number that isn't a percentage or a goal (points, seconds, meters, times of day). The
# build puts the balance value in, so the text always says what the game does. If the description changes, the
# build stops until this list is checked again.
_RACE = ['family_tree.race_base']
DESC_NUMBERS = {
    'creature_dragon': ['fire_spells', 'fire_resist'],
    'creature_frost_dragon': ['frost_spells', 'frost_resist'],
    'creature_dragon_priest': ['shouts', 'shout_recovery'],
    'creature_daedroth': ['fire_resist', 'unarmed'],
    'creature_xivilai': ['fire_resist', 'melee'],
    'creature_spider_daedra': ['speed', None],
    'creature_winged_twilight': ['fall_damage', 'bows'],
    'creature_golden_saint_aureal': ['intimidation', 'opposite_sex'],
    'creature_dark_seducer_mazken': ['persuade', 'same_sex'],
    'creature_werewolf': ['unarmed', None],
    'creature_vampire_lord': [None],
    'creature_werebear': ['damage_taken', 'speed'],
    'creature_lich': [None, 'magicka_regen'],
    'creature_giant': ['power_attacks', 'speed'],
    'creature_hagraven': ['cast_speed', None],
    'creature_troll': ['health_regen', 'melee'],
    'divine_akatosh': ['dragon_damage_taken', 'magicka_regen'],
    'divine_arkay': [None, 'health_regen'],
    'divine_dibella': ['speech_xp', 'persuade'],
    'divine_julianos': ['magic_resist', 'magicka_regen'],
    'divine_kynareth': [None],
    'divine_mara': ['restoration_power', 'restoration_cost', 'persuade'],
    'divine_stendarr': ['block', 'daedra_damage'],
    'divine_talos': ['shouts', 'ghost_chance', None],
    'divine_zenithar': ['buy', 'sell'],
    'daedric_azura': ['recharge', 'twilight_damage', None, None, None, None],
    'daedric_boethiah': ['persuade'],
    'daedric_clavicus_vile': ['speech_xp', 'buy'],
    'daedric_hermaeus_mora': ['skill_xp'],
    'daedric_hircine': ['animal_damage', 'animal_damage_taken'],
    'daedric_jyggalag': ['outlaw_damage'],
    'daedric_malacath': ['power_attacks', 'power_attack_cost'],
    'daedric_mehrunes_dagon': ['destruction', 'two_handed_power'],
    'daedric_mephala': ['poison_strength', 'poison_duration'],
    'daedric_meridia': ['undead_damage', 'undead_damage_taken'],
    'daedric_molag_bal': ['intimidation'],
    'daedric_namira': [None, None],
    'daedric_nocturnal': ['sneak_speed', 'thief'],
    'daedric_peryite': ['resist'],
    'daedric_sanguine': ['persuade'],
    'daedric_sheogorath': [None, None, None],
    'daedric_vaermina': [],
    'birth_a_loving_home': [None],
    'birth_a_bad_home': ['bonus'],
    'birth_born_mid_battle': [None, 'bonus'],
    'birth_you_fell_right_out': ['speed', None],
    'birth_born_in_a_library': [None, 'magicka_regen', 'speech', 'speech'],
    'home_skyrim': ['frost_resist'],
    'home_cyrodiil': ['buy', 'sell'],
    'home_high_rock': ['light_armor'],
    'home_hammerfell': ['two_handed'],
    'home_morrowind': ['fire_resist'],
    'home_summerset_isle': ['magicka_regen'],
    'home_valenwood': ['animal_damage'],
    'home_elsweyr': ['sneak_speed'],
    'home_black_marsh': ['resist'],
    'youth_market_guard_in_training': ['speed', 'armor_weight'],
    'youth_minor_clerk': ['book_xp', 'scrolls'],
    'youth_street_thief': ['pickpocket', 'gold'],
    'youth_budding_alchemist': ['potions', 'ingredients'],
    'youth_inspired_by_a_wizard': ['spell_cost', 'cast_speed'],
    'youth_a_lord_s_helper': ['persuade'],
    'youth_saved_by_a_healer': ['healing', 'healing_cost'],
    'youth_student_of_the_dwemer': ['smithing', 'recharge'],
    'prej_none': ['persuade', 'block', 'armor', 'healing_cost'],
    # fears (the overcome / conquer goals are added after: fear_line)
    'bad_the_bandit_raid': ['damage_taken'],
    'bad_captured_by_the_falmer': ['poison_taken', None],
    'bad_trapped_in_a_cave': ['speed', None, None],
    'bad_the_spider_in_your_stomach': ['damage_taken', 'venom'],
    'bad_wolves_took_your_sister': ['damage_dealt', None],
    'bad_the_bear_attack': ['damage_taken'],
    'bad_the_haunted_house': ['damage_dealt'],
    'bad_the_vampire_in_the_nursery': ['damage_dealt', 'damage_taken'],
    'bad_the_werewolf_rampage': ['damage_dealt', 'damage_taken'],
    'bad_the_melted_magician': [None, 'spell_cost'],
    'bad_kidnapped_by_necromancers': ['damage_dealt'],
    'bad_the_forsworn_ambush': ['damage_taken', 'damage_dealt'],
    'bad_the_thalmor_interrogation': ['damage_taken', 'speed'],
    # injuries and losses
    'bad_trying_to_breathe_water': [None, 'stamina_regen', 'speed'],
    'bad_ate_the_alchemist_s_shop': [None],
    'bad_the_belly_flop': [None, 'stamina_regen'],
    'bad_melted_the_forge': ['smithing_xp', 'dagger_chance', 'fire_chance', None, None],
    'bad_allergic_to_the_sun': [None, 'speed', 'stamina_regen'],
    'bad_can_t_swim': ['swim_speed', 'rain_speed'],
    'bad_a_weak_stomach': [None, None, 'speed'],
    'bad_the_fus_mishap': ['chance', None],
    'bad_down_the_stairs': ['speed', None],
    'bad_the_snapped_bowstring': ['attack_speed', 'damage'],
    'bad_magic_makes_you_sick': [None, 'spell_cost', 'fire_chance', None, None],
    'bad_alchemy_disaster': ['potions', 'harvest_loss', 'mishap_chance', None, None],
    'bad_headbutting_rocks': [None, 'persuade', 'prices', 'damage_taken'],
    'bad_foxy_passes_away': ['damage'],
    'bad_the_dwemer_trap': [None, 'stamina_regen'],
    # Good moments ('-': a number the diagram gives that the mod doesn't build as such; flagged to Rusted-1)
    'good_the_dragon_dreams': ['damage', 'taken'],
    'good_foxy': ['help_chance'],
    'good_the_runaway_atronach': ['fire_resist'],
    'good_a_werewolf_best_friend': ['swing', None],
    'good_heart_and_soul_healing': ['cost', None, None, None],
    'good_lost_in_a_dwemer_factory': [],
    'good_kinship_with_the_dead': [None, None],
    'good_the_lonely_khajiit_ghost': ['frost_resist', 'undead_taken'],
    'good_joining_the_vigilants': ['damage', 'taken'],
    'good_east_empire_sailor': ['buy', 'sell', 'swim_speed', 'breath'],
    'good_arrow_through_the_window': ['damage', 'knockdown_chance', None],
    'good_the_freezing_argonian': ['potency', 'duration'],
    'good_watching_the_fighters': ['swing', 'speed'],
    'good_struck_by_lightning': ['damage', 'paralyze_chance', None, None, 'shock_resist', 'comeback_health'],
    'good_the_ingredient_hunter': ['double_chance', 'keep_chance', 'potency'],
    'good_the_shooting_star': ['cast', 'cost'],
    'good_throwing_hands': ['damage'],
    'good_rage_against_the_dead': ['damage', 'light_chance', None, None],
    'good_one_with_the_snow': ['damage', 'damage', 'frost_resist', 'atronach_damage', 'atronach_taken'],
    'good_born_to_smith': ['refund_chance'],
    'good_reading_the_dragon_tongue': ['shout_recovery', 'shout_damage', 'word_xp'],
    'good_a_vampire_friend': ['taken', 'damage'],
    'good_pockets_and_pouches': [None, None],
    'good_fire_and_flame': ['damage', None, 'fire_resist', None],
    'good_born_to_sneak': ['detection', 'speed'],
    'good_the_useful_lockpick': ['lockpick', 'more_lockpicks'],
    'good_the_ice_cream_prank': ['cost', 'cast'],
    'good_bending_the_world': ['magnitude', 'cost'],
    'good_scamps_for_chores': ['cost', 'duration'],
    'good_the_atronach_returns': ['fire_resist'],
    'good_foxy_s_spirit': [None],
    'good_mechanical_defenders': ['bonus', None],
    'good_banisher_of_daedra': ['taken', None, None, None, None, 'finish_health', None],
    'good_feared_by_the_daedra': ['damage', 'taken'],
    'good_around_the_world': ['persuade', 'intimidate'],
}
DESC_NUMBERS.update({'race_' + r: _RACE for r in ('nord', 'imperial', 'breton', 'redguard', 'orsimer', 'dunmer',
                                                 'bosmer', 'altmer', 'khajiit', 'argonian')})
NUMBER = re.compile(r'(?<![\w.])\d+(?:\.\d+)?(?!\d)')

def bind_numbers(oid, d):
    """The description with its percentages and goals taken from the balance file (DESC_NUMBERS)."""
    keys = DESC_NUMBERS.get(oid)
    if keys is None:
        return d
    found = NUMBER.findall(d)
    assert len(found) == len(keys), ('%s: the description has %d numbers, DESC_NUMBERS lists %d - check '
                                     'build_options.DESC_NUMBERS. Text: %s' % (oid, len(found), len(keys), d))
    it = iter(keys)
    def sub(m):
        k = next(it)
        return m.group(0) if k in (None, '-') else '{%s}' % (k if '.' in k else oid + '.' + k)
    return T(NUMBER.sub(sub, d))

# Every fear also says how it is overcome and conquered (bonuses.FEARS numbers).
FEAR_KILLS = {'bandits': 'bandits', 'falmer': 'Falmer', 'spiders': 'frostbite spiders', 'wolves': 'wolves',
              'bears': 'bears', 'daedra': 'daedra', 'vampires': 'vampires', 'werewolves': 'werewolves',
              'magic': 'people who fight with magic', 'undead': 'undead (necromancers count twice)',
              'forsworn': 'Forsworn', 'thalmor': 'Thalmor'}

def fear_line(oid):
    for key, fid, name, ov, cq, fight in bonuses.FEARS:
        if fid == oid:
            if key == 'caves':
                return T(' Clear {%s.overcome} caves or dungeons to overcome this fear, and {%s.conquer} in all to '
                         'conquer it.' % (fid, fid))
            return T(' Kill {%s.overcome} %s to overcome this fear, and {%s.conquer} in all to conquer it.'
                     % (fid, FEAR_KILLS[key], fid))
    return ''

def fix_text(o):
    f = TEXT_FIXES.get(o['id'])
    if isinstance(f, tuple):
        was, now = f
        assert tidy(o['desc']) == tidy(was), ('%s: the diagram text changed since this rewrite - check '
                                              'build_options.TEXT_FIXES. Diagram now says: %s' % (o['id'], o['desc']))
        d = now
    else:
        d = o['desc']
        for old, new in f or []:
            assert old in d, '%s: text fix no longer matches the diagram (%r) - check build_options.TEXT_FIXES' % (o['id'], old)
            d = d.replace(old, new)
    for old, new in DESC_UPDATES.get(o['id'], []):
        assert old in d, '%s: description update no longer matches (%r) - check build_options.DESC_UPDATES' % (o['id'], old)
        d = d.replace(old, new)
    d = bind_numbers(o['id'], d).rstrip()
    if d and d.rstrip('"\'')[-1:] not in ('.', '!', '?'):
        d += '.'   # a few diagram texts end without a full stop (a quote that ends in one is fine)
    return d + fear_line(o['id'])

def shown(text):
    """Text the game DISPLAYS gets a trailing space. Papyrus keeps one case-insensitive copy of every
    string, so a bare word like "Imperial" picks up another mod's "IMPERIAL". "Imperial " (with the
    space) is a different string that nobody else uses, so it keeps our capitals. The space is
    invisible. Compare/lookup values (id, name, group) stay as they are."""
    return text if text.endswith(' ') else text + ' '

# Tidy every description, pre-split it into the pop-up's text slots ("chunks"), and add the
# collision-proof display strings: "label" (option name), "group_label", and effect "label"s.
for lst in data['lists'].values():
    for o in lst:
        o['desc'] = tidy(fix_text(o))
        o['chunks'] = wrap(o['desc'])
        assert len(o['chunks']) <= CHUNK_SLOTS, '%s: description too long for %d text slots' % (o['id'], CHUNK_SLOTS)
        o['label'] = shown(o['name'])
        if o.get('group'):
            o['group_label'] = shown(o['group'])
        for e in o['effects']:
            if e['type'] == 'av':
                e['label'] = shown('%+d %s' % (e['value'], e['av']))
GEN_BONUS = bonuses.GEN_BONUS
def step_help(s):
    """Player-facing explanation shown when the step's title entry is selected."""
    k = s['key']
    if k == 'bloodline':
        return ('Something unusual runs in your family. Long ago an ancestor bred with a curious creature, '
                'or made a pact with one of the Nine Divines or a Daedric Prince. Pick which.')
    if k.startswith('tree_'):
        gen = k[5:-2]
        line = 'male' if k.endswith('_m') else 'female'
        return T('Pick the race of the %s line of your %s. Every race in your family tree adds its bonus, '
                 'and closer generations count for more: this generation adds +{family_tree.gen_%s} to its race\'s bonus.'
                 '\n\nSome families add more:'
                 '\nPure Blood: all 8 picks one race, +{family_tree.pure_blood} to it.'
                 '\nIntertwined: the male line all one race and the female line all another, +{family_tree.intertwined} '
                 'to both.'
                 '\nFavored: one line all one race, +{family_tree.favored} to it.'
                 '\n50-50: 4 picks of one race and 4 of another, mixed between the lines, +{family_tree.fifty_fifty} '
                 'to both.'
                 '\nOutlier: all one race except one parent, +{family_tree.outlier} to that parent\'s race.'
                 '\nGenetic Soup: 8 different races, +{family_tree.genetic_soup} to each.'
                 '\nHow?: you are neither parent\'s race, +{family_tree.how} to each parent\'s race.'
                 % (line, gen.replace('_', '-'), gen))
    return {'birth': 'How you came into the world.',
            'homeland': 'The land you grew up in.',
            'youth': 'What you spent your childhood doing.',
            'attraction': ('Who you are drawn to. A whole people (Humans, Elves or Beasts) gives a small bonus '
                           'with all of them; a single race gives double the bonus with just that race.'),
            'prejudice': ('Who you hold a grudge against. A whole people gives a small bonus and drawback '
                          'with all of them; a single race doubles both with just that race.')
            }.get(k) or ('A good moment from your past. It gives a starting bonus and begins a chain you can '
                         'build on as you play.' if s['list'] == 'good' else
                         'A hard moment from your past: a fear you can overcome later, an injury, or a loss.')

for s in data['steps']:
    s['label'] = shown(s['title'])
    s['short_label'] = s['short'] + ': '   # "Moment 3: " - the colon+space makes it collision-proof
    # Title entry at the top of the step list (selecting it shows "help"). Must fit the list width.
    head = ({'youth': 'When you were young', 'prejudice': 'Who do you resent?'}.get(s['key'])
            or (s['title'] if len(s['title']) + 6 <= 36 else s['short']))
    s['head_label'] = '== %s == ' % head
    s['help'] = tidy(step_help(s))

ids = [o['id'] for l in data['lists'].values() for o in l]
missing = [k for k in list(bonuses.B) + list(bonuses.RACES) + list(TEXT_FIXES) if k not in ids]
assert not missing, 'bonuses.py names options that do not exist: %s' % missing
formids.save(IDS)
dupes = {i for i in ids if ids.count(i) > 1 and not i.startswith(('attr_', 'prej_', 'race_'))}
assert not dupes, dupes
for l in data['lists'].values():
    assert len(l) <= 120, 'UIListMenu holds at most 128 entries'
    for o in l:
        if o.get('requires'):
            assert o['requires'] in ids, o['requires']

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=1, ensure_ascii=True)
print('wrote', os.path.normpath(OUT), '-', len(steps), 'steps,', len(ids), 'options')
