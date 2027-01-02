# reads the marks in sheet.org and the key; payoff-rule.md: the graph pays off at >= 60 % better-or-equal for 12B-C
import json, os, re
P = os.path.expanduser('~/.local/state/mia-live/ctxquality/same12b')
key = json.load(open(f'{P}/key.json'))
marks = dict(re.findall(r'^\* (\S+)\s+better:\s*(\S*)', open(f'{P}/sheet.org').read(), re.M))
n = {'12B-C': 0, '12B-B': 0, 'equal': 0}; open_ = []
for c, m in marks.items():
    m = m.strip().lower()
    if m in ('x', 'y'): n[key[c][m.upper()]] += 1
    elif m.startswith('eq') or m == 'same': n['equal'] += 1
    else: open_.append(c)
done = len(marks) - len(open_)
share = (n['12B-C'] + n['equal']) / done if done else 0
print(n, f'marked {done} of {len(marks)}', f'open: {" ".join(open_)}' if open_ else '')
print(f'12B with graph (C) better or equal: {share:.0%}', '-> pays off' if done == 31 and share >= 0.6 else '-> not paid off' if done == 31 else '(not all marked)')
