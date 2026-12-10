"""Permanent FormIDs for generated records (Tools/formids.json).

An editor id keeps its ID forever once given one; new editor ids get the next free number. IDs of
removed records are never handed out again (they may still sit in players' saves).
"""
import json, os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'formids.json')
FIRST_FREE = 0x810

def load():
    if os.path.exists(PATH):
        with open(PATH, encoding='utf-8') as f:
            d = json.load(f)
        return {'next': int(d['next'], 16), 'ids': {k: int(v, 16) for k, v in d['ids'].items()},
                'retired': {k: int(v, 16) for k, v in d.get('retired', {}).items()}}
    return {'next': FIRST_FREE, 'ids': {}, 'retired': {}}

def save(db):
    if os.environ.get('WAY_BALANCE_PROBE'):   # a balance test build (Tools/balance.py) never hands out permanent IDs
        return
    out = {'next': '0x%X' % db['next'], 'ids': {k: '0x%X' % v for k, v in sorted(db['ids'].items(), key=lambda kv: kv[1])},
           'retired': {k: '0x%X' % v for k, v in sorted(db['retired'].items(), key=lambda kv: kv[1])}}
    with open(PATH, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1)
        f.write('\n')

def get(db, edid):
    if edid not in db['ids']:
        assert edid not in db['retired'], edid + ' was retired - give the new record a new editor id'
        db['ids'][edid] = db['next']
        db['next'] += 1
        assert db['next'] <= 0xFFF, 'ESL plugins hold object IDs 0x800-0xFFF only'
    return db['ids'][edid]
