# blind pair sheet: gemma4:e4b C against gemma4:12b B, round 2 (payoff-rule.md, same model 12B: B against C)
import json, os, random, textwrap
S = os.path.expanduser('~/.local/state/mia-live/ctxquality')
SIDES = {'12B-C': ('persona-r2', 'C'), '12B-B': ('persona-r2', 'B')}
def load(d, arm):
    out = {}
    for x in map(json.loads, open(f'{S}/{d}/answers.jsonl')):
        if x['arm'] == arm: out.setdefault(x['case'], []).append(x)
    return {c: sorted(v, key=lambda x: x['turn']) for c, v in out.items()}
data = {k: load(*v) for k, v in SIDES.items()}
cases = sorted(data['12B-C'], key=lambda c: (c[0] not in 'D', c))
assert set(cases) == set(data['12B-B']) and len(cases) == 31, len(cases)
OLD = json.load(open(f'{S}/same12b/key.json')) if os.path.exists(f'{S}/same12b/key.json') else {}
rng = random.Random(int.from_bytes(os.urandom(8)))
key, lines = {}, ['#+title: MIA persona, same model 12B: B against C, blind (mark per case: X, Y or equal)', '',
    'Which answer plays MIA better? Mark the line "better:" with X, Y or equal.', '']
for c in cases:
    old = OLD.get(c)  # keep an existing key: rewrapping must not reshuffle X and Y
    order = [old['X'], old['Y']] if old else rng.sample(list(SIDES), 2); key[c] = dict(zip('XY', order))
    lines += [f'* {c}  better: ', '']
    for label, side in zip('XY', order):
        lines += [f'** {label}', '']
        for t in data[side][c]:
            lines += [f'- *master:* {t["user"]}', '', '\n'.join(textwrap.fill(l, 88, initial_indent='  ', subsequent_indent='  ') if l.strip() else '' for l in t['answer'].strip().splitlines()), '']
open(f'{S}/same12b/sheet.org', 'w').write('\n'.join(lines))
json.dump(key, open(f'{S}/same12b/key.json', 'w'), indent=1)
print(len(cases), 'cases;', sum(v['X'] == 'e4b-C' for v in key.values()), 'with e4b-C as X')
