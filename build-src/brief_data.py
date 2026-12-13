"""Builds index/brief-data.json for the Brief panel from the Index's own generated files.
Reads the inline window.NCI blob in index/index.html (the same numbers the Index weights panel uses)
and the official ranks in index/data.json. Run from the repo root: python3 build-src/brief_data.py
Writes only index/brief-data.json. Adds no figures of its own."""
import json, re
h = open('index/index.html', encoding='utf-8').read()
i = h.index('window.NCI=') + len('window.NCI=')
j = h.index('</script>', i)
D = json.loads(h[i:j].strip().rstrip(';'))
dj = json.load(open('index/data.json', encoding='utf-8'))
off = {c['code']: c for c in dj['countries']}
out = {
    'built': dj['built'],
    'g': [{'k': g['k'], 'n': g['n'], 't': g['t'], 'f': g['f']} for g in D['g']],
    'tg': D['tg'],
    'gl': {m['k']: [m['l'], m['n']] for gm in D['gm'].values() for m in gm['m']},
    'vw': D['vw'],
    'vn': D['vn'],
    'mp': D['mp'],
    'th': D['th'],
    'fl': D['fl'],
    'c': [],
}
for c in D['c']:
    o = off[c['c']]
    out['c'].append({
        'c': c['c'], 'n': c['n'], 'r': c['r'], 's': c['s'], 'mb': c.get('mb'),
        'v': c['v'],
        'o': {k: [o['views'][k]['rank'], o['views'][k]['score'], o['views'][k]['coverage']] for k in ('visit', 'stay', 'settle')},
    })
json.dump(out, open('index/brief-data.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
print('countries', len(out['c']))
